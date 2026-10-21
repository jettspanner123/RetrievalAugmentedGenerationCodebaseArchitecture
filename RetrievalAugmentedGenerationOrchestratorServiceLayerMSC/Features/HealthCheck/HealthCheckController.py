from datetime import UTC, datetime

from fastapi import APIRouter

from Exceptions.ValidationException import ValidationException
from Factories.ApplicationRouteFactory import ApplicationRouteFactory
from Features.HealthCheck.Assertion.HealthCheckAssertion import HealthCheckAssertion
from Features.HealthCheck.Models.HealthCheckResponseDTO import HealthCheckResponseDTO
from Features.HealthCheck.Models.HealthStatusTypeCON import HealthStatusTypeCON
from Features.HealthCheck.Services.HealthCheckService import HealthCheckService
from Models.DTOs.APIResponse import APIResponse


class HealthCheckController:
    """
    Controller for the HealthCheck feature.

    Class-based controller per §11 CODING-RULES.md — owns an ``APIRouter``
    and registers bound methods as route handlers. Two endpoints:

    - ``GetStatusAsynchronous`` — full diagnostic report (GET /Api/V1/HealthCheck/Status)
    - ``Ping`` — lightweight liveness probe (GET /Api/V1/HealthCheck/Ping)

    Mirrors ``HealthCheckController`` from sibling projects (Assetsphere / SignForge).
    """

    def __init__(self) -> None:
        self._healthCheckService = HealthCheckService.Current()
        self.Router = APIRouter()

        self.Router.add_api_route(
            ApplicationRouteFactory.HealthCheckRoutes.STATUS,
            self.GetStatusAsynchronous,
            methods=["GET"],
        )
        self.Router.add_api_route(
            ApplicationRouteFactory.HealthCheckRoutes.PING,
            self.Ping,
            methods=["GET"],
        )

    async def GetStatusAsynchronous(self) -> APIResponse[HealthCheckResponseDTO]:
        """
        Execute full system and database readiness diagnostics.

        Returns ``APIResponse[HealthCheckResponseDTO]`` with:
        - HTTP 200 when ``OverallStatus`` is ``Healthy`` or ``Degraded``
        - HTTP 503 when ``OverallStatus`` is ``Unhealthy``
        """
        try:
            report = await self._healthCheckService.CheckHealthAsynchronous()

            HealthCheckAssertion.Current().AssertHealthReport(report)

            statusCode = (
                200
                if report.OverallStatus
                in (HealthStatusTypeCON.HEALTHY, HealthStatusTypeCON.DEGRADED)
                else 503
            )

            message = (
                "All systems operational and healthy."
                if report.OverallStatus == HealthStatusTypeCON.HEALTHY
                else (
                    "Systems operational with degraded performance."
                    if report.OverallStatus == HealthStatusTypeCON.DEGRADED
                    else "One or more critical subsystems are unhealthy."
                )
            )

            return APIResponse[HealthCheckResponseDTO].Succeeded(report, message, statusCode)
        except ValidationException as validationException:
            return APIResponse[HealthCheckResponseDTO].Failed(
                validationException.Message,
                validationException.ValidationErrors,
                400,
            )
        except Exception:
            return APIResponse[HealthCheckResponseDTO].Failed(
                "An unexpected error occurred during health check diagnosis.",
                [],
                500,
            )

    def Ping(self) -> APIResponse[dict[str, str]]:
        """
        Lightweight liveness probe — returns ``PONG`` with a timestamp.

        Does not touch the database or any subsystem.
        """
        return APIResponse[dict[str, str]].Succeeded(
            {"Status": "PONG", "Timestamp": datetime.now(UTC).isoformat()},
            "Liveness probe succeeded.",
            200,
        )

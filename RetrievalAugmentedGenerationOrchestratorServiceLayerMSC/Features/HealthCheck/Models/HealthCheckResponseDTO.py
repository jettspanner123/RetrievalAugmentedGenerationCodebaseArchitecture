from datetime import UTC, datetime

from pydantic import Field

from Features.HealthCheck.Models.ComponentHealthDTO import ComponentHealthDTO
from Features.HealthCheck.Models.HealthStatusTypeCON import HealthStatusTypeCON
from Features.HealthCheck.Models.RuntimeHealthDTO import RuntimeHealthDTO
from Models.DTOs.ApplicationBaseDTO import ApplicationBaseDTO


class HealthCheckResponseDTO(ApplicationBaseDTO):
    """
    Full health check diagnostic report.

    Mirrors ``HealthCheckResponseDTO`` from sibling projects (Assetsphere / SignForge).
    Returned by ``HealthCheckService.CheckHealthAsynchronous()``.
    """

    OverallStatus: str = Field(default=HealthStatusTypeCON.HEALTHY)
    TotalDurationMs: int = 0
    Database: ComponentHealthDTO = Field(default_factory=ComponentHealthDTO)
    Runtime: RuntimeHealthDTO = Field(default_factory=RuntimeHealthDTO)
    Subsystems: list[ComponentHealthDTO] = Field(default_factory=lambda: [])
    Timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))

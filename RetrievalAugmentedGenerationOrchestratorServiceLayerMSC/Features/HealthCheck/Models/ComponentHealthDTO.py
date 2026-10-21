from datetime import UTC, datetime

from pydantic import Field

from Features.HealthCheck.Models.HealthStatusTypeCON import HealthStatusTypeCON
from Models.DTOs.ApplicationBaseDTO import ApplicationBaseDTO


class ComponentHealthDTO(ApplicationBaseDTO):
    """
    Health status of a single component or subsystem.

    Mirrors ``ComponentHealthDTO`` from sibling projects (Assetsphere / SignForge).
    """

    ComponentName: str = ""
    Status: str = Field(default=HealthStatusTypeCON.HEALTHY)
    LatencyMs: int = 0
    Details: str | None = None
    CheckedAt: datetime = Field(default_factory=lambda: datetime.now(UTC))

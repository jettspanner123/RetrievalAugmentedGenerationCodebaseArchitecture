from pydantic import Field

from Models.DTOs.ApplicationBaseDTO import ApplicationBaseDTO


class RuntimeHealthDTO(ApplicationBaseDTO):
    """
    Runtime environment telemetry.

    Mirrors ``RuntimeHealthDTO`` from sibling projects (Assetsphere / SignForge).
    """

    EnvironmentName: str = Field(default="Development")
    Uptime: str = Field(default="")
    MemoryAllocatedMB: float = 0.0
    ThreadCount: int = 0
    RuntimeVersion: str = Field(default="")

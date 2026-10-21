import os
import platform
import sys
import time
from datetime import UTC, datetime

import psutil
from sqlalchemy import text

from Features.HealthCheck.Models.ComponentHealthDTO import ComponentHealthDTO
from Features.HealthCheck.Models.HealthCheckResponseDTO import HealthCheckResponseDTO
from Features.HealthCheck.Models.HealthStatusTypeCON import HealthStatusTypeCON
from Features.HealthCheck.Models.RuntimeHealthDTO import RuntimeHealthDTO
from Service.DatabaseService import DatabaseService
from Service.SettingsService import SettingsService


class HealthCheckService:
    """
    Performs health diagnostics: database connectivity, runtime telemetry,
    and subsystem probing.

    Singleton — use ``HealthCheckService.Current()``.
    Mirrors ``HealthCheckService`` from sibling projects (Assetsphere / SignForge).
    """

    _current: "HealthCheckService | None" = None
    _serverStartTime: float = time.time()

    def __init__(self) -> None:
        if HealthCheckService._current is not None:
            raise RuntimeError(
                "HealthCheckService is a Singleton; use HealthCheckService.Current()."
            )

        self._settings = SettingsService.Current()

    @classmethod
    def Current(cls) -> "HealthCheckService":
        if cls._current is None:
            cls._current = cls()
        return cls._current

    async def CheckHealthAsynchronous(self) -> HealthCheckResponseDTO:
        """
        Execute full system health diagnostics.

        Probes:
        1. PostgreSQL database connectivity and latency (async ``SELECT 1``)
        2. Python runtime environment (uptime, memory, threads, version)
        3. Subsystem readiness

        Returns a ``HealthCheckResponseDTO`` with computed ``OverallStatus``.
        """
        overallStart = time.perf_counter()
        now = datetime.now(UTC)

        # 1. Probe Database Connectivity & Latency
        dbHealth = ComponentHealthDTO(
            ComponentName="PostgreSQL Database",
            CheckedAt=now,
        )

        dbStart = time.perf_counter()
        try:
            databaseService = DatabaseService.Current()
            async with databaseService.SessionMaker() as session:
                result = await session.execute(text("SELECT 1"))
                result.scalar_one()

            dbLatency = int((time.perf_counter() - dbStart) * 1000)
            dbHealth.LatencyMs = dbLatency
            dbHealth.Status = HealthStatusTypeCON.HEALTHY
            dbHealth.Details = f"Connected successfully. Latency: {dbLatency}ms"
        except Exception as ex:
            dbLatency = int((time.perf_counter() - dbStart) * 1000)
            dbHealth.LatencyMs = dbLatency
            dbHealth.Status = HealthStatusTypeCON.UNHEALTHY
            dbHealth.Details = f"Database connection exception: {ex}"

        # 2. Gather Python Runtime Environment & Uptime
        uptimeSeconds = time.time() - HealthCheckService._serverStartTime
        days = int(uptimeSeconds // 86400)
        hours = int((uptimeSeconds % 86400) // 3600)
        minutes = int((uptimeSeconds % 3600) // 60)
        seconds = int(uptimeSeconds % 60)
        formattedUptime = f"{days}d {hours}h {minutes}m {seconds}s"

        process = psutil.Process(os.getpid())
        memoryAllocatedMB = round(process.memory_info().rss / (1024.0 * 1024.0), 2)
        threadCount = process.num_threads()
        runtimeVersion = (
            f"Python {sys.version.split()[0]} ({platform.system()} {platform.machine()})"
        )

        runtime = RuntimeHealthDTO(
            EnvironmentName=self._settings.ENVIRONMENT_NAME,
            Uptime=formattedUptime,
            MemoryAllocatedMB=memoryAllocatedMB,
            ThreadCount=threadCount,
            RuntimeVersion=runtimeVersion,
        )

        # 3. Probe Subsystems
        subsystems: list[ComponentHealthDTO] = []

        # Database Engine subsystem
        subsystems.append(
            ComponentHealthDTO(
                ComponentName="Database Engine Subsystem",
                Status=(
                    HealthStatusTypeCON.HEALTHY
                    if dbHealth.Status == HealthStatusTypeCON.HEALTHY
                    else HealthStatusTypeCON.UNHEALTHY
                ),
                LatencyMs=dbHealth.LatencyMs,
                Details=(
                    "Database engine resolved and operational."
                    if dbHealth.Status == HealthStatusTypeCON.HEALTHY
                    else "Database engine probe failed."
                ),
                CheckedAt=datetime.now(UTC),
            )
        )

        # Configuration / Settings subsystem
        subsystems.append(
            ComponentHealthDTO(
                ComponentName="Configuration Subsystem",
                Status=HealthStatusTypeCON.HEALTHY,
                LatencyMs=0,
                Details="Settings service resolved and operational.",
                CheckedAt=datetime.now(UTC),
            )
        )

        # 4. Compute Overall Health Status
        totalDurationMs = int((time.perf_counter() - overallStart) * 1000)

        hasUnhealthy = any(s.Status == HealthStatusTypeCON.UNHEALTHY for s in subsystems)
        hasDegraded = any(s.Status == HealthStatusTypeCON.DEGRADED for s in subsystems)

        if dbHealth.Status == HealthStatusTypeCON.UNHEALTHY or hasUnhealthy:
            overallStatus = HealthStatusTypeCON.UNHEALTHY
        elif dbHealth.Status == HealthStatusTypeCON.DEGRADED or hasDegraded:
            overallStatus = HealthStatusTypeCON.DEGRADED
        else:
            overallStatus = HealthStatusTypeCON.HEALTHY

        return HealthCheckResponseDTO(
            OverallStatus=overallStatus,
            TotalDurationMs=totalDurationMs,
            Database=dbHealth,
            Runtime=runtime,
            Subsystems=subsystems,
            Timestamp=datetime.now(UTC),
        )

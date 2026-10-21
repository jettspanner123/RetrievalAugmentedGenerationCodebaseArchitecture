class HealthStatusTypeCON:
    """
    Health status constants used across the HealthCheck feature.

    Following §2 CODING-RULES.md: constant class uses suffix ``CON``,
    members use ``SCREAMING_SNAKE_CASE``.
    """

    HEALTHY: str = "Healthy"
    DEGRADED: str = "Degraded"
    UNHEALTHY: str = "Unhealthy"

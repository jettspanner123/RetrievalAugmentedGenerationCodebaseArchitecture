from Exceptions.ValidationException import ValidationException
from Features.HealthCheck.Models.HealthCheckResponseDTO import HealthCheckResponseDTO


class HealthCheckAssertion:
    """
    Assertion guard for the HealthCheck feature.

    Singleton — use ``HealthCheckAssertion.Current()`` to obtain the instance.
    Mirrors ``HealthCheckAssertion`` from sibling projects (Assetsphere / SignForge).
    """

    _current: "HealthCheckAssertion | None" = None

    def __init__(self) -> None:
        if HealthCheckAssertion._current is not None:
            raise RuntimeError(
                "HealthCheckAssertion is a Singleton; use HealthCheckAssertion.Current()."
            )

    @classmethod
    def Current(cls) -> "HealthCheckAssertion":
        if cls._current is None:
            cls._current = cls()
        return cls._current

    def AssertHealthReport(self, report: HealthCheckResponseDTO | None) -> None:
        """
        Assert that the diagnostic report is non-null and contains subsystem data.

        Raises ``ValidationException`` if the report is ``None`` or contains
        no subsystem entries.
        """
        if report is None:
            raise ValidationException("Diagnostic health check report generation yielded null.")

        if not report.Subsystems:
            raise ValidationException(
                "Diagnostic report did not contain any subsystem telemetry records."
            )

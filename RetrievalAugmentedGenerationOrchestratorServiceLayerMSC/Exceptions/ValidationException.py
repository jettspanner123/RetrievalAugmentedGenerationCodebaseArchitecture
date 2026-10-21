class ValidationException(Exception):
    """
    Raised when request validation fails.

    Mapped to HTTP 400 by the global exception handler.
    Carries an optional list of validation error messages.
    """

    def __init__(
        self,
        message: str | list[str],
        validationErrors: list[str] | None = None,
    ) -> None:
        if isinstance(message, list):
            self._message = message[0] if message else "Validation failed."
            self._validationErrors = message
        else:
            self._message = message
            self._validationErrors = validationErrors or []

        super().__init__(self._message)

    @property
    def Message(self) -> str:
        return self._message

    @property
    def ValidationErrors(self) -> list[str]:
        return self._validationErrors

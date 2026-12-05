"""Safe application exception types."""


class AppError(Exception):
    """An expected error safe to report to a client."""

    def __init__(self, message: str, *, code: str = "application_error", status_code: int = 400):
        super().__init__(message)
        self.message, self.code, self.status_code = message, code, status_code

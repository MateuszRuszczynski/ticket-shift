class AppError(Exception):
    code: str = "APP_ERROR"

    def __init__(self, message: str | None = None) -> None:
        super().__init__(message or self.code)


class EmailAlreadyRegisteredError(AppError):
    code = "EMAIL_ALREADY_REGISTERED"


class InvalidCredentialsError(AppError):
    code = "INVALID_CREDENTIALS"

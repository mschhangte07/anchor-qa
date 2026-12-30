from app.core.exceptions.base import UnauthorizedError


class InvalidCredentialsError(UnauthorizedError):
    message = "Email or password is incorrect"

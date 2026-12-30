from app.core.exceptions.base import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
)


class UserAlreadyExistsError(ConflictError):
    def __init__(self, email: str) -> None:
        super().__init__(f"User with email {email} already exists")

class UserNotFoundError(NotFoundError):
    def __init__(self, identifier: int | str) -> None:
        if isinstance(identifier, int):
            message = f"User with ID {identifier} not found"
        else:
            message = f"User with email {identifier} not found"
        super().__init__(message)

class AccountSuspendedError(ForbiddenError):
    message = "Your account has been suspended"

class EmailNotVerifiedError(ForbiddenError):
    message = "Please verify your email before logging in"

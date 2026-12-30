from typing import ClassVar

from fastapi import status


class DomainError(Exception):
    """ Exception raised for errors in domain """
    status_code: ClassVar[int] = status.HTTP_500_INTERNAL_SERVER_ERROR
    message: str = "An unexpected domain error occurred"

    def __init__(self, message: str | None = None) -> None:
        if message is not None:
            self.message = message
        super().__init__(self.message)

class BadRequestError(DomainError):
    status_code = status.HTTP_400_BAD_REQUEST
    message: str = "The requested resource was not valid"

class UnauthorizedError(DomainError):
    status_code = status.HTTP_401_UNAUTHORIZED
    message: str = "Authentication failed"

class ForbiddenError(DomainError):
    status_code = status.HTTP_403_FORBIDDEN
    message: str = "The requested resource was not authorized"

class NotFoundError(DomainError):
    status_code = status.HTTP_404_NOT_FOUND
    message: str = "The requested resource was not found"

class ConflictError(DomainError):
    status_code = status.HTTP_409_CONFLICT
    message: str = "The requested resource already exists"

class TooManyRequestsError(DomainError):
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    message: str = "Too many requests"

class InternalServerError(DomainError):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    message: str = "Internal server error"

class ServiceUnavailableError(DomainError):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    message: str = "Service unavailable"

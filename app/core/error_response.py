from typing import Any

from app.core.exceptions.base import DomainError
from app.schemas.error import ErrorResponse


def error_response(*errors: type[DomainError]) -> dict[int | str, dict[str, Any]]:
    responses: dict[int | str, dict[str, Any]] = {}
    for error in errors:
        response = responses.setdefault(
            error.status_code,
            {
                "model": ErrorResponse,
                "description": "",
                "content": {"application/json": {"examples": {}}},
            }
        )
        examples = response["content"]["application/json"]["examples"]
        examples[error.__name__] = {
            "value": {
                "message": error.message,
                "error": error.__name__,
            }
        }
        response["description"] = " / ".join(examples)

    return responses

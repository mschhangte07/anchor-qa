import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.exceptions.base import DomainError

logger = logging.getLogger(__name__)

def register_exception_handler(app: FastAPI) -> None:
    @app.exception_handler(DomainError)
    async def domain_exception_handler(request: Request, exc: DomainError) -> JSONResponse:
        internal_detail = getattr(exc, "internal_detail", None)
        if internal_detail:
            logger.error(
                f"{request.method} {request.url.path} "
                f"{type(exc).__name__}: {internal_detail}"
            )

        return JSONResponse(
            status_code=exc.status_code,
            content={
                "message": exc.message,
                "error": type(exc).__name__,
            }
        )

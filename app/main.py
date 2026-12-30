import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.database import db
from app.core.exceptions.handlers import register_exception_handler
from app.core.logging_config import setup_logging
from app.core.mem_cache import redis_cache
from app.routers import authentications, users

logger = logging.getLogger(__name__)

# It's safer to set up logging at the top level so it catches any errors that happen during file import
setup_logging()

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    logger.info("Starting application server...")

    try:
        # Database initialization
        logger.info("Initializing database connection...")
        db.initialize()
        logger.info("Database connection successful.")

        # Memory cache initialization
        logger.info("Initializing memory cache connection...")
        redis_cache.initialize()
        logger.info("Memory cache connection successful.")
    except Exception as e:
        logger.exception(f"Infrastructure initialization failed: {e}", exc_info=True)
        raise e

    yield
    logger.info("Shutting down application server...")
    try:
        # Gracefully stop all connections when server stops
        db.close()
        logger.info("Database connections safely disposed.")
        redis_cache.close()
        logger.info("Memory cache connections safely disposed.")
    except Exception as e:
        logger.exception(f"Database connection disposal failed: {e}", exc_info=True)


app = FastAPI(lifespan=lifespan)

# Register exception handlers OUTSIDE the lifespan, immediately after app creation!
register_exception_handler(app)
app.include_router(users.router, prefix="/api/v1")
app.include_router(authentications.router, prefix="/api/v1")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

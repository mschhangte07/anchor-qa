import logging.config
import sys

from app.core.env_config import env_config

ENVIRONMENT = env_config.ENV

# Choose the correct formatter string dynamically
ACTIVE_FORMATTER = "json" if ENVIRONMENT == "production" else "standard"

LOGGING_CONFIG = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "json": {
                "()": "pythonjsonlogger.jsonlogger.JsonFormatter",
                "format": "[%(asctime)s] [%(levelname)s] %(name)s %(message)s",
            },
            "standard": {
                "format": "%(asctime)s [%(levelname)s] %(name)s %(message)s",
                "datefmt": "%Y-%m-%d %H:%M:%S",
            }
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "stream": sys.stdout,
                "formatter": ACTIVE_FORMATTER,
            }
        },
        "loggers": {
            "": {
                "handlers": ["console"],
                "level": "INFO",
            },
            # Explicitly control Uvicorn log levels if needed
            "uvicorn.error": {"level": "INFO"},
            "uvicorn.access": {"level": "INFO"},
        }
    }

def setup_logging() -> None:
    """Configures the entire application's logging pipeline."""

    logging.config.dictConfig(LOGGING_CONFIG)

import logging
from collections.abc import Generator

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session, sessionmaker
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from app.core.env_config import env_config

logger = logging.getLogger(__name__)

load_dotenv()


class DatabaseManager:
    """
    Manages database connections and sessions
    """

    def __init__(self, db_username: str | None, db_password: str | None, db_host: str | None, db_port: int, database: str | None):
        url_object = URL.create(
            "postgresql+psycopg2",
            username=db_username,
            password=db_password,
            host=db_host,
            port=db_port,
            database=database,
        )

        self._engine = create_engine(
            url_object,
            pool_pre_ping=True,
            pool_size=20,
            max_overflow=10,
            pool_recycle=3600,
            pool_timeout=30,
        )

        self._session_factory = sessionmaker(
            bind=self._engine, autoflush=False
        )

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type(OperationalError),
        reraise=True,
    )
    def initialize(self) -> None:
        logger.info(
            f"Attempting to connect to the database with {self._engine} ..."
        )
        try:
            with self._engine.connect():
                logger.info("Database connection established")
        except OperationalError:
            logger.warning("Database connection failed")
            raise

    def get_session(self) -> Generator[Session]:
        """
        Generator for short-lived database session
        """
        session = self._session_factory()
        try:
            yield session
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def close(self) -> None:
        """Gracefully close the database connection"""
        self._engine.dispose()


db = DatabaseManager(
    env_config.DB_USERNAME,
    env_config.DB_PASSWORD,
    env_config.DB_HOST,
    env_config.DB_PORT,
    env_config.DB_NAME,
)


def get_db_session() -> Generator[Session]:
    yield from db.get_session()

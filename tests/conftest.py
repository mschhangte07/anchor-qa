from collections.abc import Generator

import fakeredis
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import get_db_session
from app.core.mem_cache import get_redis_client
from app.main import app
from app.models.refresh_token import RefreshToken
from app.models.user import User


@pytest.fixture
def cache() -> fakeredis.FakeRedis:
    return fakeredis.FakeRedis(decode_responses=True)

@pytest.fixture
def client(
        cache: fakeredis.FakeRedis, monkeypatch: pytest.MonkeyPatch
           ) -> Generator[TestClient]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    User.__table__.create(engine)
    RefreshToken.__table__.create(engine)
    session_factory = sessionmaker(bind=engine, autoflush=False)

    def override_db() -> Generator[Session]:
        with session_factory() as session:
            yield session

    # Never send real emails from a test
    monkeypatch.setattr(
        "app.services.user_service.send_verification_email",
        lambda **kwargs: None,
    )

    app.dependency_overrides[get_db_session] = override_db
    app.dependency_overrides[get_redis_client] = lambda: cache
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()

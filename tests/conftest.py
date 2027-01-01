from collections.abc import Callable, Generator

import fakeredis
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import get_db_session
from app.core.mem_cache import get_redis_client
from app.core.security import password_manager
from app.main import app
from app.models.enum_type import UserStatus
from app.models.refresh_token import RefreshToken
from app.models.user import User

PASSWORD = "A_g00d-password"

@pytest.fixture
def session_factory() -> Generator[sessionmaker[Session]]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    User.__table__.create(engine)
    RefreshToken.__table__.create(engine)
    yield sessionmaker(bind=engine, autoflush=False)
    engine.dispose()

@pytest.fixture
def cache() -> fakeredis.FakeRedis:
    return fakeredis.FakeRedis(decode_responses=True)

@pytest.fixture
def client(
        cache: fakeredis.FakeRedis,
        session_factory: sessionmaker[Session],
        monkeypatch: pytest.MonkeyPatch
           ) -> Generator[TestClient]:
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

@pytest.fixture
def create_user(session_factory: sessionmaker[Session]) -> Callable[[UserStatus], dict[str, str]]:
    def _create_user(status: UserStatus) -> dict[str, str]:
        email = f"{status.value}@example.com"
        with session_factory() as session:
            session.add(User(
                email=email,
                password_hash=password_manager.hash_password(PASSWORD),
                status=status
            ))
            session.commit()
        return {"email": email, "password": PASSWORD}

    return _create_user

@pytest.fixture
def active_user(
        create_user: Callable[[UserStatus], dict[str, str]],
) -> dict[str, str]:
    return create_user(UserStatus.ACTIVE)

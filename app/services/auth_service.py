import logging
import uuid

from sqlalchemy.orm import Session

from app.core.exceptions.authentication import InvalidCredentialsError
from app.core.exceptions.user import (
    AccountSuspendedError,
    EmailNotVerifiedError,
)
from app.core.security import password_manager, token_manager
from app.domain.token import IssuedToken, LoginResult
from app.models.enum_type import UserStatus
from app.repositories.refresh_token_repository import RefreshTokenRepository
from app.repositories.user_repository import UserRepository

logger = logging.getLogger(__name__)

def login(session: Session, email: str, password: str) -> LoginResult:
    user_repository = UserRepository(session)

    password_hash = None

    user = user_repository.get_user_by_email(email)
    if user:
        password_hash = user.password_hash

    is_valid = password_manager.verify_password(
        hashed_password=password_hash, password=password
    )

    if not is_valid or not user:
        raise InvalidCredentialsError()

    if user.deleted_at is not None:
        raise InvalidCredentialsError()

    if user.status == UserStatus.PENDING:
        raise EmailNotVerifiedError
    elif user.status == UserStatus.SUSPENDED:
        raise AccountSuspendedError

    access_token: IssuedToken = token_manager.generate_access_token(user_id=user.id)
    refresh_token: IssuedToken = token_manager.generate_refresh_token(user_id=user.id)

    refresh_token_hash = token_manager.hash_token(refresh_token.token)

    session_family_id = uuid.uuid4()

    refresh_token_repository = RefreshTokenRepository(session)

    refresh_token_repository.create_refresh_token(user_id=user.id, token_hash=refresh_token_hash, expires_at=refresh_token.expires_at, session_family_id=session_family_id)

    session.commit()

    return LoginResult(
        access_token=access_token,
        refresh_token=refresh_token
    )



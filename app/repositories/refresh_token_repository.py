import datetime
import uuid

from sqlalchemy.orm import Session

from app.models.refresh_token import RefreshToken


class RefreshTokenRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create_refresh_token(self, user_id: int, token_hash: str, expires_at: datetime.datetime , session_family_id: uuid.UUID) -> RefreshToken:
        hashed_refresh_token = RefreshToken(
            user_id=user_id,
            token_hash=token_hash,
            family_id=session_family_id,
            expires_at=expires_at,
        )
        self._session.add(hashed_refresh_token)
        self._session.flush()
        return hashed_refresh_token

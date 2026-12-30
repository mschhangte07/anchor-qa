import datetime
import hashlib
import logging
import secrets
import uuid
from typing import ClassVar

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import (
    InvalidHashError,
    VerificationError,
    VerifyMismatchError,
)

from app.core.env_config import env_config
from app.core.exceptions.base import UnauthorizedError
from app.domain.token import IssuedToken, TokenPayload, TokenType

logger = logging.getLogger(__name__)

class PasswordManager:
    def __init__(self) -> None:
        # OWASP minimum requirement
        self._hasher = PasswordHasher(
            time_cost=2,
            memory_cost=19456,
            parallelism=1
        )
        self._dummy_hash = self._hasher.hash(secrets.token_urlsafe(16))

    def hash_password(self, password: str) -> str:
        return self._hasher.hash(password)

    def verify_password(self, hashed_password: str | None, password: str) -> bool:
        try:
            if hashed_password is not None:
                return self._hasher.verify(hashed_password, password)

            return self._hasher.verify(self._dummy_hash, password)
        except VerifyMismatchError:
            return False
        except InvalidHashError:
            logger.error("Invalid hash provided")
            return False
        except VerificationError as e:
            logger.error(f"Password verification error: {e}")
            return False


class TokenManager:
    ACCESS_TOKEN_TTL = datetime.timedelta(minutes=10)
    REFRESH_TOKEN_TTL = datetime.timedelta(days=7)

    ACCESS_CLAIMED_TYPE: ClassVar[TokenType] = "access"
    REFRESH_CLAIMED_TYPE: ClassVar[TokenType] = "refresh"

    def __init__(self) -> None:
        self._algorithm = "HS256"
        self._access_secret = env_config.JWT_ACCESS_SECRET
        self._refresh_secret = env_config.JWT_REFRESH_SECRET

    def _generate_token(self, user_id: int, secret_key: str, token_ttl: datetime.timedelta, claimed_type: TokenType) -> IssuedToken:
        now = datetime.datetime.now(datetime.UTC)
        expires_at = now + token_ttl
        payload = {
            "sub": str(user_id),
            "jti": str(uuid.uuid4()),
            "typ": claimed_type,
            "iat": now,
            "exp": expires_at,
        }

        token = jwt.encode(
            payload, secret_key, algorithm=self._algorithm
        )
        return IssuedToken(token=token, expires_at=expires_at)

    def _decode(self, token: str, secret_key: str, claimed_type: TokenType) -> TokenPayload:
        try:
            decoded_payload = jwt.decode(
                token,
                secret_key,
                algorithms=[self._algorithm],
                options={"require": ["sub", "jti", "typ", "iat", "exp"]},
            )

            if decoded_payload["typ"] != claimed_type:
                raise jwt.InvalidTokenError

            return TokenPayload(
                sub=decoded_payload["sub"],
                jti=decoded_payload["jti"],
                typ=claimed_type,
                iat=datetime.datetime.fromtimestamp(
                    decoded_payload["iat"], tz=datetime.UTC
                ),
                exp=datetime.datetime.fromtimestamp(
                    decoded_payload["exp"], tz=datetime.UTC
                ),
            )
        except jwt.ExpiredSignatureError:
            raise UnauthorizedError("Token has expired") from None
        except jwt.InvalidTokenError:
            raise UnauthorizedError("Invalid token") from None

    def generate_access_token(self, user_id: int) -> IssuedToken:
        return self._generate_token(user_id=user_id, secret_key=self._access_secret, token_ttl=self.ACCESS_TOKEN_TTL, claimed_type=self.ACCESS_CLAIMED_TYPE)

    def verify_access_token(self, token: str) -> TokenPayload:
        return self._decode(token=token, secret_key=self._access_secret, claimed_type=self.ACCESS_CLAIMED_TYPE)

    def generate_refresh_token(self, user_id: int) -> IssuedToken:
        return self._generate_token(user_id=user_id, secret_key=self._refresh_secret, token_ttl=self.REFRESH_TOKEN_TTL, claimed_type=self.REFRESH_CLAIMED_TYPE)

    def verify_refresh_token(self, token: str) -> TokenPayload:
        return self._decode(token=token, secret_key=self._refresh_secret, claimed_type=self.REFRESH_CLAIMED_TYPE)

    @staticmethod
    def hash_token(token: str) -> str:
        return hashlib.sha256(token.encode("utf-8")).hexdigest()


password_manager = PasswordManager()
token_manager = TokenManager()

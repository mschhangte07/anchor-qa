import datetime
from dataclasses import dataclass
from typing import Literal

TokenType = Literal["access", "refresh"]

@dataclass(frozen=True, slots=True)
class TokenPayload:
    sub: str
    jti: str
    typ: TokenType
    iat: datetime.datetime
    exp: datetime.datetime

@dataclass(frozen=True, slots=True)
class IssuedToken:
    token: str
    expires_at: datetime.datetime

@dataclass(frozen=True, slots=True)
class LoginResult:
    access_token: IssuedToken
    refresh_token: IssuedToken

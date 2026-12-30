from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db_session
from app.core.error_response import error_response
from app.core.exceptions.authentication import InvalidCredentialsError
from app.core.exceptions.user import (
    AccountSuspendedError,
    EmailNotVerifiedError,
)
from app.domain.token import LoginResult
from app.schemas.authentication import (
    TokenResponse,
    UserLogin,
)
from app.services.auth_service import login

router = APIRouter(
    prefix="/auth",
    tags=["authentication"],
)

@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    description="Login with email and password",
    responses=error_response(
        InvalidCredentialsError,
        AccountSuspendedError,
        EmailNotVerifiedError,
    ),
)
def password_login(
    response: Response,
    login_data: UserLogin,
    db_session: Session = Depends(get_db_session),
) -> TokenResponse:
    tokens: LoginResult = login(session=db_session, email=login_data.email, password=login_data.password)

    response.set_cookie(
        key="refresh_token",
        value=tokens.refresh_token.token,
        httponly=True,
        samesite="strict",
        secure=True,
        path="/api/v1/auth",
        expires=tokens.refresh_token.expires_at,
    )

    response.headers["Cache-Control"] = "no-store"

    return TokenResponse(
        access_token=tokens.access_token.token,
        token_type="Bearer",
        expires_at=tokens.access_token.expires_at,
    )



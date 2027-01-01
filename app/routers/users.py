import redis as redis
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db_session
from app.core.mem_cache import get_redis_client
from app.schemas.user import UserActivationOut, UserCreate, UserOut
from app.schemas.verification import (
    VerificationCodeRequest,
    VerifyEmailRequest,
    VerifyPasswordResetRequest,
)
from app.services.user_service import (
    execute_password_reset,
    register_new_user,
    request_password_reset,
    request_verification_code,
    verify_and_activate_user,
)

router = APIRouter(
    prefix="/users",
    tags=["users"],
)

@router.post(
    "",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
    description="Create a new user account with the provided email and password."
)
def register_user(
        user_data: UserCreate,
        db_session: Session = Depends(get_db_session),
        mem_cache: redis.Redis = Depends(get_redis_client),
):
    new_user = register_new_user(session=db_session, cache=mem_cache, email=user_data.email, password=user_data.password)
    return new_user

@router.post(
    "/verify-email",
    response_model=UserActivationOut,
    status_code=status.HTTP_200_OK,
    description="Verify an email address"
)
def verify_email(
    verification_data: VerifyEmailRequest,
    db_session: Session = Depends(get_db_session),
    mem_cache: redis.Redis = Depends(get_redis_client),
):
    activate_user = verify_and_activate_user(session=db_session, cache=mem_cache, email=verification_data.email, verification_code=verification_data.verification_code)
    return activate_user

@router.post(
    "/verification-code",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    description="Request a verification code for an email address"
)
def verification_code(
        verification_data: VerificationCodeRequest,
        db_session: Session = Depends(get_db_session),
        mem_cache: redis.Redis = Depends(get_redis_client),
):
    request_verification_code(session=db_session, cache=mem_cache, email=verification_data.email)
    return {
        "message": "If an account exists for this email, we've sent a verification code. Check the spelling and your spam folder",
    }

@router.post(
    '/request-password-reset',
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    description="Request a password reset code"
)
def request_password_reset_code(
        reset_data: VerificationCodeRequest,
        db_session: Session = Depends(get_db_session),
        mem_cache: redis.Redis = Depends(get_redis_client),
):
    request_password_reset(session=db_session, cache=mem_cache, email=reset_data.email)
    return {
        "message": "If an account exists for this email, we've sent a reset code. Check the spelling and your spam folder",
    }

@router.post(
    '/verify-password-reset',
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    description="Request a password reset email"
)
def password_reset(
    verification_data: VerifyPasswordResetRequest,
    db_session: Session = Depends(get_db_session),
    mem_cache: redis.Redis = Depends(get_redis_client),
):
    execute_password_reset(
        session=db_session,
        cache=mem_cache,
        email=verification_data.email,
        password_reset_code=verification_data.password_reset_code,
        new_password=verification_data.new_password,
    )
    return {
        "message": "Password reset successfully",
    }

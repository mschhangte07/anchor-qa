import datetime
import logging

import redis
from sqlalchemy.orm import Session

from app.core.exceptions.base import BadRequestError
from app.core.exceptions.user import UserAlreadyExistsError, UserNotFoundError
from app.core.mail_templating import EmailTemplate, render_email_template
from app.core.security import password_manager
from app.core.setting_config import app_config
from app.models.enum_type import UserStatus
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.services.email_service import send_verification_email
from app.services.verification_service import (
    create_password_reset_code,
    create_verification_code,
    validate_password_reset_code,
    validate_verification_code,
)

logger = logging.getLogger(__name__)

def dispatch_verification_email(cache: redis.Redis, email: str, send_mail_action: bool) -> None:
    # Run this unconditionally for all emails (registered or not) to keep
    # responses indistinguishable and prevent account enumeration.
    verification_code = create_verification_code(
        cache=cache, email=email
    )

    if not send_mail_action:
        return

    current_date = datetime.datetime.now()
    html_content = render_email_template(
        EmailTemplate.EMAIL_VERIFICATION,
        app_name=app_config.app.app_name,
        verification_code=verification_code,
        current_year=current_date.year,
        code_ttl=app_config.security.verification.code_ttl_minutes
    )

    send_verification_email(
        to_email=email,
        subject=f"Welcome to {app_config.app.app_name} - Verify your email",
        html_body=html_content,
    )

def dispatch_password_reset(cache: redis.Redis, email: str, send_mail_action: bool) -> None:
    # Run this unconditionally for all emails (registered or not) to keep
    # responses indistinguishable and prevent account enumeration.
    reset_code = create_password_reset_code(
        cache=cache, email=email
    )

    # Don't send reset code to the un-registered mail ID
    if not send_mail_action:
        return

    current_date = datetime.datetime.now()
    html_content = render_email_template(
        EmailTemplate.PASSWORD_RESET,
        app_name=app_config.app.app_name,
        reset_code=reset_code,
        current_year=current_date.year,
        code_ttl=app_config.security.verification.password_reset_code_ttl_minutes
    )

    send_verification_email(
        to_email=email,
        subject=f"Welcome to {app_config.app.app_name} - Password reset",
        html_body=html_content,
    )

def register_new_user (session: Session, cache: redis.Redis, email: str , password: str,) -> User:
    user_repository = UserRepository(session)
    if user_repository.get_user_by_email(email):
        raise UserAlreadyExistsError(email)

    password_hash: str = password_manager.hash_password(password)
    new_user: User = user_repository.create_user(email, password_hash)

    dispatch_verification_email(cache, new_user.email, send_mail_action=True)

    session.commit()

    return new_user

def request_verification_code(session: Session, cache: redis.Redis, email: str) -> None:
    user_repository = UserRepository(session)

    user = user_repository.get_user_by_email(email)

    send_mail_action = (user is not None and user.status == UserStatus.PENDING)

    dispatch_verification_email(cache, email, send_mail_action)

def verify_and_activate_user(session: Session, cache: redis.Redis, email: str, verification_code: str) -> User:
    is_valid = validate_verification_code(cache=cache, email=email, verification_code=verification_code)
    if not is_valid:
        raise BadRequestError("Invalid or expired verification code")

    user_repository = UserRepository(session)
    user = user_repository.get_user_by_email(email)

    if not user or user.status != UserStatus.PENDING:
        raise BadRequestError("Invalid or expired verification code")

    user.status = UserStatus.ACTIVE
    user.email_verified_at = datetime.datetime.now(datetime.UTC)

    session.commit()

    return user

def request_password_reset(session: Session, cache: redis.Redis, email: str) -> None:
    user_repository = UserRepository(session)
    user = user_repository.get_user_by_email(email)

    send_mail_action = (user is not None)

    dispatch_password_reset(cache, email, send_mail_action)

def execute_password_reset(session: Session, cache: redis.Redis, email: str, password_reset_code: str, new_password: str) -> None:
    is_valid = validate_password_reset_code(cache, email, password_reset_code)
    if not is_valid:
        raise BadRequestError("Invalid or expired verification code")

    user_repository = UserRepository(session)
    user = user_repository.get_user_by_email(email)
    if not user:
        raise UserNotFoundError("User not longer exists")

    user.password_hash = password_manager.hash_password(new_password)

    session.commit()






import logging
import secrets

import redis
from pydantic import EmailStr

from app.core.exceptions.base import TooManyRequestsError
from app.core.exceptions.third_party_services import ThirdPartyServiceError
from app.core.setting_config import app_config
from app.utils.code_generator import code_generator

logger = logging.getLogger(__name__)

def create_verification_code(cache: redis.Redis, email: EmailStr) -> str | None :
    """Generate verification code for email, updates the daily request count atomically,
    and handles automatic TTL expiration.
    """

    count_key = f"verification:count:{email}"
    code_key = f"verification:code:{email}"
    attempt_key = f"verification:attempts:{email}"

    try:
        current_count = cache.incr(count_key)

        if current_count == 1:
            twentyfour_hours_seconds = 86400
            cache.expire(count_key, twentyfour_hours_seconds)

        if current_count > app_config.security.verification.daily_request_limit:
            raise TooManyRequestsError("You have reached the daily limit for verification code requests. Please try again after 24 hours")

        verification_code = code_generator()
        code_ttl_seconds = app_config.security.verification.code_ttl_minutes * 60

        cache.delete(attempt_key)
        cache.set(code_key, verification_code, ex=code_ttl_seconds)

        return verification_code
    except TooManyRequestsError:
        raise
    except redis.RedisError as e:
        logger.exception(
            f"Redis infrastructure failure creating verification code for {email}: {str(e)}"
        )
        raise ThirdPartyServiceError(service_name="Redis Cache") from e
    except Exception as e:
        logger.error(f"Failed to create verification code for {email}")
        raise e

def validate_verification_code(cache: redis.Redis, email: EmailStr, verification_code: str) -> bool:
    """Validate the verification code for email"""
    code_key = f"verification:code:{email}"
    attempt_key = f"verification:attempts:{email}"
    try:
        code_value = cache.get(code_key)
        if code_value is None:
            return False

        attempt_count = cache.incr(attempt_key)
        if attempt_count == 1:
            attempt_count_ttl_seconds = app_config.security.verification.code_ttl_minutes * 60
            cache.expire(attempt_key, attempt_count_ttl_seconds)
        elif attempt_count > 5:
            cache.delete(code_key, attempt_key)
            return False

        if not secrets.compare_digest(verification_code, str(code_value)):
            return False

        cache.delete(code_key, attempt_key)
        return True

    except redis.RedisError as e:
        logger.exception(f"Redis infrastructure failed to retrieve verification code for {email}")
        raise ThirdPartyServiceError(service_name="Redis Cache") from e
    except Exception as e:
        logger.exception(f"Failed to validate verification code for {email}")
        raise e

def create_password_reset_code(cache: redis.Redis, email: EmailStr) -> str | None :
    """Generate password reset code, updates the daily request count atomically,
    and handles automatic TTL expiration.
    """

    count_key = f"password_reset:count:{email}"
    code_key = f"password_reset:code:{email}"
    attempt_key = f"password_reset:attempts:{email}"

    try:
        current_count = cache.incr(count_key)

        if current_count == 1:
            twentyfour_hours_seconds = 86400
            cache.expire(count_key, twentyfour_hours_seconds)

        if current_count > app_config.security.verification.password_reset_daily_request_limit:
            raise TooManyRequestsError("You have reached the daily limit for password reset code requests. Please try again after 24 hours")

        reset_code = secrets.token_urlsafe(32)
        code_ttl_seconds = app_config.security.verification.password_reset_code_ttl_minutes * 60

        cache.delete(attempt_key)
        cache.set(code_key, reset_code, ex=code_ttl_seconds)

        return reset_code
    except TooManyRequestsError:
        raise
    except redis.RedisError as e:
        logger.exception(
            f"Redis infrastructure failure creating password reset code for {email}: {str(e)}"
        )
        raise ThirdPartyServiceError(service_name="Redis Cache") from e
    except Exception as e:
        logger.error(f"Failed to create password reset code for {email}")
        raise e

def validate_password_reset_code(cache: redis.Redis, email: str, password_reset_code: str) -> bool:
    """Validate the code for password reset"""
    code_key = f"password_reset:code:{email}"
    attempt_key = f"password_reset:attempts:{email}"

    try:
        code_value = cache.get(code_key)
        if code_value is None:
            return False

        attempt_count = cache.incr(attempt_key)
        if attempt_count == 1:
            attempt_count_ttl_seconds = app_config.security.verification.password_reset_code_ttl_minutes * 60
            cache.expire(attempt_key, attempt_count_ttl_seconds)
        elif attempt_count > 5:
            cache.delete(code_key, attempt_key)
            return False

        if not secrets.compare_digest(password_reset_code, str(code_value)):
            return False

        cache.delete(code_key, attempt_key)

        return True
    except redis.RedisError as e:
        logger.exception(f"Redis infrastructure failed to retrieve password reset code for {email}")
        raise ThirdPartyServiceError(service_name="Redis Cache") from e
    except Exception as e:
        logger.exception(f"Failed to validate password reset code for {email}")
        raise e

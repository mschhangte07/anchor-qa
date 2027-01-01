import fakeredis

from app.models.enum_type import UserStatus
from app.utils.code_generator import code_generator


def test_suspended_user_cannot_reactivate_account(
        client, create_user, cache: fakeredis.FakeRedis
):
    user = create_user(UserStatus.SUSPENDED)

    code = code_generator()
    cache.set(f"verification:code:{user["email"]}", code)

    reactivation_response = client.post(
        "/api/v1/users/verify-email",
        json={"email": user["email"], "verification_code": code},
    )

    assert reactivation_response.status_code == 400
    assert reactivation_response.json()["error"] == "BadRequestError"

    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": user["email"], "password": user["password"]},
    )

    assert login_response.status_code == 403
    assert login_response.json()["error"] == "AccountSuspendedError"

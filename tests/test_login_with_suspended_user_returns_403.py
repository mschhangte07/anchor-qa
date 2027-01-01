from app.models.enum_type import UserStatus


def test_login_with_suspended_user_returns_403(client, create_user):
    user = create_user(UserStatus.SUSPENDED)

    response = client.post(
        "/api/v1/auth/login",
        json=user
    )

    assert response.status_code == 403
    assert response.json()["error"] == "AccountSuspendedError"

from app.models.enum_type import UserStatus


def test_login_with_unverified_user(client, create_user):
    user = create_user(UserStatus.PENDING)

    response = client.post(
        "/api/v1/auth/login",
        json=user
    )

    assert response.status_code == 403
    assert response.json()["error"] == "EmailNotVerifiedError"

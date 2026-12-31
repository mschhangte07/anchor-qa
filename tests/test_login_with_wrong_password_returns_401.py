def test_login_with_wrong_password_returns_401(client, active_user):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": active_user.get("email"), "password": "wrong_password!"},
    )

    assert response.status_code == 401
    assert response.json()["error"] == "InvalidCredentialsError"

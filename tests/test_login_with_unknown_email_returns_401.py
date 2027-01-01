def test_login_with_unknown_email_returns_401(client, active_user):
    response_wrong_email = client.post(
        "/api/v1/auth/login",
        json={"email": "other@example.com", "password": active_user["password"]})

    assert response_wrong_email.status_code == 401
    assert response_wrong_email.json()["error"] == "InvalidCredentialsError"

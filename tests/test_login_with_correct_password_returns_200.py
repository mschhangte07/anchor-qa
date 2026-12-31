def test_login_with_correct_password_returns_200(client, active_user):
    response = client.post(
        "/api/v1/auth/login",
        json=active_user,
    )

    assert response.status_code == 200
    assert response.json()["access_token"]

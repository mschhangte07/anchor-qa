import fakeredis
from fastapi.testclient import TestClient

EMAIL = "user@example.com"

def test_new_code_works_after_five_wrong_guesses(
        client: TestClient, cache: fakeredis.FakeRedis
) -> None:
    # Arrange: register, then use up all five guesses
    client.post(
        "/api/v1/users",
        json={"email": EMAIL, "password": "A_g00d-password"},
    )
    for _ in range(5):
        response = client.post(
            "/api/v1/users/verify-email",
            json={"email": EMAIL, "verification_code": "wrong_code!"}
        )
        assert response.status_code == 400

    # Act: request a new code and enter it correctly
    client.post(
        "/api/v1/users/verification-code",
        json={"email": EMAIL}
    )
    code = cache.get(f"verification:code:{EMAIL}")
    response = client.post(
        "/api/v1/users/verify-email",
        json={"email": EMAIL, "verification_code": code}
    )

    # Assert
    assert response.status_code == 200
    assert response.json()["status"] == "active"

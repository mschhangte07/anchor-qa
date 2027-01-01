from app.models.enum_type import UserStatus
from app.utils.code_generator import code_generator


def test_verify_email_without_requested_code_returns_400(
        client, create_user
):
    user = create_user(UserStatus.PENDING)
    faked_code = code_generator()

    response_from_faked_code = client.post(
        "/api/v1/users/verify-email",
        json={"email": user["email"], "verification_code": faked_code},
    )

    assert response_from_faked_code.status_code == 400
    assert response_from_faked_code.json()["error"] == "BadRequestError"

from app.core.security import token_manager
from app.models.refresh_token import RefreshToken


def test_login_stores_only_the_refresh_token_hash(
        client, active_user, session_factory
):
    response = client.post(
        "/api/v1/auth/login",
        json=active_user
    )

    raw_token = response.cookies["refresh_token"]

    with session_factory() as session:
        saved = session.query(RefreshToken).one()

    assert saved.token_hash != raw_token
    assert saved.token_hash == token_manager.hash_token(raw_token)
    assert not saved.is_revoked

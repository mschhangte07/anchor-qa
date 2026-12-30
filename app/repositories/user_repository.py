import datetime

from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create_user(self, email: str, password_hash: str) -> User:
        new_user = User(
            email=email,
            password_hash=password_hash,
        )
        self._session.add(new_user)
        self._session.flush()
        return new_user

    def get_user_by_email(self, email: str) -> User | None:
        return self._session.query(User).filter(User.email == email).first()

    def get_user_by_id(self, user_id: int) -> User | None:
        return self._session.query(User).filter(User.id == user_id).first()

    def mark_email_as_verified(self, email: str) -> User | None:
        user = self.get_user_by_email(email)
        if not user:
            return None

        if user.email_verified_at is None:
            user.email_verified_at = datetime.datetime.now(datetime.UTC)
            self._session.commit()
            self._session.refresh(user)

        return user

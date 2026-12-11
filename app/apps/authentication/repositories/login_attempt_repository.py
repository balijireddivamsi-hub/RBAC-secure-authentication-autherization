from sqlalchemy.orm import Session
from app.apps.authentication.models.login_attempt import LoginAttempt


class LoginAttemptRepository:

    def create(self, db: Session, attempt_data: dict):
        attempt = LoginAttempt(**attempt_data)
        db.add(attempt)
        return attempt

    def get_user_attempts(self, db: Session, user_id: int):
        return (
            db.query(LoginAttempt)
            .filter(LoginAttempt.user_id == user_id)
            .order_by(LoginAttempt.attempted_at.desc())
            .all()
        )


login_attempt_repository = LoginAttemptRepository()
from sqlalchemy.orm import Session
from app.apps.authentication.models.password_reset_token import (
    PasswordResetToken
)

class PasswordResetRepository:
    def create_token(self,db:Session,token_data:dict):
        new_token = PasswordResetToken(**token_data)

        db.add(new_token)
        db.commit()
        db.refresh(new_token)
        return new_token

    def get_token_by_hash(self,db:Session,token_has:str):
        return (
            db.query(PasswordResetToken)
                .filter(PasswordResetToken.token_hash == token_has)
                .first()
        )

    def invalidate_user_tokens(self, db: Session, user_id: int):
        db.query(PasswordResetToken).filter(
            PasswordResetToken.user_id == user_id,
            PasswordResetToken.is_used == False
        ).update(
            {"is_used": True},
            synchronize_session=False
        )

        db.commit()

    def mark_token_used(self, db: Session, token):
        token.is_used = True

        db.commit()
        db.refresh(token)

        return token

password_reset_repository = PasswordResetRepository()
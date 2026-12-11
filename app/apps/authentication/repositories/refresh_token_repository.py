from sqlalchemy.orm import Session
from app.apps.authentication.models.refresh_token import RefreshToken

class RefreshTokenRepository:

    def create(self, db: Session, token_data: dict):
        token_record = RefreshToken(**token_data)
        db.add(token_record)
        return token_record

    def get_by_hash(self, db: Session, token_hash: str):
        return (
            db.query(RefreshToken)
            .filter(RefreshToken.token_hash == token_hash)
            .with_for_update()
            .first()
        )


refresh_token_repository = RefreshTokenRepository()
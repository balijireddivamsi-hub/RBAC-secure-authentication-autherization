from sqlalchemy.orm import Session
from app.apps.users.repositories.user_repository import user_repository
from app.apps.authentication.schemas.auth import (
    LoginRequest,
    TokenResponse
)
from app.core.security import (
    verify_password,
    create_access_token,
    hash_password
)
from app.apps.authentication.repositories.password_reset_repository import (
    password_reset_repository
)
from app.apps.authentication.repositories.refresh_token_repository import (
    refresh_token_repository
)
from app.apps.authentication.repositories.login_attempt_repository import (
    login_attempt_repository
)
import secrets
import hashlib
from datetime import datetime, timedelta, timezone
from app.core.config import settings
from app.apps.users.models.user import User


class AuthService:

        # def login(self,db: Session,login_data: LoginRequest) -> TokenResponse:
        #     #1 Find user using email
        #     user = user_repository.get_user_by_email(db,login_data.email)

        #     #2 check whether user exists
        #     if user is None:
        #         raise ValueError("Invalid email or password")

        #     #3check whether user is active
        #     if not user.is_active:
        #         raise ValueError("User Account is inactive")

        #     #4 verify password
        #     is_password_valid = verify_password(
        #         login_data.password,
        #         user.hashed_password
        #     )

        #     if not is_password_valid:
        #         raise ValueError("Invalid email or password")

        #     #5 Generate JWT access token
        #     # access_token = create_access_token(user.user_id)

        #     #6 refresh token
        #     refresh_token = self.create_refresh_token(db,user.user_id)
            
        #     try:
        #         db.commit()
        #         # this will generate access token and return both tokens
        #         return self._create_token_response(
        #             user.user_id,
        #             refresh_token
        #         )
        #     except Exception:
        #         db.rollback()
        #         raise
    def login(
        self,
        db,
        login_data: LoginRequest,
        ip_address: str | None = None,
        user_agent: str | None = None
    ) -> TokenResponse:

        email = str(login_data.email).lower()
        now = datetime.now(timezone.utc)

        # Lock the user row while checking and updating login attempts.
        user = (
            db.query(User)
            .filter(User.email == email)
            .with_for_update()
            .first()
        )

        # Case 1: User does not exist.
        if user is None:

            self.record_login_attempt(
                db=db,
                email=email,
                user_id=None,
                ip_address=ip_address,
                user_agent=user_agent,
                is_successful=False,
                failure_reason="invalid_credentials"
            )

            db.commit()

            raise ValueError("Invalid email or password")

        # Case 2: User account is inactive.
        if not user.is_active:

            self.record_login_attempt(
                db=db,
                email=email,
                user_id=user.user_id,
                ip_address=ip_address,
                user_agent=user_agent,
                is_successful=False,
                failure_reason="inactive_account"
            )

            db.commit()

            raise ValueError("Invalid email or password")
       

        # Case 3: Account is currently locked.
        if user.locked_until is not None and user.locked_until > now:

            self.record_login_attempt(
                db=db,
                email=email,
                user_id=user.user_id,
                ip_address=ip_address,
                user_agent=user_agent,
                is_successful=False,
                failure_reason="account_locked"
            )

            db.commit()

            raise ValueError("Account Locked")

        # Case 4: Previous account lock has expired.
        if user.locked_until is not None and user.locked_until <= now:
            user.failed_login_attempts = 0
            user.locked_until = None

        # Case 5: Incorrect password.
        if not verify_password(
            login_data.password,
            user.hashed_password
        ):

            user.failed_login_attempts += 1
            user.last_failed_login_at = now

            failure_reason = "invalid_password"

            # Lock account after 5 consecutive failures.
            if user.failed_login_attempts >= 3:

                user.locked_until = now + timedelta(minutes=5)
                failure_reason = "account_locked"

            self.record_login_attempt(
                db=db,
                email=email,
                user_id=user.user_id,
                ip_address=ip_address,
                user_agent=user_agent,
                is_successful=False,
                failure_reason=failure_reason
            )

            db.commit()

            raise ValueError("Invalid email or password")

        # Case 6: Successful login.
        try:

            user.failed_login_attempts = 0
            user.locked_until = None

            refresh_token = self.create_refresh_token(
                db,
                user.user_id
            )

            self.record_login_attempt(
                db=db,
                email=email,
                user_id=user.user_id,
                ip_address=ip_address,
                user_agent=user_agent,
                is_successful=True
            )

            db.commit()

            return self._create_token_response(
                user.user_id,
                refresh_token
            )

        except Exception:
            db.rollback()
            raise


    def change_password(self,db: Session,current_user,password_data):
        #verify current password
        if not verify_password(
                password_data.current_password,
                current_user.hashed_password
            ):
            raise ValueError("Currrent Password is incorrect")
        #prevent reusing the same password
        if verify_password(
            password_data.new_password,
            current_user.hashed_password
        ):
            raise ValueError("New Password must be different from current password")
        # Hash new password
        new_hashed_password = hash_password(
            password_data.new_password
        )
        # update password in database
        user_repository.update_user(
                db,
                current_user.user_id,
                {"hashed_password":new_hashed_password}
            )
        return {"message":"Password changed successfully"}

    def forgot_password(self, db: Session, email: str):

        user = user_repository.get_user_by_email(db, email)

        # Return the same response whether the email exists or not.
        if user is None or not user.is_active:
            return {
                "message": (
                    "If the account exists, password reset "
                    "instructions will be sent."
                )
            }

        # Generate a cryptographically secure random token.
        reset_token = secrets.token_urlsafe(32)

        # Store only the SHA-256 hash.
        token_hash = hashlib.sha256(
            reset_token.encode("utf-8")
        ).hexdigest()

        # Expiration after 15 minutes.
        expires_at = datetime.now(timezone.utc) + timedelta(
            minutes=15
        )

        # Invalidate previously generated reset tokens.
        password_reset_repository.invalidate_user_tokens(
            db,
            user.user_id
        )

        # Store the new reset token.
        password_reset_repository.create_token(
            db,
            {
                "user_id": user.user_id,
                "token_hash": token_hash,
                "expires_at": expires_at,
                "is_used": False
            }
        )

        # Development only: replace with email delivery later.
        print("\nPASSWORD RESET TOKEN:", reset_token)
        print("RESET TOKEN EXPIRES AT:", expires_at, "\n")

        return {
            "message": (
                "If the account exists, password reset "
                "instructions will be sent."
            )
        }

    def reset_password(self,db: Session,token: str,new_password: str):

        # Hash the token received from the user.
        token_hash = hashlib.sha256(
            token.encode("utf-8")
        ).hexdigest()

        reset_record = password_reset_repository.get_token_by_hash(
            db,
            token_hash
        )

        if reset_record is None:
            raise ValueError("Invalid or expired reset token")

        if reset_record.is_used:
            raise ValueError("Reset token has already been used")

        current_time = datetime.now(timezone.utc)

        # Protect against expired tokens.
        if reset_record.expires_at <= current_time:
            raise ValueError("Reset token has expired")

        user = user_repository.get_user_by_id(
            db,
            reset_record.user_id
        )

        if user is None or not user.is_active:
            raise ValueError("Invalid or expired reset token")

        # Hash and update the new password.
        new_hashed_password = hash_password(new_password)

        user_repository.update_user(
            db,
            user.user_id,
            {
                "hashed_password": new_hashed_password
            }
        )

        # Mark the token as used.
        password_reset_repository.mark_token_used(
            db,
            reset_record
        )

        return {
            "message": "Password reset successfully"
        }

    def _generate_refresh_token(self):
        return secrets.token_urlsafe(64)

    def _hash_refresh_token(self,token:str):
        return hashlib.sha256(token.encode("utf-8")).hexdigest()

    def _create_token_response(self,user_id:int,refresh_token:str):
        from app.apps.authentication.schemas.auth import TokenResponse

        access_token = create_access_token(user_id)

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )

    def create_refresh_token(self, db: Session, user_id: int):

        refresh_token = self._generate_refresh_token()

        token_hash = self._hash_refresh_token(refresh_token)

        expires_at = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )

        refresh_token_repository.create(
            db,
            {
                "user_id": user_id,
                "token_hash": token_hash,
                "expires_at": expires_at,
                "is_revoked": False
            }
        )

        return refresh_token

    def refresh_access_token(self,db:Session,raw_token: str):
        token_hash = self._hash_refresh_token(raw_token)

        try:
            token_record = refresh_token_repository.get_by_hash(
                db,
                token_hash
            )

            if token_record is None:
                raise ValueError("Invalid refresh token")

            if token_record.is_revoked:
                raise ValueError("Refresh token has been revoked")

            if token_record.expires_at <= datetime.now(timezone.utc):
                raise ValueError("Refresh token has expired")

            user = user_repository.get_user_by_id(
                db,
                token_record.user_id
            )

            if user is None or not user.is_active:
                raise ValueError("Invalid refresh token")

            # Revoke the old refresh token.
            token_record.is_revoked = True

            # Generate a replacement refresh token.
            new_refresh_token = self.create_refresh_token(
                db,
                user.user_id
            )

            # Commit rotation atomically.
            db.commit()

            return self._create_token_response(
                user.user_id,
                new_refresh_token
            )

        except Exception:
            db.rollback()
            raise

    def logout(self,db:Session,raw_token:str):
        token_hash = self._hash_refresh_token(raw_token)

        try:
            token_record = refresh_token_repository.get_by_hash(
                db,
                token_hash
            )

            if token_record is not None and not token_record.is_revoked:
                token_record.is_revoked = True
                db.commit()

            return {
                "message": "Logged out successfully"
            }

        except Exception:
            db.rollback()
            raise
    def record_login_attempt(
        self,
        db,
        email: str,
        user_id: int | None,
        ip_address: str | None,
        user_agent: str | None,
        is_successful: bool,
        failure_reason: str | None = None
        ):
        login_attempt_repository.create(
            db,
            {
                "user_id": user_id,
                "email": email,
                "ip_address": ip_address,
                "user_agent": user_agent,
                "is_successful": is_successful,
                "failure_reason": failure_reason
            }
        )    


auth_service = AuthService()
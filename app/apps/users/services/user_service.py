from sqlalchemy.orm import Session

from app.apps.users.schemas.user import UserCreate,UserUpdate
from app.apps.users.repositories.user_repository import user_repository
from app.core.security import hash_password

class UserService:

    # 1. User Registration
    def create_user(self,db: Session,user_data: UserCreate):

        # Check duplicate email
        existing_user = user_repository.get_user_by_email(
            db,
            user_data.email
        )

        if existing_user:
            raise ValueError("Email already registered")

        # Hash password
        hashed_password = hash_password(
            user_data.password
        )

        # Prepare database data
        new_user_data = {
            "user_name": user_data.user_name,
            "email": user_data.email,
            "hashed_password": hashed_password
        }

        return user_repository.create_user(
            db,
            new_user_data
        )

    # 2. Get User By ID
    def get_user_by_id(self,db: Session,user_id: int):

        user = user_repository.get_user_by_id(
            db,
            user_id
        )

        if user is None:
            raise ValueError("User not found")

        return user

    # 3. Get User By Email
    def get_user_by_email(self,db: Session,email: str):

        user = user_repository.get_user_by_email(
            db,
            email
        )

        if user is None:
            raise ValueError("User not found")

        return user

    # 4. Get All Users
    def get_all_users(self,db: Session):

        return user_repository.get_all_users(db)

    # 5. Update User
    def update_user(self,db: Session,user_id: int,update_data: UserUpdate):

        user = self.get_user_by_id(
            db,
            user_id
        )

        # Convert Pydantic schema to dictionary
        data = update_data.model_dump(
            exclude_unset=True
        )

        # Remove fields explicitly supplied as None
        data = {
            key: value
            for key, value in data.items()
            if value is not None
        }

        # Check duplicate email
        new_email = data.get("email")

        if new_email and new_email != user.email:

            existing_user = user_repository.get_user_by_email(
                db,
                new_email
            )

            if existing_user:
                raise ValueError("Email already registered")

        if not data:
            return user

        return user_repository.update_user(db,user_id,data)

    # 6. Delete User
    def delete_user(self,db: Session,user_id: int):

        user = self.get_user_by_id(
            db,
            user_id
        )

        return user_repository.delete_user(db,user_id)

user_service = UserService() 
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime

#user registration Schema
class UserCreate(BaseModel):

    user_name: str = Field(
        min_length=3,
        max_length=36
    )
    email: str = Field(
        max_length=50
    )
    password: str = Field(
        min_length=6,
        max_length=128
    )
    
#user upadete schema
class UserUpdate(BaseModel):
    user_name: str | None = Field(
        default=None,
        min_length=3,
        max_length=36
    )
    email: EmailStr | None = Field(
        default=None,
        max_length=50
    )

#user response schema
class UserResponse(BaseModel):
    user_id: int
    user_name: str
    email: EmailStr
    is_active: bool
    role:str
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )
        
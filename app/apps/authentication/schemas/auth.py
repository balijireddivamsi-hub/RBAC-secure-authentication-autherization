from pydantic import BaseModel,EmailStr,Field


#recieves email and password from the user
class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8,max_length=128)


#Returns the JWT access token
#token_type indicates that the token user bearer authentication
class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    expires_in: int
    token_type: str = 'bearer'


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=8,max_length=128)
    new_password: str = Field(min_length=8,max_length=128)

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=20,max_length=128)
    new_password: str = Field(min_length=8,max_length=128)

 #above schema handles 
   #Email submitted when requesting a reset
   # Reset token received by the user
   # New password submitted with token      

class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(
        min_length=20,
        max_length=200
    )    
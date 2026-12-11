from pwdlib import PasswordHash
from datetime import datetime,timedelta,timezone
import jwt
from app.core.config import settings

#password hashing
password_hash = PasswordHash.recommended()

def hash_password(password: str) -> str:
    """
    Generate a secure password hash.
    """
    if not isinstance(password,(str,bytes)):
        raise TypeError(f"Password Must be string or bytes , received {type(password).__name__}")
    return password_hash.hash(password)

def verify_password(plain_password: str,hashed_password: str) -> bool:
    """
    Verify a password against its stored hash
    """
    return password_hash.verify(plain_password,hashed_password)

#JWT Access Token Generation
def create_access_token(user_id: int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub":str(user_id),"exp":expire}

    token = jwt.encode(payload,settings.SECRET_KEY,algorithm=settings.ALGORITHM)
    return token

#JWT access token validation
def decode_access_token(token: str) -> dict:
    payload = jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM]
    )
    return payload
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.core.dependencies import  get_current_user

from app.apps.authentication.schemas.auth import (
    LoginRequest,
    TokenResponse,
    ChangePasswordRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    RefreshTokenRequest
)

from app.apps.authentication.services.auth_service import auth_service
from fastapi import Request


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


# Login API
@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK
)
def login(
    request: Request,
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    try:

        ip_address = (
            request.client.host
            if request.client
            else None
        )

        user_agent = request.headers.get("user-agent")

        return auth_service.login(
            db,
            login_data,
            ip_address=ip_address,
            user_agent=user_agent
        )

    except ValueError as err:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(err),
            headers={"WWW-Authenticate": "Bearer"}
        )

# Change Password API
@router.post("/change-password")
def change_password(
    password_data: ChangePasswordRequest,
    db:Session = Depends(get_db),
    current_user = Depends(get_current_user)
    ):
    try:
        return auth_service.change_password(
            db,
            current_user,
            password_data
        )
    except ValueError as err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(err))

@router.post("/forgot-password")
def forgot_password(
        request_data: ForgotPasswordRequest,
        db: Session = Depends(get_db)
    ):
    return auth_service.forgot_password(
        db,
        request_data.email
    )

@router.post("/reset-password")
def reset_password(
        request_data: ResetPasswordRequest,
        db: Session = Depends(get_db)
    ):
    try:
        return auth_service.reset_password(
            db,
            request_data.token,
            request_data.new_password
        )

    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err)
        )
@router.post("/refresh", response_model=TokenResponse)
def refresh_token(
    request_data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    try:
        return auth_service.refresh_access_token(
            db,
            request_data.refresh_token
        )

    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(err)
        )

@router.post("/logout")
def logout(
    request_data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    return auth_service.logout(
        db,
        request_data.refresh_token
    )    
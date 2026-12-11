from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.apps.users.schemas.user import (UserCreate,UserUpdate,UserResponse)
from app.apps.users.services.user_service import user_service
from app.core.dependencies import get_current_user
from app.core.dependencies import get_current_user,require_role

router = APIRouter(
    prefix="/api/users",
    tags=["Users"]
)
# 1. Register User
@router.post("/register",response_model=UserResponse,
    status_code=status.HTTP_201_CREATED)
def register_user(user_data: UserCreate,db: Session = Depends(get_db)):
    try:
        return user_service.create_user(db, user_data)
    except ValueError as err:
        if str(err) == "Email already registered":
            raise HTTPException(
                status_code=409,
                detail=str(err)
            )
        raise HTTPException(status_code=400, detail=str(err))
# 2. Get All Users
@router.get("/",response_model=list[UserResponse])
def get_all_users(db: Session = Depends(get_db),current_user = Depends(require_role("admin"))):
    return user_service.get_all_users(db)
# 3. Get User By Email
@router.get("/email/{email}",response_model=UserResponse)
def get_user_by_email(email: str,db: Session = Depends(get_db),current_user = Depends(require_role("admin"))):
    try:
        return user_service.get_user_by_email(db, email)
    except ValueError as err:
        raise HTTPException(
            status_code=404,
            detail=str(err)
        )

#this is only for administrations    
@router.get("/admin-only")
def admin_dashboard(current_user=Depends(require_role("admin"))):
    return{
        "message":"Welcome To Admin Dashboard",
        "user_id":current_user.user_id,
        "user_name": current_user.user_name,
        "role": current_user.role
    }    
@router.get("/user-access")
def user_access(current_user=Depends(require_role("admin","user"))):
    return{
        "message":"You have access",
        "user_id":current_user.user_id,
        "user_name":current_user.user_name,
        "role":current_user.role
    }
@router.get("/me",response_model=UserResponse)
def get_my_profile(current_user = Depends(get_current_user)):
    return current_user

# 4. Get User By ID
@router.get("/{user_id}",response_model=UserResponse)
def get_user_by_id(user_id: int,db: Session = Depends(get_db),current_user = Depends(require_role("admin"))):
    try:
        return user_service.get_user_by_id(db, user_id)
    except ValueError as err:
        raise HTTPException(
            status_code=404,
            detail=str(err)
        )
# 5. Update User
@router.patch("/{user_id}",response_model=UserResponse)
def update_user(user_id: int,update_data: UserUpdate,db: Session = Depends(get_db),current_user = Depends(require_role("admin"))):
    try:
        return user_service.update_user(db,user_id,update_data)
    except ValueError as err:
        if str(err) == "Email already registered":
            raise HTTPException(status_code=409, detail=str(err))

        raise HTTPException(status_code=404, detail=str(err))
# 6. Delete User
@router.delete("/{user_id}",response_model=UserResponse)
def delete_user(user_id: int,db: Session = Depends(get_db),current_user = Depends(require_role("admin"))):
    try:
        return user_service.delete_user(db, user_id)

    except ValueError as err:
        raise HTTPException(
            status_code=404,
            detail=str(err)
        )
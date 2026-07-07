from app.service import get_user_service, UserService
from app.schemas import (
    UserCreate, 
    UserLogin, 
    UserLoginRead, 
    UserCreateRead,
    UserProfileRead
)
from app.models import UserModel
from fastapi import APIRouter, Depends
from app.auth import get_current_user, create_access_token


router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserCreateRead, status_code=201)
async def register(
    dto: UserCreate,
    service: UserService = Depends(get_user_service),
) -> UserModel:
    return await service.create_user(dto)

@router.post("/login", response_model=UserLoginRead, status_code=200)
async def login(
    dto: UserLogin,
    service: UserService = Depends(get_user_service),
) -> UserLoginRead:
    user = await service.login_user(dto)
    access_token = create_access_token(user)
    return UserLoginRead(
        id=user.id,
        name=user.name,
        user_name=user.user_name,
        email=user.email,
        last_login=user.last_login,
        access_token=access_token
    )

@router.get("/profile", response_model=UserProfileRead, status_code=200)
async def get_profile(
    current_user: UserModel = Depends(get_current_user)
) -> UserModel:
    return current_user
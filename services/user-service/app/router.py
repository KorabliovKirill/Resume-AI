from app.service import get_user_service, UserService
from app.schemas import UserCreate, UserLogin, UserLoginRead, UserCreateRead
from app.models import UserModel
from fastapi import APIRouter, Depends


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
) -> UserModel:
    return await service.login_user(dto)
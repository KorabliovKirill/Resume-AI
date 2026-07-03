from app.repository import get_user_repository, UserRepository
from fastapi import Depends
from app.schemas import UserCreate, UserLogin
from app.models import UserModel
from app.security import hash_password, verify_password
from app.exceptions import InvalidCredentialError
from datetime import datetime, timezone


class UserService:
    def __init__(self, repository: UserRepository):
        self.repository = repository

    async def create_user(self, dto: UserCreate) -> UserModel:
        user = UserModel(
            name=dto.name,
            user_name=dto.user_name,
            email=dto.email,
            hashed_password=hash_password(dto.password)
        )
        await self.repository.create_user(user)
        await self.repository.commit()
        return user

    async def login_user(self, dto: UserLogin) -> UserModel:
        user = await self.repository.get_by_user_name(dto.user_name)

        if not user:
            raise InvalidCredentialError()
        if not verify_password(dto.password, user.hashed_password):
            raise InvalidCredentialError()
        
        user.last_login = datetime.now(timezone.utc)
        await self.repository.commit()
        return user


async def get_user_service(
        repository: UserRepository = Depends(get_user_repository)
) -> UserService:
    return UserService(repository)
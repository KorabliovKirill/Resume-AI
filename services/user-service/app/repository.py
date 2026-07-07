from app.session import get_user_session
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from app.models import UserModel
from fastapi import Depends
from sqlalchemy import select
from app.exceptions import UserAlreadyExistsError
import uuid


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def commit(self) -> None:
        await self.session.commit()

    async def create_user(self, user: UserModel) -> UserModel:
        self.session.add(user)
        try:
            await self.session.flush()
        except IntegrityError:
            await self.session.rollback()
            raise UserAlreadyExistsError(field="username or email")
        return user
    
    async def get_by_user_name(self, user_name: str) -> UserModel | None:
        result = await self.session.execute(
            select(UserModel).where(
                UserModel.user_name == user_name
            )
        )
        return result.scalar_one_or_none()
    
    async def get_by_id(self, id: uuid.UUID) -> UserModel | None:
        result = await self.session.execute(
            select(UserModel).where(
                UserModel.id == id
            )
        )
        return result.scalar_one_or_none()


async def get_user_repository(
        session: AsyncSession = Depends(get_user_session)
) -> UserRepository:
    return UserRepository(session)
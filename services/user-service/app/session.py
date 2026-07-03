from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from app.config import user_settings
from typing import AsyncGenerator


engine = create_async_engine(user_settings.database_url, echo=True)

async_session_factory = async_sessionmaker(engine, expire_on_commit=False)

async def get_user_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as session:
        yield session


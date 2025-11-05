from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.postgre.repositories.user_repository import UserRepository
from src.models.postgre.settings.connection import db_connection_handler


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency function to get database session
    """
    db_connection_handler.connect_to_db()
    engine = db_connection_handler.get_engine()

    async_session_maker = db_connection_handler.get_sessionmaker()
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


# Type alias for dependency injection
SessionDep = Annotated[AsyncSession, Depends(get_db_session)]


async def get_user_repository(session: SessionDep) -> UserRepository:
    """
    Dependency function to get UserRepository
    """
    return UserRepository(session)


UserRepositoryDep = Annotated[UserRepository, Depends(get_user_repository)]

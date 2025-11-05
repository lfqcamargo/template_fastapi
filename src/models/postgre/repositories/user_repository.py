from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.postgre.entities.user import User


class UserRepository:
    """
    User repository
    """

    def __init__(self, session: AsyncSession):
        """
        Initialize repository
        """
        self.__session = session

    async def list_all(self) -> list[User]:
        """
        List all users
        """
        stmt = select(User)
        result = await self.__session.execute(stmt)

        return list(result.scalars().all())

    async def find_by_id(self, user_id: UUID) -> User | None:
        """
        Find user by id
        """
        stmt = select(User).where(User.id == user_id)
        result = await self.__session.execute(stmt)
        return result.scalar_one_or_none()

    async def find_by_email(self, email: str) -> User | None:
        """
        Find user by email
        """
        stmt = select(User).where(User.email == email)
        result = await self.__session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, name: str, email: str, password: str) -> User:
        """
        Create a new user
        """
        new_user = User(name=name, email=email, password=password)

        self.__session.add(new_user)
        await self.__session.flush()
        await self.__session.commit()
        await self.__session.refresh(new_user)
        return new_user

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.postgre.entities.user import User


class UserRepository:
    """
    User repository
    """

    def __init__(self, session: Session):
        """
        Initialize repository
        """
        self.__session = session

    def list_all(self) -> list:
        """
        List all users
        """
        stmt = select(User)
        result = self.__session.execute(stmt)

        return list[User](result.scalars().all())

    def find_by_id(self, user_id: UUID) -> User | None:
        """
        Find user by id
        """
        stmt = select(User).where(User.id == user_id)
        result = self.__session.execute(stmt)
        return result.scalar_one_or_none()

    def find_by_email(self, email: str) -> User | None:
        """
        Find user by email
        """
        stmt = select(User).where(User.email == email)
        result = self.__session.execute(stmt)
        return result.scalar_one_or_none()

    def create(self, name: str, email: str, password: str) -> User:
        """
        Create a new user
        """
        new_user = User()
        new_user.name = name
        new_user.email = email
        new_user.password = password

        self.__session.add(new_user)
        self.__session.flush()
        self.__session.commit()
        self.__session.refresh(new_user)
        return new_user

from __future__ import annotations

from typing import TYPE_CHECKING

from src.models.postgre.repositories.user_repository import UserRepository
from src.views.schemas.user_schema import UserResponseSchema

if TYPE_CHECKING:
    from src.models.postgre.settings.dependencies import SessionDep


def list_users_controller(
    session: SessionDep,
) -> list[UserResponseSchema]:
    """
    List all users
    """
    repository = UserRepository(session)
    users = repository.list_all()

    return [UserResponseSchema.model_validate(user) for user in users]

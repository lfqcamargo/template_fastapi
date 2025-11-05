from __future__ import annotations

from src.models.postgre.settings.dependencies import UserRepositoryDep
from src.views.schemas.user_schema import UserResponseSchema


async def list_users_controller(
    repository: UserRepositoryDep,
) -> list[UserResponseSchema]:
    """
    List all users
    """
    users = await repository.list_all()

    return [UserResponseSchema.model_validate(user) for user in users]

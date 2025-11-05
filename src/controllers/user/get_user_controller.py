from __future__ import annotations

from uuid import UUID

from src.core.exceptions import UserNotFoundError
from src.models.postgre.settings.dependencies import UserRepositoryDep
from src.views.schemas.user_schema import UserResponseSchema


async def get_user_controller(
    user_id: UUID,
    repository: UserRepositoryDep,
) -> UserResponseSchema:
    """
    Get user by id
    """
    user = await repository.find_by_id(user_id)

    if not user:
        raise UserNotFoundError(str(user_id))

    return UserResponseSchema.model_validate(user)

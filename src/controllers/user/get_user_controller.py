from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID

from src.core.exceptions import UserNotFoundError
from src.models.postgre.repositories.user_repository import UserRepository
from src.views.schemas.user_schema import UserResponseSchema

if TYPE_CHECKING:
    from src.models.postgre.settings.dependencies import SessionDep


def get_user_controller(
    user_id: UUID,
    session: SessionDep,
) -> UserResponseSchema:
    """
    Get user by id
    """
    repository = UserRepository(session)
    user = repository.find_by_id(user_id)

    if not user:
        raise UserNotFoundError(str(user_id))

    return UserResponseSchema.model_validate(user)

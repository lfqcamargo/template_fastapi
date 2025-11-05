from __future__ import annotations

from typing import TYPE_CHECKING

from src.core.exceptions import UserAlreadyExistsError
from src.core.security import get_password_hash
from src.models.postgre.repositories.user_repository import UserRepository
from src.views.schemas.user_schema import CreateUserSchema, UserResponseSchema

if TYPE_CHECKING:
    from src.models.postgre.settings.dependencies import SessionDep


def create_user_controller(
    user_data: CreateUserSchema,
    session: SessionDep,
) -> UserResponseSchema:
    """
    Create a new user
    """
    repository = UserRepository(session)

    # Check if user already exists
    existing_user = repository.find_by_email(user_data.email)
    if existing_user:
        raise UserAlreadyExistsError(user_data.email)

    # Hash password before saving
    hashed_password = get_password_hash(user_data.password)

    user = repository.create(
        name=user_data.name,
        email=user_data.email,
        password=hashed_password,
    )

    return UserResponseSchema.model_validate(user)

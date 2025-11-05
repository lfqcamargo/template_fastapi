from __future__ import annotations

from src.core.exceptions import UserAlreadyExistsError
from src.core.security import get_password_hash
from src.models.postgre.settings.dependencies import UserRepositoryDep
from src.views.schemas.user_schema import CreateUserSchema, UserResponseSchema


async def create_user_controller(
    user_data: CreateUserSchema,
    repository: UserRepositoryDep,
) -> UserResponseSchema:
    """
    Create a new user
    """
    # Check if user already exists
    existing_user = await repository.find_by_email(user_data.email)
    if existing_user:
        raise UserAlreadyExistsError(user_data.email)

    # Hash password before saving
    hashed_password = get_password_hash(user_data.password)

    user = await repository.create(
        name=user_data.name,
        email=user_data.email,
        password=hashed_password,
    )

    return UserResponseSchema.model_validate(user)

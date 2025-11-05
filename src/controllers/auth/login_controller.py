from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING
from uuid import UUID

from src.core.exceptions import InvalidCredentialsError
from src.core.security import create_access_token, security_settings, verify_password
from src.models.postgre.repositories.user_repository import UserRepository
from src.views.schemas.user_schema import LoginSchema, UserResponseSchema

if TYPE_CHECKING:
    from src.models.postgre.settings.dependencies import SessionDep


def login_controller(
    login_data: LoginSchema,
    session: SessionDep,
) -> UserResponseSchema:
    """
    Authenticate user and return user data
    """
    repository = UserRepository(session)

    user = repository.find_by_email(login_data.email)
    if not user:
        raise InvalidCredentialsError()

    if not verify_password(login_data.password, user.password):
        raise InvalidCredentialsError()

    return UserResponseSchema.model_validate(user)


def create_access_token_for_user(user_id: UUID) -> str:
    """
    Create access token for user
    """
    access_token_expires = timedelta(minutes=security_settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user_id)}, expires_delta=access_token_expires
    )
    return access_token

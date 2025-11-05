from __future__ import annotations

from http import HTTPStatus
from typing import TYPE_CHECKING
from uuid import UUID

from fastapi import APIRouter, HTTPException

from src.controllers.user.create_user_controller import create_user_controller
from src.controllers.user.get_user_controller import get_user_controller
from src.controllers.user.list_users_controller import list_users_controller
from src.core.dependencies import CurrentUserDep
from src.core.exceptions import UserAlreadyExistsError, UserNotFoundError
from src.views.schemas.user_schema import CreateUserSchema, UserResponseSchema

if TYPE_CHECKING:
    from src.models.postgre.entities.user import User
    from src.models.postgre.settings.dependencies import SessionDep

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserResponseSchema)
def get_current_user_info(
    current_user: User = CurrentUserDep,
) -> UserResponseSchema:
    """
    Get current authenticated user data
    """
    return UserResponseSchema.model_validate(current_user)


@router.get("/", response_model=list[UserResponseSchema])
def list_users(
    session: SessionDep,
) -> list[UserResponseSchema]:
    """
    List all users
    """
    try:
        return list_users_controller(session)
    except Exception as e:
        raise HTTPException(
            status_code=HTTPStatus.INTERNAL_SERVER_ERROR,
            detail=str(e),
        ) from e


@router.get("/{user_id}", response_model=UserResponseSchema)
def get_user(
    user_id: UUID,
    session: SessionDep,
) -> UserResponseSchema:
    """
    Get user by id
    """
    try:
        return get_user_controller(user_id, session)
    except UserNotFoundError as e:
        raise HTTPException(status_code=HTTPStatus.NOT_FOUND, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(
            status_code=HTTPStatus.INTERNAL_SERVER_ERROR,
            detail=str(e),
        ) from e


@router.post("/", status_code=HTTPStatus.CREATED, response_model=UserResponseSchema)
def create_user(
    user_data: CreateUserSchema,
    session: SessionDep,
) -> UserResponseSchema:
    """
    Create a new user
    """
    try:
        return create_user_controller(user_data, session)
    except UserAlreadyExistsError as e:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail=str(e),
        ) from e
    except Exception as e:
        raise HTTPException(
            status_code=HTTPStatus.INTERNAL_SERVER_ERROR,
            detail=str(e),
        ) from e

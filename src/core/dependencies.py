from __future__ import annotations

from http import HTTPStatus
from typing import TYPE_CHECKING

from fastapi import Depends, HTTPException, Request

from src.core.security import get_user_id_from_token, security_settings
from src.models.postgre.repositories.user_repository import UserRepository

if TYPE_CHECKING:
    from src.models.postgre.entities.user import User
    from src.models.postgre.settings.dependencies import SessionDep


def get_current_user(
    request: Request,
    session: SessionDep,
) -> User:
    """
    Get current authenticated user from JWT cookie
    """
    token = request.cookies.get(security_settings.COOKIE_NAME)

    if not token:
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail="Not authenticated",
        )

    user_id = get_user_id_from_token(token)
    if not user_id:
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail="Invalid authentication credentials",
        )

    repository = UserRepository(session)
    user = repository.find_by_id(user_id)

    if not user:
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail="User not found",
        )

    return user


CurrentUserDep = Depends(get_current_user)

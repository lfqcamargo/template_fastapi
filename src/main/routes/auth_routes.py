from __future__ import annotations

from http import HTTPStatus
from typing import TYPE_CHECKING

from fastapi import APIRouter, HTTPException, Response

from src.controllers.auth.login_controller import create_access_token_for_user, login_controller
from src.core.exceptions import InvalidCredentialsError
from src.core.security import security_settings
from src.views.schemas.user_schema import LoginSchema, UserResponseSchema

if TYPE_CHECKING:
    from src.models.postgre.settings.dependencies import SessionDep

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=UserResponseSchema)
def login(
    login_data: LoginSchema,
    response: Response,
    session: SessionDep,
) -> UserResponseSchema:
    """
    Login user and set JWT cookie
    """
    try:
        user = login_controller(login_data, session)
    except InvalidCredentialsError as e:
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail=str(e),
        ) from e
    except Exception as e:
        raise HTTPException(
            status_code=HTTPStatus.INTERNAL_SERVER_ERROR,
            detail=str(e),
        ) from e
    else:
        # Create access token
        access_token = create_access_token_for_user(user.id)

        # Set cookie with JWT token
        response.set_cookie(
            key=security_settings.COOKIE_NAME,
            value=access_token,
            httponly=True,
            secure=False,  # Set to True in production with HTTPS
            samesite="lax",
            max_age=security_settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

        return user


@router.post("/logout")
def logout(response: Response) -> dict[str, str]:
    """
    Logout user by clearing cookie
    """
    response.delete_cookie(key=security_settings.COOKIE_NAME)
    return {"message": "Logged out successfully"}

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import model_validator
from pydantic_settings import BaseSettings

from src.core.exceptions import SecretKeyNotSetError

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class SecuritySettings(BaseSettings):
    """
    Security settings
    All values can be overridden via .env file
    SECRET_KEY is required and must be set in .env
    """

    SECRET_KEY: str = ""
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    COOKIE_NAME: str = "access_token"

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": False,
        "extra": "ignore",
    }

    @model_validator(mode="after")
    def validate_secret_key(self) -> SecuritySettings:
        """
        Validate that SECRET_KEY is set
        """
        if not self.SECRET_KEY:
            raise SecretKeyNotSetError()
        return self


security_settings = SecuritySettings()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against a hash
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Hash a password
    """
    return pwd_context.hash(password)


def create_access_token(data: dict[str, Any], expires_delta: timedelta | None = None) -> str:
    """
    Create a JWT access token
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(
            minutes=security_settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, security_settings.SECRET_KEY, algorithm=security_settings.ALGORITHM
    )
    return encoded_jwt


def decode_access_token(token: str) -> dict[str, Any] | None:
    """
    Decode a JWT access token
    """
    try:
        payload = jwt.decode(
            token, security_settings.SECRET_KEY, algorithms=[security_settings.ALGORITHM]
        )
        if payload:
            return payload
        else:
            return None
    except JWTError:
        return None


def get_user_id_from_token(token: str) -> UUID | None:
    """
    Extract user ID from token
    """
    payload = decode_access_token(token)
    if payload:
        return UUID(payload.get("sub"))
    else:
        return None

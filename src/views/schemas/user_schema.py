from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr


class CreateUserSchema(BaseModel):
    """
    Schema for creating a user
    """

    name: str
    email: EmailStr
    password: str


class LoginSchema(BaseModel):
    """
    Schema for login
    """

    email: EmailStr
    password: str


class UserResponseSchema(BaseModel):
    """
    Schema for user response
    """

    id: UUID
    name: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True

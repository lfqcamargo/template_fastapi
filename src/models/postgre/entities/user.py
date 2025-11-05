from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy.orm import Mapped, mapped_column

from src.models.postgre.settings.registry import TABLES_REGISTRY


@TABLES_REGISTRY.mapped_as_dataclass
class User:
    """
    User entity
    """

    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(init=False, primary_key=True, default_factory=uuid4)
    name: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True, nullable=False, index=True)
    password: Mapped[str] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        init=False, default_factory=lambda: datetime.now(UTC), nullable=False
    )

from __future__ import annotations

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session, sessionmaker

from src.models.postgre.settings.connection import db_connection_handler


def get_db_session() -> Generator[Session]:
    """
    Dependency function to get database session
    """
    db_connection_handler.connect_to_db()
    engine = db_connection_handler.get_engine()

    SessionLocal = sessionmaker[Session](bind=engine)
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


# Type alias for dependency injection
SessionDep = Annotated[Session, Depends(get_db_session)]

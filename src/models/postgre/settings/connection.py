from pydantic_settings import BaseSettings
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from src.core.exceptions import (
    DatabaseEngineNotInitializedError,
    DatabaseSessionMakerNotInitializedError,
)


class DBConnectionHanlder(BaseSettings):
    """
    Connect DB
    """

    DB_USER: str
    DB_PASSWORD: str
    DB_HOST: str
    DB_PORT: int
    DB_NAME: str

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": False,
        "extra": "ignore",
    }

    def __init__(self) -> None:
        super().__init__()
        self.__connection_string = f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        self.__engine = None
        self.__sessionmaker = None

    def connect_to_db(self):
        """
        Connect DB
        """
        if self.__engine is None:
            self.__engine = create_engine(self.__connection_string)
            self.__sessionmaker = sessionmaker[Session](bind=self.__engine)
            print("Engine criado:", self.__engine)

    def get_engine(self):
        """
        Get Engine
        """
        self.connect_to_db()
        if self.__engine is None:
            raise DatabaseEngineNotInitializedError()
        return self.__engine

    def __enter__(self):
        """
        Enter
        """
        self.connect_to_db()
        if self.__sessionmaker is None:
            raise DatabaseSessionMakerNotInitializedError()
        session = self.__sessionmaker()
        return type("DBContext", (), {"session": session})()

    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Exit
        """
        pass


db_connection_handler = DBConnectionHanlder()

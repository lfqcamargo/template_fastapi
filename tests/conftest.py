from __future__ import annotations

import os
from collections.abc import Generator

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from src.main.server.app import create_server


@pytest.fixture(scope="session")
def test_db_name() -> str:
    """
    Nome do banco de dados de teste
    """
    return "test_template"


@pytest.fixture(scope="session")
def test_db_url(test_db_name: str) -> str:
    """
    URL do banco de dados de teste
    Baseado nas variáveis de ambiente, mas com nome de banco diferente
    """
    db_user = os.getenv("DB_USER", "admin")
    db_password = os.getenv("DB_PASSWORD", "admin")
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "5432")

    return f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{test_db_name}"


@pytest.fixture(scope="session")
def admin_db_url() -> str:
    """
    URL para conectar ao banco postgres (admin) para criar/deletar banco de teste
    """
    db_user = os.getenv("DB_USER", "admin")
    db_password = os.getenv("DB_PASSWORD", "admin")
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "5432")

    return f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/postgres"


@pytest.fixture(scope="session")
def setup_test_db(admin_db_url: str, test_db_name: str) -> Generator[None]:
    """
    Cria o banco de dados de teste antes de todos os testes
    e o remove depois
    """
    admin_engine = create_engine(admin_db_url, isolation_level="AUTOCOMMIT")

    # Remove banco se já existir (limpeza)
    with admin_engine.connect() as conn:
        conn.execute(
            text(
                f"SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = '{test_db_name}' AND pid <> pg_backend_pid()"
            )
        )
        conn.execute(text(f"DROP DATABASE IF EXISTS {test_db_name}"))

    # Cria o banco de teste
    with admin_engine.connect() as conn:
        conn.execute(text(f"CREATE DATABASE {test_db_name}"))

    admin_engine.dispose()

    yield

    # Limpa o banco após todos os testes
    admin_engine = create_engine(admin_db_url, isolation_level="AUTOCOMMIT")
    with admin_engine.connect() as conn:
        conn.execute(
            text(
                f"SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = '{test_db_name}' AND pid <> pg_backend_pid()"
            )
        )
        conn.execute(text(f"DROP DATABASE IF EXISTS {test_db_name}"))
    admin_engine.dispose()


@pytest.fixture(scope="session")
def run_migrations(test_db_url: str, setup_test_db) -> None:
    """
    Roda as migrações do Alembic no banco de teste
    """
    alembic_cfg = Config("alembic.ini")
    alembic_cfg.set_main_option("sqlalchemy.url", test_db_url)

    # Roda as migrações
    try:
        command.upgrade(alembic_cfg, "head")
    except Exception as e:
        print(f"Erro ao rodar migrações: {e}")
        raise


@pytest.fixture(scope="function")
def test_engine(test_db_url: str, run_migrations) -> Generator:
    """
    Cria engine de conexão com o banco de teste
    """

    engine = create_engine(test_db_url, echo=False)

    yield engine

    # Limpa as tabelas após cada teste (se existirem)
    with engine.connect() as conn:
        trans = conn.begin()
        try:
            # Verifica quais tabelas existem antes de tentar truncar
            existing_tables = conn.execute(
                text(
                    "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' AND table_type = 'BASE TABLE'"
                )
            ).fetchall()

            if existing_tables:
                # Desabilita foreign key checks temporariamente
                conn.execute(text("SET session_replication_role = 'replica'"))
                # Deleta dados de todas as tabelas existentes
                for table_tuple in existing_tables:
                    table_name = table_tuple[0]
                    conn.execute(text(f'TRUNCATE TABLE "{table_name}" RESTART IDENTITY CASCADE'))
                conn.execute(text("SET session_replication_role = 'origin'"))
            trans.commit()
        except Exception:
            trans.rollback()
            # Não relança o erro para não mascarar erros do teste
        finally:
            engine.dispose()


@pytest.fixture(scope="function")
def db_session(test_engine) -> Generator[Session]:
    """
    Cria uma sessão do banco de dados para cada teste
    """
    SessionLocal = sessionmaker(bind=test_engine)
    session = SessionLocal()

    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@pytest.fixture(scope="function")
def client(test_engine, db_session: Session) -> Generator[TestClient]:
    """
    Cria um cliente de teste FastAPI com banco de teste
    """
    from src.models.postgre.settings.dependencies import get_db_session

    # Override da dependência get_db_session para usar o banco de teste
    def override_get_db_session() -> Generator[Session]:
        try:
            yield db_session
        finally:
            pass

    app = create_server()
    app.dependency_overrides[get_db_session] = override_get_db_session

    yield TestClient(app)

    # Limpa os overrides
    app.dependency_overrides.clear()

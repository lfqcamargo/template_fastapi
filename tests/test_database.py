from __future__ import annotations

from sqlalchemy import text


def test_database_connection(test_engine, db_session):
    """
    Testa se a conexão com o banco de dados está funcionando
    """
    # Testa se consegue executar uma query simples
    result = db_session.execute(text("SELECT 1")).scalar()
    assert result == 1


def test_database_tables_exist(test_engine, db_session):
    """
    Testa se as tabelas foram criadas pelas migrações
    """
    # Verifica se a tabela users existe
    result = db_session.execute(
        text("SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'users')")
    ).scalar()
    assert result is True

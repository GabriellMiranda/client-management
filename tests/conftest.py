import os
import sqlite3
import pytest
from pathlib import Path
from contextlib import contextmanager
from unittest.mock import Mock, patch


# Caminho para as migrations
MIGRATIONS_DIR = Path(__file__).parent.parent / "db" / "migrations"


# Mock do psycopg para evitar erro de import
import sys
from unittest.mock import MagicMock
sys.modules['psycopg'] = MagicMock()
sys.modules['psycopg.Connection'] = MagicMock()


# Patch do PipefyClient antes de qualquer import
sys.path.insert(0, str(Path(__file__).parent.parent / "layer" / "python"))
import common.pipefy
_mock_pipefy_client = Mock()
common.pipefy.PipefyClient = lambda: _mock_pipefy_client


# Variável global para a conexão de teste
_test_connection = None


class SQLiteConnectionWrapper:
    """Wrapper para compatibilidade entre SQLite e psycopg."""
    
    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn
    
    def cursor(self):
        return SQLiteCursorWrapper(self._conn.cursor())
    
    def commit(self):
        self._conn.commit()
    
    def rollback(self):
        self._conn.rollback()
    
    def close(self):
        self._conn.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self.rollback()
        else:
            self.commit()
        # Não fechar a conexão, deixar o fixture gerenciar
    
    @contextmanager
    def transaction(self):
        """Simula o contexto de transação do psycopg."""
        yield
        self.commit()


class SQLiteCursorWrapper:
    """Wrapper para cursor SQLite suportar context manager e %s."""
    
    def __init__(self, cursor: sqlite3.Cursor):
        self._cursor = cursor
    
    def execute(self, sql, params=None):
        # Converter %s para ? (SQLite style)
        if params:
            sql = sql.replace("%s", "?")
            return self._cursor.execute(sql, params)
        return self._cursor.execute(sql)
    
    def fetchone(self):
        return self._cursor.fetchone()
    
    def fetchall(self):
        return self._cursor.fetchall()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        pass  # Não fechar o cursor, deixar a conexão gerenciar


def get_test_connection():
    """Retorna a conexão de teste atual."""
    if _test_connection is None:
        return None
    return SQLiteConnectionWrapper(_test_connection)


# Patch do módulo common.db.connection antes de qualquer import
sys.path.insert(0, str(Path(__file__).parent.parent / "layer" / "python"))
import common.db.connection as original_connection
original_get_connection = original_connection.get_connection


def patched_get_connection():
    """Versão patchada que retorna a conexão SQLite de teste."""
    return get_test_connection()


# Aplicar o patch no módulo
original_connection.get_connection = patched_get_connection

# Também patchar no __init__ de common.db
import common.db
common.db.get_connection = patched_get_connection


@pytest.fixture(scope="function")
def db_connection():
    """Cria uma conexão SQLite em memória para testes."""
    global _test_connection
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row

    # Executar migrations
    _run_migrations(conn)

    # Definir como conexão de teste
    _test_connection = conn

    yield conn

    _test_connection = None
    conn.close()


@pytest.fixture(scope="function")
def mock_pipefy_client():
    """Retorna o mock do PipefyClient para configuração nos testes."""
    return _mock_pipefy_client


def _run_migrations(conn: sqlite3.Connection):
    """Executa todas as migrations na ordem correta."""
    migration_files = sorted(MIGRATIONS_DIR.glob("*.sql"))
    
    for migration_file in migration_files:
        with open(migration_file, "r") as f:
            sql = f.read()
        
        # Adaptar SQL de PostgreSQL para SQLite quando necessário
        sql = _adapt_postgres_to_sqlite(sql)
        
        # Executar cada statement separadamente
        statements = [s.strip() for s in sql.split(";") if s.strip()]
        for statement in statements:
            try:
                conn.execute(statement)
            except Exception as e:
                print(f"Erro ao executar statement: {statement}")
                print(f"Erro: {e}")
                raise
    
    conn.commit()


def _adapt_postgres_to_sqlite(sql: str) -> str:
    """Adapta SQL PostgreSQL para SQLite."""
    # Remover serial4 (auto-increment do PostgreSQL)
    sql = sql.replace("serial4", "INTEGER")
    sql = sql.replace("serial", "INTEGER")
    
    # Remover timestamp(6) (precision do PostgreSQL)
    sql = sql.replace("timestamp(6)", "TIMESTAMP")
    
    # Adaptar CURRENT_TIMESTAMP para funcionar no SQLite
    sql = sql.replace("DEFAULT CURRENT_TIMESTAMP", "DEFAULT CURRENT_TIMESTAMP")
    
    # Remover índices que usam USING (PostgreSQL específico)
    sql = sql.replace("USING btree", "")
    
    # Adaptar RETURNS para funções (se houver)
    sql = sql.replace("RETURNS", "")
    
    return sql


@pytest.fixture(scope="function")
def mock_env_vars(monkeypatch):
    """Configura variáveis de ambiente para testes."""
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("PIPEFY_PIPE_ID", "123")
    monkeypatch.setenv("PIPEFY_FIELD_CLIENTE_NOME", "cliente_nome")
    monkeypatch.setenv("PIPEFY_FIELD_CLIENTE_EMAIL", "cliente_email")
    monkeypatch.setenv("PIPEFY_FIELD_VALOR_PATRIMONIO", "valor_patrimonio")
    monkeypatch.setenv("PIPEFY_FIELD_STATUS", "status")
    monkeypatch.setenv("PIPEFY_FIELD_PRIORITY", "priority")
    monkeypatch.setenv("PIPEFY_API_URL", "https://api.pipefy.com/graphql")

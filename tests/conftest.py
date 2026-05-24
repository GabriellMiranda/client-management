import os
import sys
import sqlite3
import pytest
from pathlib import Path
from contextlib import contextmanager
from unittest.mock import Mock, MagicMock

# ---------------------------------------------------------------------------
# Paths do projeto
# ---------------------------------------------------------------------------
ROOT_DIR = Path(__file__).parent.parent
LAYER_DIR = ROOT_DIR / "layer" / "python"
MIGRATIONS_DIR = ROOT_DIR / "db" / "migrations"

sys.path.insert(0, str(ROOT_DIR))
sys.path.insert(0, str(LAYER_DIR))

# ---------------------------------------------------------------------------
# Mocks globais (antes dos imports do projeto)
# ---------------------------------------------------------------------------
sys.modules["psycopg"] = MagicMock()

# ---------------------------------------------------------------------------
# Import resolver to avoid ambiguous top-level imports like `from models import ...`
# Maps top-level names `models` and `repository` to the correct package
# (`lambdas.client.src` or `lambdas.webhooks.pipefy_card.src`) depending on
# which file is importing them (inspects the importer's filename).
# ---------------------------------------------------------------------------
import importlib.util
import importlib.abc
import inspect


class TopLevelAliasFinder(importlib.abc.MetaPathFinder):
    ALIASES = {"models": "models", "repository": "repository"}

    def find_spec(self, fullname, path, target=None):
        if fullname not in self.ALIASES:
            return None

        # Inspect stack to find who is importing
        for frame_info in inspect.stack():
            # Prefer module name if available (more reliable than filename)
            modname = frame_info.frame.f_globals.get("__name__")
            fname = frame_info.frame.f_globals.get("__file__") or frame_info.filename

            if modname and modname.startswith("lambdas.webhooks.pipefy_card"):
                mapped = f"lambdas.webhooks.pipefy_card.src.{fullname}"
                return importlib.util.find_spec(mapped)
            if modname and modname.startswith("lambdas.client.src"):
                mapped = f"lambdas.client.src.{fullname}"
                return importlib.util.find_spec(mapped)

            # Fallback to filename-based detection
            if isinstance(fname, str):
                if "lambdas/webhooks/pipefy_card/src" in fname:
                    mapped = f"lambdas.webhooks.pipefy_card.src.{fullname}"
                    return importlib.util.find_spec(mapped)
                if "lambdas/client/src" in fname:
                    mapped = f"lambdas.client.src.{fullname}"
                    return importlib.util.find_spec(mapped)

        return None


# Insert our finder early so it resolves ambiguous top-level imports during tests
sys.meta_path.insert(0, TopLevelAliasFinder())

# ---------------------------------------------------------------------------
# Proxy modules for `models` and `repository` to handle `from models import X`
# even when `sys.modules['models']` would otherwise be occupied by another
# package. The proxy inspects the importer frame and delegates attribute access
# to the appropriate lambda subpackage (client or webhooks).
# ---------------------------------------------------------------------------
import types


class ProxyModule(types.ModuleType):
    def __init__(self, name: str):
        super().__init__(name)

    def _resolve_target_module(self):
        # Walk back frames using frame.f_back (avoids expensive inspect.stack())
        frame = inspect.currentframe()
        try:
            f = frame.f_back
            while f is not None:
                modname = f.f_globals.get("__name__")
                fname = f.f_globals.get("__file__")
                if modname and modname.startswith("lambdas.webhooks.pipefy_card"):
                    return f"lambdas.webhooks.pipefy_card.src.{self.__name__}"
                if modname and modname.startswith("lambdas.client.src"):
                    return f"lambdas.client.src.{self.__name__}"
                if isinstance(fname, str):
                    if "lambdas/webhooks/pipefy_card/src" in fname:
                        return f"lambdas.webhooks.pipefy_card.src.{self.__name__}"
                    if "lambdas/client/src" in fname:
                        return f"lambdas.client.src.{self.__name__}"
                f = f.f_back
        finally:
            # break reference cycle
            del frame

        # Default to client models if nothing matched
        return f"lambdas.client.src.{self.__name__}"

    def __getattr__(self, item: str):
        target_mod = self._resolve_target_module()
        mod = importlib.util.find_spec(target_mod)
        if mod is None:
            raise AttributeError(f"module {self.__name__} has no attribute {item}")
        target = importlib.import_module(target_mod)
        try:
            return getattr(target, item)
        except AttributeError as e:
            raise AttributeError(f"module {target_mod} has no attribute {item}") from e


# Register proxies for top-level `models` and `repository`
sys.modules.setdefault("models", ProxyModule("models"))
sys.modules.setdefault("repository", ProxyModule("repository"))

# ---------------------------------------------------------------------------
# Mock Pipefy
# ---------------------------------------------------------------------------
import common.pipefy

_mock_pipefy_client = Mock()
common.pipefy.PipefyClient = lambda: _mock_pipefy_client

# ---------------------------------------------------------------------------
# DB test connection (sem global mutável exposto)
# ---------------------------------------------------------------------------
_test_connection = None


def get_test_connection():
    if _test_connection is None:
        return None
    return SQLiteConnectionWrapper(_test_connection)


# ---------------------------------------------------------------------------
# Patch DB connection (aplicado no import do módulo)
# ---------------------------------------------------------------------------
import common.db.connection as conn_module

def patched_get_connection():
    return get_test_connection()

conn_module.get_connection = patched_get_connection
common.db.get_connection = patched_get_connection


# ---------------------------------------------------------------------------
# Wrappers SQLite -> psycopg compatibility
# ---------------------------------------------------------------------------
class SQLiteConnectionWrapper:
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

    @contextmanager
    def transaction(self):
        yield
        self.commit()


class SQLiteCursorWrapper:
    def __init__(self, cursor: sqlite3.Cursor):
        self._cursor = cursor

    def execute(self, sql, params=None):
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
        pass


# ---------------------------------------------------------------------------
# Migrations
# ---------------------------------------------------------------------------
def _adapt_postgres_to_sqlite(sql: str) -> str:
    sql = sql.replace("serial4", "INTEGER")
    sql = sql.replace("serial", "INTEGER")
    sql = sql.replace("timestamp(6)", "TIMESTAMP")
    sql = sql.replace("USING btree", "")
    sql = sql.replace("RETURNS", "")
    return sql


def _run_migrations(conn: sqlite3.Connection):
    migration_files = sorted(MIGRATIONS_DIR.glob("*.sql"))

    for file in migration_files:
        sql = file.read_text()
        sql = _adapt_postgres_to_sqlite(sql)

        statements = [s.strip() for s in sql.split(";") if s.strip()]
        for stmt in statements:
            normalized = stmt.strip().upper()
            # Skip PostgreSQL-specific ALTER TABLE ... ADD CONSTRAINT statements
            # and any standalone CONSTRAINT statements which SQLite cannot parse
            if normalized.startswith("ALTER TABLE") and "ADD CONSTRAINT" in normalized:
                continue
            if normalized.startswith("CONSTRAINT"):
                continue
            conn.execute(stmt)

    conn.commit()


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------
@pytest.fixture
def db_connection():
    global _test_connection

    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row

    _run_migrations(conn)

    _test_connection = conn

    yield conn

    _test_connection = None
    conn.close()


@pytest.fixture
def mock_pipefy_client():
    return _mock_pipefy_client


@pytest.fixture
def mock_env_vars(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("PIPEFY_PIPE_ID", "123")
    monkeypatch.setenv("PIPEFY_FIELD_CLIENTE_NOME", "cliente_nome")
    monkeypatch.setenv("PIPEFY_FIELD_CLIENTE_EMAIL", "cliente_email")
    monkeypatch.setenv("PIPEFY_FIELD_VALOR_PATRIMONIO", "valor_patrimonio")
    monkeypatch.setenv("PIPEFY_FIELD_STATUS", "status")
    monkeypatch.setenv("PIPEFY_FIELD_PRIORITY", "priority")
    monkeypatch.setenv("PIPEFY_API_URL", "https://api.pipefy.com/graphql")
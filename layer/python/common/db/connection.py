import os

import psycopg


def get_connection() -> psycopg.Connection:
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise ValueError("DATABASE_URL não configurada")
    return psycopg.connect(database_url)

import os

import psycopg
from psycopg import Connection
from psycopg.rows import dict_row


def get_database_url() -> str:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        msg = "DATABASE_URL is not set"
        raise RuntimeError(msg)
    return database_url


def get_db_connection() -> Connection:
    return psycopg.connect(get_database_url(), row_factory=dict_row)

import psycopg2
import psycopg2.pool
import logging
from contextlib import contextmanager

logger = logging.getLogger("triev_rsa.db")

# -----------------------------------------------
# Connection pool — reuse connections, don't
# open a new one per request
# -----------------------------------------------
_pool = None


def init_pool():
    global _pool
    _pool = psycopg2.pool.ThreadedConnectionPool(
        minconn=2,
        maxconn=20,
        host="localhost",
        database="triev_rsa",
        user="triev_user",
        password="TriEV@2026!",
        connect_timeout=5
    )
    logger.info("Database connection pool initialised")


def get_connection():
    """
    Returns a raw psycopg2 connection from the pool.
    Caller is responsible for closing (returns it to pool).
    Prefer get_db() context manager instead.
    """
    global _pool
    if _pool is None:
        init_pool()
    return _pool.getconn()


def release_connection(conn):
    global _pool
    if _pool and conn:
        _pool.putconn(conn)


@contextmanager
def get_db():
    """
    Usage:
        with get_db() as (conn, cursor):
            cursor.execute(...)
            conn.commit()

    Automatically commits on success, rolls back on error,
    and always returns the connection to the pool.
    """
    global _pool
    if _pool is None:
        init_pool()

    conn = _pool.getconn()
    cursor = conn.cursor()
    try:
        yield conn, cursor
        conn.commit()
    except Exception as e:
        conn.rollback()
        logger.error(f"DB error, rolled back: {e}")
        raise
    finally:
        cursor.close()
        _pool.putconn(conn)


# -----------------------------------------------
# Initialise pool at import time
# -----------------------------------------------
try:
    init_pool()
except Exception as e:
    logger.warning(f"Could not initialise pool at startup: {e}")
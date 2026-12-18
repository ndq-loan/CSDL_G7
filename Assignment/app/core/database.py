import logging
import time
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app import config

log = logging.getLogger("database")
_pool: ConnectionPool | None = None


def init_pool(retries: int = 30, delay: float = 2.0) -> None:
    """Chờ PostgreSQL , container DB có thể khởi động chậm hơn app """
    global _pool
    for attempt in range(1, retries + 1):
        try:
            with psycopg.connect(config.DB_DSN, connect_timeout=5):
                break
        except psycopg.OperationalError as exc:
            if attempt == retries:
                raise
            log.warning("Cannot connect (lần %s/%s): %s", attempt, retries, str(exc).strip())
            time.sleep(delay)
    _pool = ConnectionPool(
        conninfo=config.DB_DSN,
        min_size=1,
        max_size=10,
        kwargs={"row_factory": dict_row},  # mỗi dòng kết quả là dict {cột: giá trị}
        open=True,
    )
    log.info("PostgreSQL connected at :  %s:%s/%s", config.DB_HOST, config.DB_PORT, config.DB_NAME)


def close_pool() -> None:
    if _pool:
        _pool.close()


def fetch_all(sql: str, params=None) -> list[dict]:
    with _pool.connection() as conn:
        return conn.execute(sql, params).fetchall()


def fetch_one(sql: str, params=None) -> dict | None:
    with _pool.connection() as conn:
        return conn.execute(sql, params).fetchone()


def execute(sql: str, params=None) -> int:
    """Chạy INSERT/UPDATE/DELETE, trả về số dòng bị ảnh hưởng."""
    with _pool.connection() as conn:
        return conn.execute(sql, params).rowcount


@contextmanager
def transaction():
    """Gom nhiều câu SQL vào một transaction

        with database.transaction() as conn:
            conn.execute("INSERT ...")
            conn.execute("UPDATE ...")
    """
    with _pool.connection() as conn:
        yield conn


# --- Migration & seed -------------------------------------------------------
def migrate() -> None:
    """Chạy các file db/migrations/*.sql theo thứ tự tên, mỗi file đúng 1 lần.

    - Tên file đã chạy được lưu trong bảng schema_migrations.
    - Muốn đổi cấu trúc bảng sau này: thêm file mới (002_xxx.sql...), KHÔNG sửa file đã chạy.
    """
    with _pool.connection() as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS schema_migrations ("
            "filename TEXT PRIMARY KEY, applied_at TIMESTAMP NOT NULL DEFAULT now())"
        )
        conn.execute("SELECT pg_advisory_xact_lock(727274)")  # tránh 2 tiến trình migrate cùng lúc
        applied = {row["filename"] for row in conn.execute("SELECT filename FROM schema_migrations")}
        for path in sorted(config.MIGRATIONS_DIR.glob("*.sql")):
            if path.name in applied:
                continue
            log.info("Run migration %s", path.name)
            conn.execute(path.read_text(encoding="utf-8"))
            conn.execute("INSERT INTO schema_migrations (filename) VALUES (%s)", (path.name,))


def seed_if_empty() -> None:
    """Nạp db/seed.sql nếu chưa có data"""
    counts = fetch_one(
        "SELECT (SELECT count(*) FROM restaurants) AS restaurants, "
        "(SELECT count(*) FROM customers) AS customers"
    )
    if counts["restaurants"] or counts["customers"]:
        return
    log.info("import data from %s", config.SEED_FILE.name)
    with _pool.connection() as conn:
        conn.execute(config.SEED_FILE.read_text(encoding="utf-8"))

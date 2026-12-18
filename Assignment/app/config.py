"""Cấu hình toàn bộ ứng dụng, đọc từ biến môi trường.

Note:
    - Trong Docker: biến môi trường do docker-compose.yml truyền vào.
    - Chạy trực tiếp trên máy: file .env ở thư mục gốc dự án được nạp tự động (không ghi đè biến đã có sẵn trong môi trường).
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Đọc thông tin từ file .env
def _load_dotenv(path: Path) -> None:
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("'\""))


_load_dotenv(BASE_DIR / ".env")


def _bool(name: str, default: bool) -> bool:
    return os.environ.get(name, str(default)).strip().lower() in ("1", "true", "yes", "on")


def _path(name: str, default: str) -> Path:
    """Đọc đường dẫn từ biến môi trường; đường dẫn tương đối tính từ thư mục gốc dự án."""
    p = Path(os.environ.get(name) or default)
    return p if p.is_absolute() else (BASE_DIR / p).resolve()


# --- Web server -------------------------------------------------------------
HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "3000"))
DEBUG = _bool("DEBUG", False)

# --- Thư mục ----------------------------------------------------------------
FRONTEND_DIR = _path("FRONTEND_DIR", "frontend")
MIGRATIONS_DIR = _path("MIGRATIONS_DIR", "db/migrations")
SEED_FILE = _path("SEED_FILE", "db/seed.sql")

# --- PostgreSQL -------------------------------------------------------------
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = os.environ.get("DB_PORT", 5432)
# docker-compose truyền DB_*; .env khi chạy trực tiếp dùng POSTGRES_* -> đọc cả hai
DB_NAME = os.environ.get("DB_NAME") or os.environ.get("POSTGRES_DB", "my_database")
DB_USER = os.environ.get("DB_USER") or os.environ.get("POSTGRES_USER", "postgres")
DB_PASSWORD = os.environ.get("DB_PASSWORD") or os.environ.get("POSTGRES_PASSWORD", "mysecretpassword")
DB_DSN = os.environ.get("DATABASE_URL") or (
    f"host={DB_HOST} port={DB_PORT} dbname={DB_NAME} user={DB_USER} password={DB_PASSWORD}"
)

# Tự nạp dữ liệu mẫu (db/seed.sql) khi các bảng còn trống
SEED_DATA = _bool("SEED_DATA", True)

# --- service ngoài ----------------------------------------------------------
OSRM_URL = os.environ.get("OSRM_URL", "https://router.project-osrm.org")

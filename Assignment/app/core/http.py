"""Các lớp HTTP tối giản: Request, Response, HttpError và hàm json_response."""
import json
from datetime import date, datetime
from decimal import Decimal
from urllib.parse import parse_qs, urlsplit


class HttpError(Exception):
    """JSON {"error": message}."""

    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message


class Response:
    def __init__(self, body: bytes = b"", status: int = 200,
                 content_type: str = "application/json; charset=utf-8",
                 headers: dict | None = None):
        self.body = body
        self.status = status
        self.content_type = content_type
        self.headers = headers or {}


def _json_default(value):
    # DECIMAL của PostgreSQL -> số;
    # TIMESTAMP -> chuỗi ISO 8601
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    raise TypeError(f"Cannot convert {type(value).__name__} to JSON")


def json_response(data, status: int = 200) -> Response:
    body = json.dumps(data, default=_json_default, ensure_ascii=False).encode("utf-8")
    return Response(body, status)


class Request:
    def __init__(self, method: str, target: str, headers, body: bytes):
        parts = urlsplit(target)
        self.method = method.upper()
        self.path = parts.path.rstrip("/") or "/"
        self.query = {k: v[0] for k, v in parse_qs(parts.query).items()}
        self.headers = headers
        self.body = body
        self.params: dict[str, str] = {}  # tham số trên URL, vd /api/orders/{id}

    def json(self) -> dict:
        if not self.body:
            return {}
        try:
            data = json.loads(self.body.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            raise HttpError(400, "Invalid Body JSON")
        if not isinstance(data, dict):
            raise HttpError(400, "Body JSON must be an object")
        return data

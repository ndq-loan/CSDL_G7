"""Support static file frontend (HTML/CSS/JS) from /frontend."""
import mimetypes
from urllib.parse import unquote

from app import config
from app.core.http import HttpError, Response

_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
}


def serve_static(url_path: str) -> Response:
    relative = unquote(url_path).lstrip("/") or "index.html"
    root = config.FRONTEND_DIR.resolve()
    target = (root / relative).resolve()
    # Chặn path traversal kiểu /../../.env
    if not target.is_relative_to(root):
        raise HttpError(403, "Không được truy cập")
    if target.is_dir():
        target = target / "index.html"
    if not target.is_file():
        raise HttpError(404, "Không tìm thấy file")
    content_type = _TYPES.get(target.suffix.lower()) or mimetypes.guess_type(target.name)[0] \
        or "application/octet-stream"
    return Response(target.read_bytes(), 200, content_type, {"Cache-Control": "no-cache"})

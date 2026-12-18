import logging
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import psycopg

from app import config
from app.core.http import HttpError, Request, Response, json_response
from app.core.router import Router
from app.core.static import serve_static

log = logging.getLogger("server")
MAX_BODY_BYTES = 1_000_000


def create_server(router: Router) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        server_version = "AssignmentServer/1.0"

        # ---- điều phối ----------------------------------------------------
        def _handle(self):
            try:
                response = self._route()
            except HttpError as exc:
                response = json_response({"error": exc.message}, exc.status)
            except psycopg.errors.UniqueViolation:
                response = json_response({"error": "Duplicate data"}, 409)
            except (psycopg.errors.ForeignKeyViolation, psycopg.errors.CheckViolation,
                    psycopg.errors.NotNullViolation):
                response = json_response({"error": "database constraint error"}, 400)
            except Exception:  # lỗi không lường trước -> log đầy đủ, trả 500 gọn cho client
                log.exception("error : %s %s", self.command, self.path)
                response = json_response({"error": "server error"}, 500)
            self._send(response)

        def _route(self) -> Response:
            length = int(self.headers.get("Content-Length") or 0)
            if length > MAX_BODY_BYTES:
                raise HttpError(413, "Body too large payload")
            body = self.rfile.read(length) if length else b""
            request = Request(self.command, self.path, self.headers, body)

            if request.path == "/api" or request.path.startswith("/api/"):
                handler, params = router.resolve(request.method, request.path)
                request.params = params
                result = handler(request)
                return result if isinstance(result, Response) else json_response(result)

            if request.method in ("GET", "HEAD"):
                return serve_static(request.path)
            raise HttpError(405, "Method not supported")

        def _send(self, response: Response):
            self.send_response(response.status)
            self.send_header("Content-Type", response.content_type)
            self.send_header("Content-Length", str(len(response.body)))
            if self.path.startswith("/api"):
                self.send_header("Cache-Control", "no-store")
            for name, value in response.headers.items():
                self.send_header(name, value)
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(response.body)

        do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = do_HEAD = _handle

        def log_message(self, fmt, *args):
            log.info("%s - %s", self.address_string(), fmt % args)

    return ThreadingHTTPServer((config.HOST, config.PORT), Handler)

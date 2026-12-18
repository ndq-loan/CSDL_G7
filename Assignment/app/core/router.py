import re

from app.core.http import HttpError


class Router:
    def __init__(self):
        self._routes: list[tuple[str, re.Pattern, callable]] = []

    def add(self, method: str, pattern: str, handler) -> None:
        regex = re.sub(r"\{(\w+)\}", r"(?P<\1>[^/]+)", pattern)
        self._routes.append((method.upper(), re.compile(f"^{regex}$"), handler))

    def get(self, pattern, handler):
        self.add("GET", pattern, handler)

    def post(self, pattern, handler):
        self.add("POST", pattern, handler)

    def put(self, pattern, handler):
        self.add("PUT", pattern, handler)

    def patch(self, pattern, handler):
        self.add("PATCH", pattern, handler)

    def delete(self, pattern, handler):
        self.add("DELETE", pattern, handler)

    def resolve(self, method: str, path: str):
        path_exists = False
        for route_method, regex, handler in self._routes:
            match = regex.match(path)
            if not match:
                continue
            if route_method == method:
                return handler, match.groupdict()
            path_exists = True
        if path_exists:
            raise HttpError(405, "Method not support")
        raise HttpError(404, "Cannot not find page")

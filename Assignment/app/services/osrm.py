"""Service gọi OSRM (tính đường đi). Đây là phần logic thay cho routeController.js """
import json
import urllib.error
import urllib.request

from app import config
from app.core.http import HttpError


def get_route(start_lon: float, start_lat: float, end_lon: float, end_lat: float) -> dict:
    url = (f"{config.OSRM_URL}/route/v1/driving/{start_lon},{start_lat};{end_lon},{end_lat}"
           "?overview=full&geometries=geojson")
    request = urllib.request.Request(url, headers={"User-Agent": "assignment-app"})
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return json.load(response)
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        raise HttpError(502, f"Không gọi được dịch vụ OSRM: {exc}")

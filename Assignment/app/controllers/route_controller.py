"""Controller: tính đường đi giữa 2 điểm (proxy tới OSRM)."""
from app.core import validation as v
from app.services import osrm


def show(request):
    q = request.query
    return osrm.get_route(
        v.number(q, "startLon", required=True),
        v.number(q, "startLat", required=True),
        v.number(q, "endLon", required=True),
        v.number(q, "endLat", required=True),
    )

"""Controller: shipper."""
from app.models import shippers


def index(request):
    return shippers.list_all(status=request.query.get("status"))

"""Controller: nhà hàng và thực đơn."""
from app.core import validation as v
from app.core.http import HttpError
from app.models import restaurants


def index(request):
    return restaurants.list_all()


def show(request):
    restaurant = restaurants.get(v.path_int(request, "id"))
    if not restaurant:
        raise HttpError(404, "Không tìm thấy nhà hàng")
    return restaurant

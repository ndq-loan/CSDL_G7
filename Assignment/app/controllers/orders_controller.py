"""Controller: đơn hàng."""
from app.core import validation as v
from app.core.http import HttpError, json_response
from app.models import orders


def index(request):
    return orders.list_all(customer_id=v.query_int(request, "customer_id"))


def show(request):
    order = orders.get(v.path_int(request, "id"))
    if not order:
        raise HttpError(404, "Không tìm thấy đơn hàng")
    return order


def create(request):
    data = request.json()

    raw_items = data.get("items")
    if not isinstance(raw_items, list) or not raw_items:
        raise HttpError(400, "Đơn hàng phải có ít nhất 1 món")
    items: dict[int, int] = {}  # gộp các dòng trùng dish_id (khóa chính order_items là (order_id, dish_id))
    for item in raw_items:
        if not isinstance(item, dict):
            raise HttpError(400, "Mỗi món phải là object {dish_id, quantity}")
        dish_id = v.integer(item, "dish_id", min_value=1)
        quantity = v.integer(item, "quantity", min_value=1)
        items[dish_id] = items.get(dish_id, 0) + quantity

    order = orders.create(
        customer_id=v.integer(data, "customer_id", min_value=1),
        restaurant_id=v.integer(data, "restaurant_id", min_value=1),
        items=items,
        delivery_address=v.text(data, "delivery_address"),
        delivery_latitude=v.number(data, "delivery_latitude"),
        delivery_longitude=v.number(data, "delivery_longitude"),
        payment_method=v.choice(data, "payment_method", orders.PAYMENT_METHODS, default="cod"),
        note=v.text(data, "note", required=False),
    )
    return json_response(order, 201)


def update_status(request):
    status = v.choice(request.json(), "status", orders.STATUSES)
    return orders.update_status(v.path_int(request, "id"), status)


def assign_shipper(request):
    data = request.json()
    return orders.assign_shipper(
        v.path_int(request, "id"),
        v.integer(data, "shipper_id", min_value=1),
        v.text(data, "message", required=False),
    )

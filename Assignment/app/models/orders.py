"""Model: orders + order_items + order_shipping """
import secrets
from datetime import datetime

from app.core import database
from app.core.http import HttpError

DELIVERY_FEE = 15000

# Trạng thái hiện tại -> các trạng thái được phép chuyển tới
TRANSITIONS = {
    "pending": {"confirmed", "cancelled"},
    "confirmed": {"preparing", "cancelled"},
    "preparing": {"shipping"},
    "shipping": {"delivered"},
    "delivered": set(),
    "cancelled": set(),
}
STATUSES = set(TRANSITIONS)
PAYMENT_METHODS = {"cod", "bank_transfer", "e_wallet"}

_LIST_SQL = """
    SELECT o.id, o.order_code, o.status, o.payment_method, o.payment_status,
           o.total_amount, o.delivery_fee, o.discount_amount, o.final_amount,
           o.delivery_address, o.note, o.created_at, o.updated_at,
           o.customer_id, c.name AS customer_name,
           o.restaurant_id, r.name AS restaurant_name,
           os.shipper_id, s.name AS shipper_name
    FROM orders o
    JOIN customers c   ON c.id = o.customer_id
    JOIN restaurants r ON r.id = o.restaurant_id
    LEFT JOIN order_shipping os ON os.order_id = o.id
    LEFT JOIN shippers s        ON s.id = os.shipper_id
    WHERE o.deleted_at IS NULL
"""


def list_all(customer_id: int | None = None) -> list[dict]:
    sql, params = _LIST_SQL, ()
    if customer_id:
        sql += " AND o.customer_id = %s"
        params = (customer_id,)
    return database.fetch_all(sql + " ORDER BY o.id DESC", params)


def get(order_id: int) -> dict | None:
    order = database.fetch_one(_LIST_SQL + " AND o.id = %s", (order_id,))
    if order:
        order["items"] = database.fetch_all(
            "SELECT oi.dish_id, d.name, oi.quantity, oi.unit_price, oi.quantity * oi.unit_price AS line_total "
            "FROM order_items oi JOIN dishes d ON d.id = oi.dish_id "
            "WHERE oi.order_id = %s ORDER BY d.name",
            (order_id,),
        )
    return order


def _new_order_code() -> str:
    return f"DH{datetime.now():%y%m%d}-{secrets.token_hex(3).upper()}"


def create(customer_id: int, restaurant_id: int, items: dict[int, int], delivery_address: str,
           delivery_latitude, delivery_longitude, payment_method: str, note: str | None) -> dict:
    """Tạo đơn trong MỘT transaction. `items` là {dish_id: quantity}.

    Giá lấy từ DB (không tin giá client gửi lên) và được lưu lại vào order_items.unit_price.
    """
    with database.transaction() as conn:
        if not conn.execute("SELECT 1 FROM customers WHERE id = %s", (customer_id,)).fetchone():
            raise HttpError(404, "Khách hàng không tồn tại")

        restaurant = conn.execute(
            "SELECT is_available FROM restaurants WHERE id = %s", (restaurant_id,)
        ).fetchone()
        if not restaurant:
            raise HttpError(404, "Nhà hàng không tồn tại")
        if not restaurant["is_available"]:
            raise HttpError(400, "Nhà hàng hiện không nhận đơn")

        dishes = {
            row["id"]: row
            for row in conn.execute(
                "SELECT id, name, unit_price, is_available FROM dishes "
                "WHERE restaurant_id = %s AND id = ANY(%s)",
                (restaurant_id, list(items)),
            ).fetchall()
        }
        for dish_id in items:
            dish = dishes.get(dish_id)
            if dish is None:
                raise HttpError(400, f"Món #{dish_id} không thuộc nhà hàng này")
            if not dish["is_available"]:
                raise HttpError(400, f"Món '{dish['name']}' hiện hết")

        total = sum(dishes[dish_id]["unit_price"] * qty for dish_id, qty in items.items())
        discount = 0
        final = total + DELIVERY_FEE - discount

        order_id = conn.execute(
            "INSERT INTO orders (customer_id, restaurant_id, order_code, delivery_address, "
            "delivery_latitude, delivery_longitude, payment_method, total_amount, delivery_fee, "
            "discount_amount, final_amount, note) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id",
            (customer_id, restaurant_id, _new_order_code(), delivery_address, delivery_latitude,
             delivery_longitude, payment_method, total, DELIVERY_FEE, discount, final, note),
        ).fetchone()["id"]

        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO order_items (order_id, dish_id, quantity, unit_price) VALUES (%s, %s, %s, %s)",
                [(order_id, dish_id, qty, dishes[dish_id]["unit_price"]) for dish_id, qty in items.items()],
            )
    return get(order_id)


def update_status(order_id: int, new_status: str) -> dict:
    with database.transaction() as conn:
        order = conn.execute(
            "SELECT id, status, payment_method FROM orders WHERE id = %s AND deleted_at IS NULL FOR UPDATE",
            (order_id,),
        ).fetchone()
        if not order:
            raise HttpError(404, "Không tìm thấy đơn hàng")
        if new_status not in TRANSITIONS[order["status"]]:
            raise HttpError(409, f"Không thể chuyển đơn từ '{order['status']}' sang '{new_status}'")

        shipping = conn.execute(
            "SELECT shipper_id FROM order_shipping WHERE order_id = %s", (order_id,)
        ).fetchone()
        if new_status == "shipping" and not shipping:
            raise HttpError(400, "Cần gán shipper trước khi bắt đầu giao")

        conn.execute("UPDATE orders SET status = %s, updated_at = now() WHERE id = %s", (new_status, order_id))

        if new_status == "shipping":
            conn.execute("UPDATE order_shipping SET pickup_at = now() WHERE order_id = %s", (order_id,))
        elif new_status == "delivered":
            conn.execute(
                "UPDATE order_shipping SET delivered_at = now(), cod_collected = %s WHERE order_id = %s",
                (order["payment_method"] == "cod", order_id),
            )
            conn.execute("UPDATE orders SET payment_status = 'paid' WHERE id = %s", (order_id,))
        if new_status in ("delivered", "cancelled") and shipping:
            conn.execute("UPDATE shippers SET status = 'available' WHERE id = %s", (shipping["shipper_id"],))
    return get(order_id)


def assign_shipper(order_id: int, shipper_id: int, message: str | None = None) -> dict:
    with database.transaction() as conn:
        order = conn.execute(
            "SELECT status FROM orders WHERE id = %s AND deleted_at IS NULL FOR UPDATE", (order_id,)
        ).fetchone()
        if not order:
            raise HttpError(404, "Không tìm thấy đơn hàng")
        if order["status"] not in ("confirmed", "preparing"):
            raise HttpError(409, "Chỉ gán shipper cho đơn đã xác nhận hoặc đang chuẩn bị")
        if conn.execute("SELECT 1 FROM order_shipping WHERE order_id = %s", (order_id,)).fetchone():
            raise HttpError(409, "Đơn này đã có shipper")

        shipper = conn.execute(
            "SELECT status FROM shippers WHERE id = %s FOR UPDATE", (shipper_id,)
        ).fetchone()
        if not shipper:
            raise HttpError(404, "Shipper không tồn tại")
        if shipper["status"] != "available":
            raise HttpError(409, "Shipper hiện không rảnh")

        conn.execute(
            "INSERT INTO order_shipping (order_id, shipper_id, message_to_shipper) VALUES (%s, %s, %s)",
            (order_id, shipper_id, message),
        )
        conn.execute("UPDATE shippers SET status = 'busy' WHERE id = %s", (shipper_id,))
    return get(order_id)

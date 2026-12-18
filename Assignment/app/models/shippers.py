"""Model: bảng shippers."""
from app.core import database


def list_all(status: str | None = None) -> list[dict]:
    sql = ("SELECT id, name, phone, car_no, status, rating, current_latitude, current_longitude "
           "FROM shippers")
    params = ()
    if status:
        sql += " WHERE status = %s"
        params = (status,)
    return database.fetch_all(sql + " ORDER BY name", params)

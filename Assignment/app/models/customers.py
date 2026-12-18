"""Model: customers + customer_addresses."""
from app.core import database


def list_all() -> list[dict]:
    return database.fetch_all("SELECT id, name, phone, email, created_at FROM customers ORDER BY name")


def get(customer_id: int) -> dict | None:
    customer = database.fetch_one(
        "SELECT id, name, phone, email, created_at FROM customers WHERE id = %s", (customer_id,)
    )
    if customer:
        customer["addresses"] = database.fetch_all(
            "SELECT id, label, address, ward, latitude, longitude, is_default "
            "FROM customer_addresses WHERE customer_id = %s ORDER BY is_default DESC, id",
            (customer_id,),
        )
    return customer


def create(name: str, phone: str, email: str | None) -> dict:
    return database.fetch_one(
        "INSERT INTO customers (name, phone, email) VALUES (%s, %s, %s) "
        "RETURNING id, name, phone, email, created_at",
        (name, phone, email),
    )

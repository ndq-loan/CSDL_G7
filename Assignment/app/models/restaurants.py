"""Model: restaurants + dishes."""
from app.core import database


def list_all() -> list[dict]:
    return database.fetch_all(
        "SELECT id, name, address, phone, rating, total_reviews, is_available, latitude, longitude "
        "FROM restaurants WHERE is_available ORDER BY rating DESC NULLS LAST, name"
    )


def get(restaurant_id: int) -> dict | None:
    restaurant = database.fetch_one(
        "SELECT id, name, address, phone, rating, total_reviews, is_available, latitude, longitude "
        "FROM restaurants WHERE id = %s",
        (restaurant_id,),
    )
    if restaurant:
        restaurant["dishes"] = list_dishes(restaurant_id)
    return restaurant


def list_dishes(restaurant_id: int) -> list[dict]:
    return database.fetch_all(
        "SELECT id, restaurant_id, name, description, unit_price, rating, is_available "
        "FROM dishes WHERE restaurant_id = %s ORDER BY id",
        (restaurant_id,),
    )

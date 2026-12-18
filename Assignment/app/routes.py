from app.controllers import (
    customers_controller,
    health_controller,
    orders_controller,
    restaurants_controller,
    route_controller,
    shippers_controller
)
from app.core.router import Router


def build_router() -> Router:
    r = Router()

    r.get("/api/health", health_controller.health)

    # === Get Customers ===
    r.get("/api/customers", customers_controller.index)
    r.post("/api/customers", customers_controller.create)
    r.get("/api/customers/{id}", customers_controller.show)

    # === Get Restaurants ===
    r.get("/api/restaurants", restaurants_controller.index)
    r.get("/api/restaurants/{id}", restaurants_controller.show)

    # === Get Shipper ===
    r.get("/api/shippers", shippers_controller.index)

    # === Get Order ==
    r.get("/api/orders", orders_controller.index)
    r.post("/api/orders", orders_controller.create)
    r.get("/api/orders/{id}", orders_controller.show)
    r.patch("/api/orders/{id}/status", orders_controller.update_status)
    r.post("/api/orders/{id}/shipper", orders_controller.assign_shipper)

    r.get("/api/route", route_controller.show)
    return r

"""Controller: kiểm tra server + DB """
from app.core import database


def health(request):
    database.fetch_one("SELECT 1 AS ok")
    return {"status": "ok"}

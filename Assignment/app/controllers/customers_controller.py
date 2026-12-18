"""Controller: nhận request về khách hàng -> kiểm tra đầu vào -> gọi model -> trả kết quả."""
import re

from app.core import validation as v
from app.core.http import HttpError, json_response
from app.models import customers

_PHONE = re.compile(r"\+?\d{8,14}")


def index(request):
    return customers.list_all()


def show(request):
    customer = customers.get(v.path_int(request, "id"))
    if not customer:
        raise HttpError(404, "Không tìm thấy khách hàng")
    return customer


def create(request):
    data = request.json()
    phone = v.text(data, "phone", max_len=15)
    if not _PHONE.fullmatch(phone):
        raise HttpError(400, "Số điện thoại không hợp lệ (8-14 chữ số)")
    row = customers.create(
        name=v.text(data, "name", max_len=100),
        phone=phone,
        email=v.text(data, "email", required=False, max_len=255),
    )
    return json_response(row, 201)

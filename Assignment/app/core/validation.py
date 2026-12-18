"""Hàm kiểm tra / làm sạch dữ liệu đầu vào. Sai dữ liệu -> HttpError 400."""
from app.core.http import HttpError


def text(data: dict, key: str, required: bool = True, max_len: int | None = None):
    value = data.get(key)
    if value is None or (isinstance(value, str) and not value.strip()):
        if required:
            raise HttpError(400, f"Thiếu trường '{key}'")
        return None
    if not isinstance(value, str):
        raise HttpError(400, f"Trường '{key}' phải là chuỗi")
    value = value.strip()
    if max_len and len(value) > max_len:
        raise HttpError(400, f"Trường '{key}' tối đa {max_len} ký tự")
    return value


def integer(data: dict, key: str, required: bool = True, min_value: int | None = None):
    value = data.get(key)
    if value is None or value == "":
        if required:
            raise HttpError(400, f"Thiếu trường '{key}'")
        return None
    if isinstance(value, str) and value.strip().lstrip("-").isdigit():
        value = int(value)
    if isinstance(value, bool) or not isinstance(value, int):
        raise HttpError(400, f"Trường '{key}' phải là số nguyên")
    if min_value is not None and value < min_value:
        raise HttpError(400, f"Trường '{key}' phải >= {min_value}")
    return value


def number(data: dict, key: str, required: bool = False):
    value = data.get(key)
    if value is None or value == "":
        if required:
            raise HttpError(400, f"Thiếu trường '{key}'")
        return None
    try:
        if isinstance(value, bool):
            raise ValueError
        return float(value)
    except (TypeError, ValueError):
        raise HttpError(400, f"Trường '{key}' phải là số")


def choice(data: dict, key: str, allowed, default: str | None = None) -> str:
    value = data.get(key, default)
    if value not in allowed:
        raise HttpError(400, f"Trường '{key}' phải thuộc: {', '.join(sorted(allowed))}")
    return value


def path_int(request, name: str) -> int:
    """Lấy tham số số nguyên trên URL, vd /api/orders/{id}."""
    raw = request.params.get(name, "")
    if not raw.isdigit():
        raise HttpError(400, f"'{name}' trên URL phải là số nguyên dương")
    return int(raw)


def query_int(request, name: str):
    """Lấy query-string số nguyên (tùy chọn), vd ?customer_id=3."""
    raw = request.query.get(name)
    if raw is None or raw == "":
        return None
    if not raw.isdigit():
        raise HttpError(400, f"Tham số '{name}' phải là số nguyên dương")
    return int(raw)

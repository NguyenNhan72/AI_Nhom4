"""Kiểm tra dữ liệu người dùng nhập ở trang Dự đoán giá, theo docs/data_contract.md."""

import math

CATEGORY_LABELS = {"district": "Quận, huyện", "property_type": "Loại bất động sản",
                   "frontage": "Mặt tiền/hẻm", "legal_status": "Pháp lý"}
# Ô không áp dụng cho loại nhà thì ẩn và gửi 0, giống cách ghi trong dữ liệu huấn luyện.
NOT_APPLICABLE = {"Căn hộ chung cư": "width", "Đất": "bedrooms"}


def is_number(value):
    return type(value) in (int, float) and math.isfinite(value)


def validate(house, categories):
    """Trả về {tên trường: lỗi}. width và bedrooms được để trống (None)."""
    errors = {}
    if not is_number(house["area"]) or house["area"] <= 0:
        errors["area"] = "Vui lòng nhập diện tích lớn hơn 0 m²."

    hidden = NOT_APPLICABLE.get(house["property_type"])
    width, bedrooms = house["width"], house["bedrooms"]
    if hidden != "width" and width is not None and (not is_number(width) or width <= 0):
        errors["width"] = "Chiều rộng phải lớn hơn 0 m, hoặc để trống nếu không biết."
    if hidden != "bedrooms" and bedrooms is not None and (
            not is_number(bedrooms) or bedrooms < 1 or bedrooms != int(bedrooms)):
        errors["bedrooms"] = "Số phòng ngủ phải là số nguyên từ 1, hoặc để trống nếu không biết."

    for name, label in CATEGORY_LABELS.items():
        if house[name] not in categories[name]:
            errors[name] = f"Vui lòng chọn {label.lower()} trong danh sách."
    return errors

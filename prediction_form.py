"""T58: kiểm tra dữ liệu của biểu mẫu, chưa gọi mô hình."""

import json
import math
from pathlib import Path

METADATA = Path(__file__).resolve().parent / "models" / "metadata.json"
MODELS = ("Linear Regression", "Polynomial Regression", "Decision Tree")
CATEGORY_LABELS = {"district": "Quận, huyện", "property_type": "Loại bất động sản"}
ROOM_LABELS = {"bedrooms": "Phòng ngủ", "bathrooms": "Phòng tắm"}


def read_options(path=METADATA):
    """Định dạng tạm chờ T06: features là danh sách cột, categories chứa các lựa chọn."""
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return {}, (), "Chưa có danh mục từ tập huấn luyện. Bạn vẫn có thể kiểm tra diện tích."
    except (OSError, ValueError):
        return {}, (), "Không đọc được models/metadata.json. Hãy kiểm tra lại tệp."

    problem = "Cấu trúc metadata chưa phù hợp. Nhóm cần đối chiếu với Data Contract."
    if not isinstance(data, dict):
        return {}, (), problem
    features = data.get("features")
    categories = data.get("categories")
    if not isinstance(features, list) or not all(isinstance(x, str) for x in features):
        return {}, (), problem
    required = {"area", *CATEGORY_LABELS}
    if (not required.issubset(features) or set(features) - required - ROOM_LABELS.keys()
            or len(features) != len(set(features)) or not isinstance(categories, dict)):
        return {}, (), problem

    options = {}
    for name in CATEGORY_LABELS:
        values = categories.get(name)
        if not isinstance(values, list) or not values:
            return {}, (), problem
        if not all(isinstance(x, str) and x.strip() for x in values):
            return {}, (), problem
        options[name] = list(dict.fromkeys(values))
    rooms = tuple(name for name in ROOM_LABELS if name in features)
    return options, rooms, None


def validate(values, options, rooms):
    """Trả về lỗi từng trường. Danh mục trống luôn chặn xác nhận toàn bộ."""
    errors = {}
    area = values.get("area")
    if area is None:
        errors["area"] = "Vui lòng nhập diện tích."
    elif type(area) not in (float, int) or not math.isfinite(area) or area <= 0:
        errors["area"] = "Diện tích phải là số lớn hơn 0 m²."

    for name in rooms:
        number = values.get(name)
        if number is None:
            errors[name] = f"Vui lòng nhập số {ROOM_LABELS[name].lower()}."
        elif type(number) is not int or number < 0:
            errors[name] = "Số phòng phải là số nguyên từ 0 trở lên."

    for name, label in CATEGORY_LABELS.items():
        if not options.get(name):
            errors["metadata"] = "Chưa có đủ danh mục để kiểm tra toàn bộ thông tin."
        elif values.get(name) not in options[name]:
            errors[name] = f"Vui lòng chọn {label.lower()} trong danh sách."

    if values.get("model") not in MODELS:
        errors["model"] = "Vui lòng chọn một mô hình trong danh sách."
    return errors

"""Dự đoán giá một bất động sản bằng mô hình đã lưu, kèm cảnh báo và tin tương tự.

Trang web gọi file này. Chạy thử: python -m src.predict
"""
import json

import pandas as pd

from src.config import FEATURES, MODELS_DIR, NUMERIC_FEATURES

METADATA_FILE = MODELS_DIR / "metadata.json"
UNITS = {"area": ("Diện tích", "m²"), "width": ("Chiều rộng", "m"), "bedrooms": ("Số phòng ngủ", "phòng")}


def load_metadata():
    return json.loads(METADATA_FILE.read_text(encoding="utf-8"))


def predict_price(model, house):
    """house là dict đủ các cột FEATURES. Trả về giá (tỷ đồng) và đơn giá (triệu đồng/m²).

    width hoặc bedrooms bằng None thì Pipeline tự điền median của cùng loại bất động sản.
    """
    X = pd.DataFrame([house])[FEATURES]
    X[NUMERIC_FEATURES] = X[NUMERIC_FEATURES].astype(float)
    price = float(model.predict(X)[0])
    return price, price * 1000 / house["area"]


def number(value):
    """2500 -> '2.500', 9.65 -> '9,65'. Không dùng :g vì số lớn sẽ thành 2.5e+03."""
    return f"{value:,.2f}".rstrip("0").rstrip(".").translate(str.maketrans(",.", ".,"))


def warnings_for(house, price, metadata, train):
    """Lý do khiến dự đoán kém tin cậy: đầu vào, loại nhà ở khu vực hoặc giá nằm ngoài những gì train từng có."""
    messages = []
    for col, (label, unit) in UNITS.items():
        value, limit = house[col], metadata["ranges"][col]
        # 0 ở width, bedrooms nghĩa là "không áp dụng" (contract mục 3), None là để trống.
        if value and not limit["min"] <= value <= limit["max"]:
            messages.append(f"{label} {number(value)} {unit} nằm ngoài dữ liệu huấn luyện "
                            f"({number(limit['min'])} đến {number(limit['max'])} {unit}).")
    # Từng số đều hợp lệ nhưng ghép lại có thể vô lý, ví dụ nhà 10 m² có 20 phòng ngủ.
    kind = train[train["property_type"] == house["property_type"]]
    for col, label in (("bedrooms", "Diện tích mỗi phòng ngủ"), ("width", "Chiều dài (diện tích chia chiều rộng)")):
        if house[col]:
            ratio = house["area"] / house[col]
            low, high = (kind["area"] / kind[col])[kind[col] > 0].quantile([0.005, 0.995])
            if not low <= ratio <= high:
                unit = "m²" if col == "bedrooms" else "m"
                messages.append(f"{label} là {number(ratio)} {unit}, rất hiếm gặp với {house['property_type'].lower()} "
                                f"(thường từ {number(low)} đến {number(high)} {unit}).")
    same = (train["district"] == house["district"]) & (train["property_type"] == house["property_type"])
    if same.sum() < 10:
        messages.append(f"Dữ liệu huấn luyện chỉ có {same.sum()} tin loại {house['property_type'].lower()} "
                        f"ở {house['district']}.")
    low, high = train["price"].min(), train["price"].max()
    if not low <= price <= high:
        messages.append(f"Giá dự đoán nằm ngoài mức giá trong dữ liệu ({number(low)} đến {number(high)} tỷ đồng).")
    return messages


def similar_prices(house, train):
    """Giá các tin train cùng khu vực, cùng loại, diện tích chênh không quá 20%."""
    same = ((train["district"] == house["district"]) & (train["property_type"] == house["property_type"])
            & train["area"].between(house["area"] * 0.8, house["area"] * 1.2))
    return train.loc[same, "price"]


def main():
    from src.evaluate import load_models

    house = {"area": 70, "width": 0, "bedrooms": 2, "district": "Quận 7", "property_type": "Căn hộ chung cư",
             "frontage": "Đường chính", "legal_status": "Có sổ"}
    print(house)
    for name, model in load_models().items():
        price, unit_price = predict_price(model, house)
        print(f"{name}: {price:.2f} tỷ đồng, {unit_price:.1f} triệu đồng/m²")


if __name__ == "__main__":
    main()

import math
from html import escape

import streamlit as st

from prediction_form import CATEGORY_LABELS, NOT_APPLICABLE, validate
from src.evaluate import MODEL_NAMES
from src.predict import predict_price, similar_prices, warnings_for
from ui_t57 import TYPE_ICONS, card, heading, note, resource_panel, row, vn
from web_resources import ResourceError, model, report, train_data

heading("Dự đoán giá", "Nhập thông tin bất động sản, chọn mô hình rồi bấm Dự đoán giá.")
with resource_panel(required=True):
    metadata = report("metadata")
options = metadata["categories"]
house, slots = {}, {}


def choose(name, **kwargs):
    house[name] = st.selectbox(CATEGORY_LABELS[name], options[name], key=f"house_{name}", **kwargs)
    slots[name] = st.empty()


def number(name, label, **kwargs):
    """Không đặt min_value: để validate báo lỗi rõ ràng thay vì tự sửa số người dùng nhập."""
    house[name] = st.number_input(label, value=None, key=f"house_{name}", **kwargs)
    slots[name] = st.empty()


left, right = st.columns([1.15, 1], gap="medium")
with left, st.container(key="sg-prediction"):
    st.html("<h2>Thông tin bất động sản</h2>")
    house["property_type"] = st.segmented_control(
        CATEGORY_LABELS["property_type"], options["property_type"], default=options["property_type"][0], required=True,
        format_func=lambda kind: f"{TYPE_ICONS.get(kind, '')} {kind}", key="house_property_type",
    )
    hidden = NOT_APPLICABLE.get(house["property_type"])

    one, two = st.columns(2)
    with one:
        choose("district", index=None, placeholder="Chọn khu vực")
    with two:
        number("area", "Diện tích (m²)", step=1.0, format="%g", placeholder="Ví dụ: 70")
    shown = [f for f in (("bedrooms", "Số phòng ngủ"), ("width", "Chiều rộng (m)")) if f[0] != hidden]
    for column, (name, label) in zip(st.columns(2), shown):
        with column:
            number(name, label, step=1.0, format="%g", placeholder="Để trống nếu không biết")
    if hidden:
        house[hidden] = 0
    one, two = st.columns(2)
    unknown = "Không rõ"
    with one:
        choose("frontage", index=options["frontage"].index(unknown))
    with two:
        choose("legal_status", index=options["legal_status"].index(unknown))
    model_key = st.selectbox("Mô hình dự đoán", list(MODEL_NAMES), index=list(MODEL_NAMES).index("polynomial_regression"),
                             format_func=MODEL_NAMES.get, key="house_model")
    submitted = st.button("Dự đoán giá", type="primary", width="stretch")

errors = validate(house, options) if submitted else {}
for name, message in errors.items():
    slots[name].error(message)

with right, resource_panel():
    if submitted and not errors:
        train = train_data()
        estimator = model(model_key)
        try:
            price, unit_price = predict_price(estimator, house)
            if not all(math.isfinite(v) and v > 0 for v in (price, unit_price)):
                raise ValueError
        except (ValueError, TypeError, ArithmeticError, AttributeError, IndexError, KeyError) as exc:
            raise ResourceError("Không tính được giá hợp lệ. Hãy kiểm tra thông tin và mô hình đã chọn.") from exc
        detail = ""
        with resource_panel():
            medae = report("metrics")["models"][model_key]["test_medae"]
            detail = f"<p>Một nửa số tin kiểm thử lệch dưới {vn(medae, 2)} tỷ, nửa còn lại lệch nhiều hơn.</p>"
        row(card("Giá dự đoán", f"""
            <strong>{vn(price, 2)} tỷ đồng</strong>
            <div class="sg-line">Đơn giá <b>{vn(unit_price, 1)} triệu đồng/m²</b></div>
            <div class="sg-line">Mô hình <b>{escape(MODEL_NAMES[model_key])}</b></div>
            {detail}
        """, dark=True))
        for message in warnings_for(house, price, metadata, train):
            st.warning(f"{message} Kết quả có thể sai nhiều.", icon=":material/warning:")
        prices = similar_prices(house, train)
        if len(prices) >= 5:
            low, middle, high = prices.quantile([.25, .5, .75])
            body = (f"<p>{vn(len(prices))} tin cùng khu vực, cùng loại, diện tích chênh không quá 20%.</p>"
                    f"<p>Giá trung vị <b>{vn(middle, 1)} tỷ</b>, nửa ở giữa từ {vn(low, 1)} đến {vn(high, 1)} tỷ.</p>")
        else:
            body = f"<p>Chỉ có {len(prices)} tin tương tự, chưa đủ để so sánh.</p>"
        row(card("Tin tương tự trong dữ liệu", body))
        note("Diện tích và khu vực ảnh hưởng nhiều nhất đến kết quả. Xem chi tiết ở trang Yếu tố ảnh hưởng.")
    else:
        row(card("Giá dự đoán", """
            <strong>— tỷ đồng</strong>
            <p>Kết quả sẽ hiện ở đây sau khi bạn bấm Dự đoán giá.</p>
        """, dark=True))

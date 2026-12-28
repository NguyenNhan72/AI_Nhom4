import pandas as pd
import streamlit as st

from src.config import FEATURES
from ui_t57 import bar_chart, card, district_map, heading, resource_panel, row, show_chart, vn
from web_resources import report, train_data

heading(
    "Dự đoán giá bất động sản TP.HCM",
    "Khám phá dữ liệu nhà đất và so sánh kết quả từ ba mô hình học máy.",
)

# Liên kết Streamlit dùng cùng trang với mục Dự đoán giá trên thanh bên.
with st.container(key="sg-hero"):
    st.html("""
        <div class="sg-hero-copy">
            <small>ƯỚC TÍNH GIÁ NHÀ</small>
            <h2>Nhà bạn giá bao nhiêu?</h2>
            <p>Nhập vị trí, diện tích và số phòng để xem giá tham khảo.</p>
        </div>
    """)
    st.page_link("pages/4_Price_Prediction.py", label="Dự đoán giá  →")

df = metrics = None
with resource_panel():
    df = train_data()
with resource_panel():
    metrics = report("metrics")
total = vn(metrics["n_train"] + metrics["n_test"]) if metrics else "—"
split = f"{vn(metrics['n_train'])} / {vn(metrics['n_test'])}" if metrics else "—"
districts = df["district"].nunique() if df is not None else "—"
row(
    card("Số tin đã làm sạch", f"<strong>{total}</strong>"),
    card("Đặc trưng đầu vào", f"<strong>{len(FEATURES)}</strong>"),
    card("Quận, huyện", f"<strong>{districts}</strong>"),
    card("Train / test", f"<strong>{split}</strong>"),
)
row(card(
    "Bài toán",
    "<p>Đây là bài toán hồi quy: từ diện tích, khu vực, loại nhà và các đặc điểm khác, mô hình ước tính giá rao bán. "
    "Ba thuật toán được so sánh là Linear Regression, Polynomial Regression và Decision Tree.</p>",
))

if df is not None:
    unit_price = (df["price"] * 1000 / df["area"]).groupby(df["district"]).median().sort_values(ascending=False)
    left, right = st.columns(2, gap="medium")
    with left:
        edges = [0, 1, 2, 5, 10, 20, 50, 100, float("inf")]
        names = ["Đến 1", "1 đến 2", "2 đến 5", "5 đến 10", "10 đến 20", "20 đến 50", "50 đến 100", "Trên 100"]
        groups = pd.cut(df["price"], edges, labels=names).value_counts(sort=False)
        show_chart("price", "Phân bố giá", f"Tập huấn luyện (tỷ đồng). Giá trung vị là {vn(df['price'].median(), 1)} tỷ.",
                   bar_chart(groups, "Số tin"))
        show_chart("unit", "10 khu vực có giá mỗi m² cao nhất", "Giá trung vị. Trang Phân tích dữ liệu có đủ các khu vực.",
                   bar_chart(unit_price.head(10), "Triệu đồng/m²"))
    with right, resource_panel():
        show_chart("map", "Bản đồ giá mỗi m²", "Giá trung vị theo quận, huyện. Rê chuột vào từng khu vực để xem số.",
                   district_map(unit_price, "Triệu đồng/m²"))

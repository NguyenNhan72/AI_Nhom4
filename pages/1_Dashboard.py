import streamlit as st

from ui_t57 import card, chart, heading, row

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

row(
    card("Số mẫu đã xử lý", "<strong>—</strong>"),
    card("Số đặc trưng", "<strong>—</strong>"),
    card("Nguồn dự kiến", "<strong>Kaggle</strong>"),
)
row(
    chart("Phân bố giá nhà", "Số mẫu theo khoảng giá (tỷ đồng)", "Chờ dữ liệu để vẽ biểu đồ tần suất"),
    chart("Giá theo quận, huyện", "Giá trung vị (tỷ đồng) theo khu vực", "Chờ dữ liệu để so sánh khu vực"),
)

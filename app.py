"""Chạy từ thư mục AI_Nhom4 bằng python -m streamlit run app.py."""

from pathlib import Path

import streamlit as st

st.set_page_config(page_title="Nhà Sài Gòn", layout="wide", initial_sidebar_state="auto")

# Chỉ đăng ký 5 trang trong pages/. Dashboard là trang mặc định.
pages = [
    st.Page(
        "pages/1_Dashboard.py",
        title="Tổng quan",
        icon=":material/dashboard:",
        default=True,
    ),
    st.Page(
        "pages/2_Data_Analysis.py",
        title="Phân tích dữ liệu",
        icon=":material/table_chart:",
        url_path="phan-tich",
    ),
    st.Page(
        "pages/3_Model_Comparison.py",
        title="So sánh mô hình",
        icon=":material/bar_chart:",
        url_path="so-sanh",
    ),
    st.Page(
        "pages/4_Price_Prediction.py",
        title="Dự đoán giá",
        icon=":material/home:",
        url_path="du-doan",
    ),
    st.Page(
        "pages/5_Model_Insights.py",
        title="Yếu tố ảnh hưởng",
        icon=":material/tune:",
        url_path="yeu-to",
    ),
]

current_page = st.navigation(pages, position="hidden")
css = Path(__file__).parent / "assets" / "nhasaigon.css"
st.html(f"<style>{css.read_text(encoding='utf-8')}</style>")

with st.sidebar:
    st.html("""
        <div class="sg-brand">Nhà Sài Gòn</div>
        <div class="sg-label">KHÔNG GIAN LÀM VIỆC</div>
    """)
    for page in pages:
        key = "sg-active" if page.url_path == current_page.url_path else None
        with st.container(key=key):
            st.page_link(page, label=page.title, icon=page.icon)

st.html("""
    <div class="sg-top">
        <span>TP. HỒ CHÍ MINH &nbsp; / &nbsp; BẤT ĐỘNG SẢN</span>
        <span class="sg-tag">Dữ liệu tin rao 30/09/2025</span>
    </div>
""")
current_page.run()
st.html("""
    <div class="sg-footer">
        Dữ liệu: Ho Chi Minh City Real Estate Data 2025 (Kaggle, CC BY-NC 4.0), thu thập ngày 30/09/2025.
        Giá dự đoán là giá rao bán ước tính, chỉ để tham khảo.<br>
        Ảnh: Pimnl, Wikimedia Commons (CC0). Ranh giới quận, huyện: geoBoundaries, OCHA (CC BY 3.0 IGO).
    </div>
""")

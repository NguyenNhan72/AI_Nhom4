import math

import altair as alt
import streamlit as st

from src.config import RANDOM_STATE
from src.visualize import LABELS, correlation
from ui_t57 import GREEN, INK, bar_chart, card, heading, resource_panel, row, show_chart, table, vn
from web_resources import train_data


def change_page(page=1):
    st.session_state.analysis_page = page


def clear_filters():
    st.session_state.filter_district = []
    st.session_state.filter_type = []
    change_page()


def paginate(data, page, size):
    pages = max(1, math.ceil(len(data) / size))
    page = min(max(1, page), pages)
    return data.iloc[(page - 1) * size:page * size], page, pages


heading(
    "Phân tích dữ liệu",
    "Các tin trong tập huấn luyện. Tập kiểm thử được giữ riêng để đánh giá mô hình.",
)
with resource_panel(required=True):
    df = train_data()

if "filter_district" not in st.session_state:
    change_page()
left, right = st.columns(2)
districts = left.multiselect(LABELS["district"], sorted(df["district"].unique()), placeholder="Tất cả",
                             key="filter_district", on_change=change_page)
kinds = right.multiselect(LABELS["property_type"], sorted(df["property_type"].unique()), placeholder="Tất cả",
                          key="filter_type", on_change=change_page)
st.button("Xóa lọc", disabled=not (districts or kinds), on_click=clear_filters, key="clear_filters")
view = df
if districts:
    view = view[view["district"].isin(districts)]
if kinds:
    view = view[view["property_type"].isin(kinds)]
if view.empty:
    st.info("Không có tin nào khớp bộ lọc. Hãy chọn thêm khu vực hoặc loại bất động sản.")
    st.stop()

view = view.assign(unit_price=view["price"] * 1000 / view["area"])
rows = [("Diện tích (m²)", "area"), ("Giá (tỷ đồng)", "price"), ("Giá mỗi m² (triệu đồng)", "unit_price")]
row(card(f"Thống kê mô tả ({vn(len(view))} tin)", table(
    ["Đại lượng", "Nhỏ nhất", "25%", "Trung vị", "Trung bình", "75%", "Lớn nhất", "Độ lệch chuẩn"],
    [[label, *(vn(v, 1) for v in view[col].agg(
        ["min", lambda s: s.quantile(.25), "median", "mean", lambda s: s.quantile(.75), "max"])),
      vn(view[col].std(ddof=0), 1)] for label, col in rows],
)))

left, right = st.columns(2, gap="medium")
by_district = view.groupby("district")
with left:
    show_chart("d-price", "Giá theo khu vực", "Giá trung vị của một bất động sản.",
               bar_chart(by_district["price"].median().sort_values(ascending=False), "Tỷ đồng", 1))
with right:
    show_chart("d-unit", "Giá mỗi m² theo khu vực", "Giá trung vị, dễ so sánh hơn vì đã loại bớt ảnh hưởng của diện tích.",
               bar_chart(by_district["unit_price"].median().sort_values(ascending=False), "Triệu đồng/m²"))

left, right = st.columns([1.4, 1], gap="medium")
with left:
    sample = view.sample(min(len(view), 2000), random_state=RANDOM_STATE)
    log = dict(type="log", nice=False)
    points = alt.Chart(sample, height=340).mark_circle(color=GREEN, size=28, opacity=0.35).encode(
        x=alt.X("area:Q", title="Diện tích (m², trục log)", scale=alt.Scale(**log), axis=alt.Axis(values=[10, 100, 1000, 10000], labelExpr="replace(datum.label, ',', '.')")),
        y=alt.Y("price:Q", title="Giá (tỷ đồng, trục log)", scale=alt.Scale(**log), axis=alt.Axis(values=[1, 10, 100])),
        tooltip=[alt.Tooltip("district", title="Khu vực"), alt.Tooltip("property_type", title="Loại"),
                 alt.Tooltip("area", title="Diện tích (m²)"), alt.Tooltip("price", title="Giá (tỷ đồng)")],
    )
    show_chart("scatter", "Diện tích và giá", f"Mỗi chấm là một tin. Hiển thị {vn(len(sample))} trong {vn(len(view))} tin sau lọc.", points)
with right:
    corr = correlation(view).rename_axis("a").reset_index().melt("a", var_name="b", value_name="r")
    corr["text"] = [vn(r, 2) if math.isfinite(r) else "—" for r in corr["r"]]
    order = [LABELS[c] for c in ("area", "width", "bedrooms", "price")]
    grid = alt.Chart(corr, height=340).encode(
        x=alt.X("a:N", sort=order, title=None, axis=alt.Axis(labelAngle=-35)), y=alt.Y("b:N", sort=order, title=None))
    show_chart("corr", "Tương quan Spearman", "Tính sau lọc. Dấu — cho biết thiếu dữ liệu hoặc giá trị không thay đổi.",
               grid.mark_rect(stroke="white", strokeWidth=2).encode(color=alt.Color(
                   "r:Q", legend=None, scale=alt.Scale(domain=[-1, 0, 1], range=["#f47230", "#f1f6f5", "#4fb3a5"])))
               + grid.mark_text(color=INK, fontSize=14).encode(text="text:N"))

with st.container(key="sg-box-records"):
    st.html("<h2>Xem dữ liệu</h2><p>Bấm vào tên cột để sắp xếp. Chiều rộng 0 ở chung cư và phòng ngủ 0 ở đất nghĩa là không áp dụng.</p>")
    with st.container(key="sg-pagination", horizontal=True, vertical_alignment="bottom"):
        size = st.selectbox("Số tin mỗi trang", [50, 100, "Tất cả"], key="page_size",
                            width=145, on_change=change_page)
        part, page, pages = paginate(view, st.session_state.analysis_page, len(view) if size == "Tất cả" else size)
        change_page(page)
        st.button("Trang trước", disabled=page == 1, on_click=change_page, args=(page - 1,), key="prev_page")
        st.button("Trang sau", disabled=page == pages, on_click=change_page, args=(page + 1,), key="next_page")
    st.caption(f"Trang {page}/{pages} · {vn(len(view))} tin. Chọn “Tất cả” để sắp xếp toàn bộ bảng.")
    st.dataframe(part.drop(columns="unit_price").rename(columns={**LABELS, "area": "Diện tích (m²)", "width": "Chiều rộng (m)",
                                                                  "price": "Giá (tỷ đồng)"}), hide_index=True, height=320, placeholder="—")

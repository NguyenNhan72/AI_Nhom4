import altair as alt
import streamlit as st

from src.config import RANDOM_STATE
from src.visualize import LABELS, correlation
from ui_t57 import GREEN, INK, bar_chart, card, heading, row, show_chart, table, train_data, vn

heading(
    "Phân tích dữ liệu",
    "Các tin trong tập huấn luyện. Tập kiểm thử được giữ riêng để đánh giá mô hình.",
)
df = train_data()

left, right = st.columns(2)
districts = left.multiselect(LABELS["district"], sorted(df["district"].unique()), placeholder="Tất cả", key="filter_district")
kinds = right.multiselect(LABELS["property_type"], sorted(df["property_type"].unique()), placeholder="Tất cả", key="filter_type")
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
    show_chart("scatter", "Diện tích và giá", f"Mỗi chấm là một tin, {vn(len(sample))} tin chọn ngẫu nhiên. "
               "Nhà rộng hơn thường đắt hơn nhưng giá rất phân tán.", points)
with right:
    corr = correlation(df).rename_axis("a").reset_index().melt("a", var_name="b", value_name="r")
    corr["text"] = [vn(r, 2) for r in corr["r"]]
    order = [LABELS[c] for c in ("area", "width", "bedrooms", "price")]
    grid = alt.Chart(corr, height=340).encode(
        x=alt.X("a:N", sort=order, title=None, axis=alt.Axis(labelAngle=0)), y=alt.Y("b:N", sort=order, title=None))
    show_chart("corr", "Tương quan Spearman", "Tính trên toàn bộ tập huấn luyện. Càng gần 1 thì càng tăng cùng nhau.",
               grid.mark_rect(stroke="white", strokeWidth=2).encode(color=alt.Color(
                   "r:Q", legend=None, scale=alt.Scale(domain=[-1, 0, 1], range=["#f47230", "#f1f6f5", "#4fb3a5"])))
               + grid.mark_text(color=INK, fontSize=14).encode(text="text:N"))

with st.container(key="sg-box-records"):
    st.html("<h2>Xem dữ liệu</h2><p>Bấm vào tên cột để sắp xếp. Chiều rộng 0 ở chung cư và phòng ngủ 0 ở đất nghĩa là không áp dụng.</p>")
    st.dataframe(view.drop(columns="unit_price").rename(columns={**LABELS, "area": "Diện tích (m²)", "width": "Chiều rộng (m)",
                                                                  "price": "Giá (tỷ đồng)"}), hide_index=True, height=320)

from ui_t57 import card, chart, heading, note, row, table

heading(
    "So sánh mô hình",
    "Ba mô hình sẽ được đánh giá trên cùng một tập kiểm thử sau khi huấn luyện.",
)

models = {
    "Linear Regression": "Ước tính giá bằng tổng có trọng số của các đặc trưng.",
    "Polynomial Regression": "Dùng các biến đa thức để mô tả quan hệ phi tuyến.",
    "Decision Tree": "Chia nhà đất thành các nhóm theo điều kiện của từng đặc trưng.",
}
row(*(card(name, f"<p>{summary}</p>") for name, summary in models.items()))
results = table(
    ["Mô hình", "RMSE (tỷ đồng) ↓", "R² ↑"],
    [[name, "—", "—"] for name in models],
)
row(card("Kết quả kiểm thử", results))
row(
    chart("Sai số RMSE", "Càng thấp càng tốt · tỷ đồng", "Chờ kết quả của ba mô hình"),
    chart("Hệ số R²", "Càng gần 1 càng tốt", "Chờ kết quả của ba mô hình"),
)
note("Chưa có kết quả kiểm thử để xác định mô hình tốt nhất.")

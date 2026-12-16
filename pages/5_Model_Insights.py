from ui_t57 import card, chart, heading, note, row, table

heading("Yếu tố ảnh hưởng", "Xem năm đặc trưng quan trọng nhất đối với dự đoán của mô hình.")
ranking = table(
    ["Hạng", "Đặc trưng", "Điểm quan trọng"],
    [[str(rank), "—", "—"] for rank in range(1, 6)],
)
row(
    card("5 đặc trưng quan trọng nhất", ranking),
    chart("Mức độ quan trọng", "So sánh điểm của các đặc trưng.", "Chờ biểu đồ thanh ngang"),
)
row(
    card("Cách đọc điểm quan trọng", "<p>Với cây quyết định, điểm cao cho biết đặc trưng giúp giảm sai số nhiều khi chia dữ liệu.</p>"),
    card("Kiểm tra bằng hoán vị", "<p>Nếu việc đảo ngẫu nhiên một đặc trưng khiến mô hình dự đoán kém đi, mô hình phụ thuộc vào đặc trưng đó.</p>"),
)
note("Mức độ quan trọng trong mô hình không chứng minh quan hệ nhân quả.")

from ui_t57 import card, chart, heading, row, table

heading(
    "Phân tích dữ liệu",
    "Khám phá các mẫu đã xử lý và mối liên hệ giữa diện tích với giá.",
)

records = table(
    ["Quận, huyện", "Loại nhà đất", "Diện tích (m²)", "Phòng ngủ", "Phòng tắm", "Giá (tỷ đồng)"],
    [],
)
row(card("Bản ghi", records + "<p>Chưa có bản ghi. Bộ lọc khu vực sẽ mở khi có dữ liệu.</p>"))

statistics = table(
    ["Đại lượng", "Nhỏ nhất", "Trung bình", "Trung vị", "Lớn nhất", "Độ lệch chuẩn"],
    [["Diện tích (m²)", "—", "—", "—", "—", "—"], ["Giá (tỷ đồng)", "—", "—", "—", "—", "—"]],
)
row(card("Thống kê mô tả", statistics))
row(
    chart("Giá theo khu vực", "Trung vị · tỷ đồng", "Chờ biểu đồ cột"),
    chart("Diện tích và giá", "Diện tích (m²) và giá (tỷ đồng)", "Chờ biểu đồ phân tán"),
    chart("Tương quan", "Giữa các biến số", "Chờ bản đồ nhiệt"),
)

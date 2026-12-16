from ui_t57 import card, heading, note, row

heading("Dự đoán giá", "Thông tin căn nhà và mô hình sẽ được dùng để ước tính giá bán tại TP.HCM.")

# T57 chỉ minh họa bố cục. T58 sẽ thay phần này bằng biểu mẫu Streamlit.
fields = """
    <p>Biểu mẫu đang được xây dựng.</p>
    <div class="sg-fields">
        <label>Quận, huyện<select disabled><option>Chọn khu vực</option></select></label>
        <label>Loại bất động sản<select disabled><option>Chọn loại</option></select></label>
        <label class="wide">Diện tích (m²)<input disabled placeholder="Lớn hơn 0"></label>
        <label>Phòng ngủ<input disabled placeholder="Số phòng"></label>
        <label>Phòng tắm<input disabled placeholder="Số phòng"></label>
        <label class="wide">Mô hình dự đoán<select disabled>
            <option>Chờ kết quả kiểm thử</option>
        </select></label>
    </div>
    <button disabled>Dự đoán giá →</button>
"""
result = """
    <strong>— tỷ đồng</strong>
    <div class="sg-line">Đơn giá <b>— triệu đồng/m²</b></div>
    <div class="sg-line">Mô hình <b>—</b></div>
    <p>Kết quả chỉ mang tính tham khảo.</p>
"""
row(card("Thông tin bất động sản", fields), card("Giá dự đoán", result, dark=True))
note("Chức năng dự đoán cần dữ liệu và mô hình đã huấn luyện. Hiện chưa thể nhập thông tin hoặc tính giá.")

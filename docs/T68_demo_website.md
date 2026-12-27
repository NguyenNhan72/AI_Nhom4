# T68 — Kịch bản trình diễn Nhà Sài Gòn

**Người trình bày:** Châu Thành Phát (Q1Patrick) · **Thời lượng:** 4 phút 20 giây · **Trạng thái:** Kịch bản và danh sách cảnh đã chuẩn bị. Chưa quay video.

## Chuẩn bị

Tại thư mục gốc, mở PowerShell và chạy lệnh sau. Khi trình duyệt mở, chọn Tổng quan. Để chế độ hiển thị 100% và tắt thông báo cá nhân trước khi quay.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

Mở [website cục bộ](http://127.0.0.1:8501). Dừng máy chủ bằng Ctrl+C trong terminal đã khởi chạy khi kết thúc.

### Căn hộ dùng xuyên suốt buổi demo

| Trường | Chọn hoặc nhập |
|---|---|
| Loại bất động sản | Căn hộ chung cư |
| Quận, huyện | Quận 7 |
| Diện tích | 70 m² |
| Số phòng ngủ | 2 |
| Mặt tiền/hẻm | Đường chính |
| Pháp lý | Có sổ |
| Chiều rộng | Trường được ẩn, ứng dụng gửi 0 |

Kết quả đối chiếu với ba mô hình đã lưu trong phiên bản `6a9fa0e`. Chọn đúng mặt tiền và pháp lý vì mặc định là “Không rõ”. Sau mỗi lần đổi mô hình, bấm **Dự đoán giá** để lấy kết quả mới.

| Mô hình | Giá rao ước tính (tỷ đồng) | Đơn giá (triệu đồng/m²) |
|---|---:|---:|
| Polynomial Regression | 4,51 | 64,4 |
| Linear Regression | 4,94 | 70,5 |
| Decision Tree | 4,23 | 60,5 |

Trong tập huấn luyện có 409 căn hộ cùng khu vực và diện tích từ 56 đến 84 m². Giá trung vị là 4,5 tỷ đồng. Nửa giữa của nhóm này nằm trong khoảng 3,3–6,0 tỷ đồng. Đây là số liệu tham khảo độc lập với giá do mô hình trả về. Nếu phiên bản mô hình thay đổi, kiểm tra lại bằng `.\.venv\Scripts\python.exe -B -X utf8 -m src.predict` và đọc kết quả đang hiển thị.

## Kịch bản 4 phút 20 giây

| Thời gian | Thao tác và kết quả cần thấy | Lời nói gợi ý |
|---|---|---|
| 0:00–0:35 | **Tổng quan**. Chỉ vào bốn thẻ số liệu, cuộn đến bản đồ và rê chuột vào Quận 1 | “Một căn hộ 70 mét vuông ở Quận 7 có thể được rao bán với giá bao nhiêu? Trước khi thử, em xin giới thiệu dữ liệu. Nhóm giữ lại 18.632 tin sau làm sạch và dùng bảy đặc trưng. Bản đồ biểu diễn trung vị đơn giá trên tập huấn luyện.” |
| 0:35–1:20 | **Phân tích dữ liệu**. Chọn Quận 5, để tất cả loại. Cuộn tới bảng, chọn Trang sau. Có 73 tin, trang thứ hai có 23 tin. Chọn thêm Đất, còn một tin, rồi Xóa lọc | “Khi chuyển trang, bảng thay đổi nhưng thống kê vẫn tính trên đủ 73 tin. Nếu chỉ giữ đất, mẫu còn quá ít để tính tương quan. Dấu gạch ngang giúp phân biệt trường hợp này với hệ số bằng 0.” |
| 1:20–1:55 | **So sánh mô hình**. Chỉ hai cột RMSE, R² và cột sai số trung vị | “Ba mô hình được chấm trên cùng 3.727 tin. Polynomial bậc hai có RMSE thấp nhất, 26,57 tỷ đồng, và R² cao nhất, 0,533. Decision Tree lại có sai số trung vị thấp nhất. Một số sai số rất lớn làm RMSE tăng mạnh.” |
| 1:55–2:20 | Trở về **Tổng quan**, bấm **Dự đoán giá**. Chọn Quận 7, nhập 0 m² rồi bấm dự đoán | “Hệ thống dừng trước bước gọi mô hình nếu diện tích không hợp lệ. Khi chọn chung cư, giao diện tự ẩn chiều rộng. Nếu chọn đất thì trường phòng ngủ sẽ được ẩn.” |
| 2:20–3:10 | Nhập đủ thông tin căn hộ ở trên. Chạy Polynomial, Linear, Decision Tree. Chỉ vào giá, đơn giá và các tin tương tự | “Với cùng một căn hộ, ba thuật toán cho ba mức ước tính khác nhau. Polynomial cho khoảng 4,51 tỷ đồng. Bên dưới có 409 tin tương tự với giá trung vị 4,5 tỷ. Mức gần nhau ở ví dụ này chưa đủ để kết luận mô hình luôn chính xác.” |
| 3:10–3:35 | Giữ Decision Tree, đổi diện tích thành 15000 rồi bấm dự đoán. Chỉ cảnh báo và nhập lại 70 | “15.000 mét vuông là số dương, nhưng vượt mức tối đa 10.000 mét vuông đã thấy khi huấn luyện. Giá dự đoán lúc này có thể sai nhiều.” |
| 3:35–4:05 | **Yếu tố ảnh hưởng**. Chỉ biểu đồ Top 5, bảng hoán vị và khu vực tham chiếu Quận 7 | “Cây quyết định dựa nhiều nhất vào diện tích và khu vực. Khi xáo trộn các cột này, sai số cũng tăng rõ. Điều đó phản ánh cách mô hình sử dụng dữ liệu. Ta chưa thể suy ra nguyên nhân làm giá thay đổi.” |
| 4:05–4:20 | Quay về **Tổng quan**, kết thúc ở tên Nhà Sài Gòn | “Website hỗ trợ tham khảo giá rao tại thời điểm thu thập dữ liệu. Khi đánh giá một căn cụ thể, người dùng cần xem thêm vị trí chi tiết, nội thất và điều kiện thực tế.” |

Nếu tệp bị thiếu, trình bày thông báo lỗi và chuyển đến phần còn sử dụng được. Không dùng ảnh chụp hoặc bảng đối chiếu để giả làm kết quả dự đoán trực tiếp.

## Câu hỏi vấn đáp

1. **Vì sao trang Tổng quan có 18.632 tin nhưng trang Phân tích chỉ có 14.905?** Tổng số tin gồm 14.905 tin huấn luyện và 3.727 tin kiểm thử. Trang Phân tích chỉ dùng tập huấn luyện.
2. **Tại sao không đưa giá mỗi m² vào mô hình?** Cột này được tính từ giá cần dự đoán. Dùng nó làm đầu vào sẽ gây rò rỉ biến mục tiêu.
3. **Để trống phòng ngủ có giống nhập 0 không?** Với căn hộ, để trống nghĩa là chưa biết và pipeline có thể điền trung vị theo loại nhà. Số 0 dành cho trường không áp dụng, chẳng hạn phòng ngủ của đất.
4. **Vì sao đơn giá có thể khác khi chia lại giá trên màn hình?** Website tính đơn giá từ giá chưa làm tròn. Đổi tỷ đồng sang triệu đồng bằng cách nhân 1.000, sau đó chia diện tích.
5. **Vì sao phải dùng hai kiểu cache?** Dữ liệu bảng được trả về dưới dạng bản sao. Mô hình là đối tượng dùng chung để suy luận. Khi nội dung tệp thay đổi, khóa cache thay đổi.
6. **Tại sao RMSE cao nhưng sai số trung vị nhỏ?** RMSE bình phương từng sai số nên nhạy với vài dự đoán lệch rất xa. Trung vị mô tả điểm giữa của các sai số tuyệt đối.
7. **Phần nào do Phát thực hiện?** Khung giao diện, biểu mẫu ban đầu, bổ sung xử lý lỗi tài nguyên, phân trang, kiểm tra responsive và kiểm thử tích hợp. Nhân đã nối dữ liệu và mô hình thật trong PR #19. Xem [bảng phân công và bằng chứng](T67_thiet_ke_website.md#7-phân-định-đóng-góp).

## Danh sách cảnh cần quay

- [ ] Toàn cảnh thương hiệu, menu và bản đồ. Giữ rõ nguồn và thời điểm thu thập.
- [ ] Quận 5, trang 2, bộ lọc Đất và thao tác xóa lọc.
- [ ] Bảng so sánh, hai biểu đồ và đơn vị giá.
- [ ] Biểu mẫu báo lỗi diện tích, sau đó hiện đủ thông tin hợp lệ.
- [ ] Ba lần bấm dự đoán, mỗi lần giữ rõ tên mô hình, giá và đơn giá.
- [ ] Tin tương tự và cảnh báo ngoại suy 15.000 m².
- [ ] Top 5, bảng hoán vị, mốc Quận 7 và lưu ý về quan hệ nhân quả.
- [ ] Cảnh bổ sung ở 390 px và 768 px. Kiểm tra nhãn bảng và thao tác đóng/mở menu.
- [ ] Trở về Tổng quan. Xem lại video, kiểm tra tiếng nói, độ rõ chữ và tổng thời lượng 3–5 phút.

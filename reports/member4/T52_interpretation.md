# T52 — Diễn giải đặc trưng và đối chiếu Linear Regression

1. Diện tích có MDI 53,18% và permutation MedAE tăng 2,90 tỷ với Decision Tree. Đây là tín hiệu mô hình phụ thuộc mạnh vào diện tích, không phải khẳng định diện tích giải thích 53,18% mức giá thật.
2. Quận/huyện có MDI 30,14%, và là nhóm thứ hai theo permutation ở cả ba mô hình. Vị trí đại diện cho khác biệt về hạ tầng, tiện ích và nhiều biến chưa được đo.
3. Chiều rộng, số phòng ngủ và loại BĐS liên quan đến cấu trúc/quy mô, đồng thời có tương quan (đất có phòng ngủ 0, chung cư width 0). Importance có thể bị phân chia giữa các đặc trưng tương quan.
4. Mặt tiền và pháp lý có importance thấp hơn trong dữ liệu này; tỷ lệ thiếu/không rõ cao và dữ liệu trích theo từ khóa là một nguyên nhân có thể. Không kết luận các yếu tố này không quan trọng trong giá thực tế.

## So sánh với hệ số hồi quy tuyến tính

Linear Regression học ln(price). Ở các điều kiện đầu vào khác cố định, tỷ số giá dự báo của quận i so với Quận 7 là `exp(beta_i - beta_Quan7)`, vì các one-hot cùng đại diện một nhóm.

| Khu vực | Tỷ số giá dự báo so với Quận 7 |
|---|---:|
| Quận 1 | 2,317 |
| Quận 3 | 1,676 |
| Quận 7 | 1,000 |
| Thành phố Thủ Đức | 0,699 |
| Huyện Củ Chi | 0,107 |

Các tỷ số là quan hệ **trong mô hình** khi giữ các đặc trưng còn lại cố định; không phải tỷ lệ giá trung bình thị trường, không kiểm soát mọi yếu tố gây nhiễu và không phải tác động khi chuyển một căn nhà sang khu vực khác. Các hệ số số học trên đặc trưng đã log/chuẩn hóa không thể hiểu trực tiếp theo một m². MDI/Permutation Importance cho biết mức độ sử dụng hoặc phụ thuộc chứ không cho dấu tăng/giảm. Hệ số tuyến tính có thể cung cấp hướng quan hệ có điều kiện nhưng cũng mất ổn định khi biến tương quan.

Hạn chế thêm: nhóm hiếm (Quận 5, Quận 11, Cần Giờ) có ít mẫu train; không suy ra sai số nhóm chỉ từ cỡ mẫu. Dữ liệu là tin rao một thời điểm, thiếu nội thất, tọa độ chính xác, tuổi nhà và thông tin dự án. Không dùng các điểm importance để chỉnh cấu hình sau đánh giá test.

Nguồn `reports/feature_importance.json`, `T52_district_ratios.json`, `docs/data_contract.md`, `reports/data_report.md`. Tái lập `python -m src.member4_audit --task T52`. Chờ Member 1 duyệt phần diễn giải.

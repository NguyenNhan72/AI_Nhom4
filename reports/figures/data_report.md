# T28 – Báo cáo mô tả dữ liệu

## 1. Tổng quan dữ liệu

Bộ dữ liệu bất động sản TP.HCM năm 2025 được lấy từ `data_public.csv`, gồm 51.304 dòng và 28 cột ban đầu.

Sau quá trình làm sạch và chuẩn hóa:
- Dữ liệu còn lại: **18.632 dòng, 8 cột**.
- Gồm 22 quận/huyện và 3 loại bất động sản: Đất, Căn hộ chung cư, Nhà riêng.
- Chia dữ liệu theo tỷ lệ 80:20 với `random_state = 42`, train 14.905 dòng, test 3.727 dòng.

## 2. Tổng hợp quá trình làm sạch dữ liệu

| Bước xử lý | Số dòng còn lại | Bị loại |
|---|---|---|
| Dữ liệu file gốc ban đầu | 51.304 | 
| Lọc khu vực quận/huyện TP.HCM | 28.943 | 22.361 |
| Giữ 3 loại bất động sản đất, chung cư, nhà riêng| 26.654 |  2.289 |
| Lọc giá 0,1-1.000 tỷ và diện tích 10-10.000 m²| 26.239 | 415 |
| Loại giá sai 10 hoặc 100 lần | 23.075 | 3.164 |
| Loại giá/m² bất thường | 21.506 | 1.569 |
| Xóa tin đăng trùng theo 7 cột gốc | 19.184 | 2.322 |
| Xóa dòng trùng cả 8 cột | 18.632 | 552 |

Tổng cộng loại bỏ 32.672 dòng, tương đương khoảng 63,68% dữ liệu ban đầu.

**Kết quả:** Dữ liệu sau làm sạch còn 18.632 dòng, không trùng lặp và đáp ứng các điều kiện hợp lệ đã thiết lập.

## 3. Mô tả các cột dữ liệu

| Cột | Ý nghĩa | Kiểu dữ liệu |
|---|---|---|
| area | Diện tích bất động sản (m²) | Số |
| width | Chiều rộng (m) | Số |
| bedrooms | Số phòng ngủ | Số |
| district | Quận, huyện | Phân loại |
| property_type | Loại bất động sản | Phân loại |
| frontage | Vị trí mặt tiền/hẻm | Phân loại |
| legal_status | Tình trạng pháp lý | Phân loại |
| price | Giá bất động sản (tỷ đồng) | Số |

## 4. Thống kê mô tả dữ liệu

Thống kê trên tập train gồm 14.905 mẫu:

| Biến | Trung bình | Trung vị | Độ lệch chuẩn | Min | Max |
|---|---:|---:|---:|---:|---:|
| area (m²) | 359,95 | 100 | 940,35 | 10 | 10.000 |
| width (m) | 6,55 | 4,30 | 10,49 | 0 | 100 |
| bedrooms | 1,15 | 0 | 1,64 | 0 | 20 |
| price (tỷ đồng) | 17,38 | 6,60 | 42,95 | 0,11 | 950 |

### Dữ liệu thiếu

Trên tập train:

| Cột | Số lượng thiếu | Tỷ lệ |
|---|---:|---:|
| width | 912 | 6,1% |
| bedrooms | 1.397 | 9,4% |
| Các cột còn lại | 0 | 0% |

Giá trị thiếu của `width` và `bedrooms` được giữ lại để xử lý trong Pipeline khi huấn luyện mô hình.

Lưu ý: Giá trị 0 ở `width` và `bedrooms` được quy ước cho những trường hợp không áp dụng, không phải giá trị thiếu.

## 5. Kết quả phân tích EDA
- **Phân phối giá:** Giá bất động sản lệch phải mạnh, độ lệch 9,28; sau biến đổi log, độ lệch giảm còn 0,62. Giá trung vị là 6,6 tỷ đồng.
- **Phân phối diện tích:** Phân phối lệch phải, phần lớn bất động sản tập trung ở nhóm diện tích nhỏ; một số mẫu có diện tích rất lớn.
- **Giá theo quận/huyện:** Giá bất động sản có sự chênh lệch đáng kể giữa các khu vực và xuất hiện nhiều giá trị ngoại lệ.
- **Đơn giá theo quận/huyện:** Quận 1 cao nhất với 222 triệu đồng/m², trong khi huyện Củ Chi thấp nhất với 8 triệu đồng/m².
- **Giá theo loại bất động sản:** Ba loại hình có sự phân hóa về phân phối giá và đều xuất hiện các giá trị ngoại lệ.
- **Diện tích và giá:** Có xu hướng giá tăng theo diện tích nhưng dữ liệu phân tán khá rộng, cho thấy giá còn chịu ảnh hưởng của nhiều yếu tố khác.
- **Tương quan Spearman:** `area` tương quan thuận mạnh nhất với `price` (0,59), tiếp theo là `bedrooms` (0,57) và `width` (0,52). `area` và `width` có tương quan cao (0,83).
- **Số lượng mẫu:** Thành phố Thủ Đức có nhiều mẫu nhất (3.914), Quận 5 ít nhất (73). Theo loại bất động sản, Đất có 7.646 mẫu, Căn hộ chung cư có 5.238 mẫu và Nhà riêng có 2.021 mẫu.

## 6. Kiểm tra và quyết định xử lý ngoại lai

Sử dụng phương pháp IQR để kiểm tra giá trị ngoại lai phía trên:

| Biến | Ngưỡng trên | Số mẫu vượt ngưỡng | Tỷ lệ |
|---|---:|---:|---:|
| price | 29,66 tỷ | 1.795 | 12% |
| area | 383,75 m² | 2.236 | 15% |

**Quyết định:** Không loại bỏ ngoại lai ngay lập tức vì các bất động sản có giá hoặc diện tích lớn có thể là dữ liệu thực tế. Chỉ xem xét loại bỏ những trường hợp bất thường do lỗi dữ liệu.

## 7. Kết luận
Dữ liệu sau làm sạch còn 18.632 mẫu với 8 cột, đáp ứng các điều kiện hợp lệ đã thiết lập. Kết quả EDA cho thấy giá bất động sản có sự phân hóa theo khu vực và loại hình, phân phối lệch phải và tồn tại các giá trị ngoại lai. Diện tích, chiều rộng và số phòng ngủ đều có tương quan thuận với giá ở các mức độ khác nhau.
Các kết quả trên là cơ sở để tiếp tục tiền xử lý dữ liệu và xây dựng mô hình dự đoán giá bất động sản.
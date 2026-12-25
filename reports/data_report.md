# Báo cáo mô tả dữ liệu

Số liệu lấy từ `python -m src.clean_data` và notebook 01, 02. Quy tắc chi tiết ở `docs/data_contract.md`.

## 1. Nguồn

Ho Chi Minh City Real Estate Data 2025, Kaggle (`cnglmph/ho-chi-minh-city-real-estate-data-2025`), giấy phép CC BY-NC 4.0, thu thập ngày 30/09/2025. File gốc có 51.304 dòng, 28 cột. Đây là **giá rao bán**, không phải giá giao dịch thật.

## 2. Số dòng sau mỗi bước làm sạch

| Bước | Còn lại | Bị loại |
|---|---|---|
| Đọc file gốc | 51.304 | |
| Tách quận/huyện, loại dòng không có quận | 28.943 | 22.361 |
| Giữ đất, chung cư, nhà riêng | 26.654 | 2.289 |
| Giữ giá 0,1–1.000 tỷ và diện tích 10–10.000 m² | 26.239 | 415 |
| Loại giá sai 10 hoặc 100 lần so với giá ghi trong tin | 23.075 | 3.164 |
| Loại giá/m² bất thường | 21.506 | 1.569 |
| Xóa tin trùng | 19.184 | 2.322 |
| Xóa dòng trùng cả 8 cột sau xử lý | 18.632 | 552 |

Chia 80/20 với `random_state=42`: **14.905 dòng train, 3.727 dòng test**. Không có dòng nào giống hệt nhau ở cả hai tập.

## 3. Đặc điểm tập train

| Loại | Số tin | Giá trung vị (tỷ) | Diện tích trung vị (m²) |
|---|---|---|---|
| Đất | 7.646 | 8,2 | 150 |
| Căn hộ chung cư | 5.238 | 4,2 | 75 |
| Nhà riêng | 2.021 | 8,9 | 77 |

- Giá lệch phải mạnh: trung vị 6,6 tỷ, trung bình 17,4 tỷ, lớn nhất 950 tỷ. Sau khi lấy log, độ lệch giảm từ 9,28 xuống 0,62.
- Giá/m² trung vị cao nhất ở Quận 1 (222 triệu), thấp nhất ở Củ Chi (8 triệu).
- Tương quan Spearman với giá: diện tích 0,59; phòng ngủ 0,57; chiều rộng 0,52.
- Còn thiếu: `width` 6,1%, `bedrooms` 9,4%. Điền bằng median của cùng loại bất động sản, học từ tập train.

## 4. Giá trị ngoại lai

Quy tắc IQR sẽ loại 12% số tin theo giá và 15% theo diện tích. Phần lớn là bất động sản đắt hoặc rộng có thật nên nhóm **không loại**. Lỗi nhập liệu đã được lọc bằng quy tắc cố định ở mục 2.

## 5. Hạn chế

- Chỉ có tin ghi quận/huyện cũ; 22.361 tin không xác định được quận đã bị loại.
- Bước kiểm tra giá dựa vào giá ghi trong tin. Tin không ghi giá chỉ được lọc bằng ngưỡng giá/m², nên có thể còn sót giá sai.
- Còn 63 căn chung cư từ 400 m² trở lên với giá dưới 20 triệu/m², nhiều khả năng diện tích bị nhập sai.
- `legal_status` trích bằng từ khóa; hơn một nửa số tin là `Không rõ`.
- Dữ liệu không đều: Thành phố Thủ Đức chiếm 26% tập train, Quận 5 chỉ có 73 tin.
- Dữ liệu không có vị trí chính xác, nội thất, tuổi nhà, tên dự án. Đây đều là các yếu tố ảnh hưởng lớn đến giá.

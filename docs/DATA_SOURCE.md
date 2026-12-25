# T21 – ĐỀ XUẤT BỘ DỮ LIỆU
 
## 1. Mục tiêu 
Đề xuất bộ dữ liệu phù hợp nhất cho bài toán dự đoán giá bán bất động sản tại TP. Hồ Chí Minh.  

## 2. Tiêu chí lựa chọn
Đánh giá theo tiêu chí DOC-01 mục 5.2
Các tiêu chí bắt buộc gồm: nguồn gốc và giấy phép; đủ mẫu TP.HCM để chia train/test 80/20 và CV 5-fold; có cột giá và diện tích rõ đơn vị; có thông tin vị trí; chất lượng dữ liệu có thể xử lý. Năm thu thập dữ liệu cần được ghi nhận. Các đặc trưng bổ sung như loại bất động sản, phòng ngủ, phòng tắm, mặt tiền/hẻm và pháp lý là tiêu chí khuyến khích.

## 3. Kết quả đánh giá
**Bảng so sánh 3 dataset từ T20** 

| Tiêu chí đánh giá | Dataset 1 | Dataset 2 | Dataset 3 |
|---|---|---|---|
| Tên dataset | Real Estate in Vietnam | House Price Prediction Dataset Vietnam – 2024 | Ho Chi Minh City Real Estate Data 2025 |
| Giấy phép (License) | Apache 2.0 | CC0: Public Domain | CC BY-NC 4.0(Attribution-NonCommercial 4.0 International |
| Dùng cho học thuật | Có | Có | Có |
| Số dòng | 42.257 | 30.229 | 51.304 |
| Số cột | 6 | 12 | 28 |
| Cột địa chỉ | address | Address | Location |
| Số dòng khớp TP.HCM | 14.613 | 11.798 | 51.290 |
| Tỷ lệ thiếu (%) | 0,0% | 29,1% | 25,5% |
| Số dòng trùng lặp | 2.264 | 0 | 0 |
| Có cột giá | Có | Có | Có |
| Có cột diện tích | Có | Có | Có |
| Có thông tin quận/huyện | Có | Có | Có |
| Có loại bất động sản | Không | Không | Có |
| Có thông tin phòng ngủ | Có | Có | Có |
| Có thông tin phòng tắm | Có | Có | Có |
| Có thông tin mặt tiền/hẻm | Không | Có | Có |
| Có thông tin pháp lý | Không | Có | Không có cột riêng, chỉ nhắc trong Description |
| Thời điểm thu thập | Tháng 02/2025 (theo Kaggle) | Năm 2024 | 30/09/2025 |

## 4. Đề xuất lựa chọn
**Đề xuất Dataset 3 – Ho Chi Minh City Real Estate Data 2025.**
- Bộ dữ liệu được đề xuất: Ho Chi Minh City Real Estate Data 2025
- Đường dẫn: https://www.kaggle.com/datasets/cnglmph/ho-chi-minh-city-real-estate-data-2025
- Tên file gốc: `data_public.csv`
- Thời gian thu thập dữ liệu: 30/9/2025.
- Giấy phép: CC BY-NC 4.0 (Attribution-NonCommercial 4.0 International).

Lý do:
- Phù hợp với phạm với phạm vi đề tài: dataset có quy mô ban đầu lớn nhất 51.304 dòng và nhiều thuộc tính 28 cột.
- Có đầy đủ các trường dữ liệu quan trọng cho bài toán: Area, Location, Property Type, Width, Bedrooms, Bathrooms, Position (đường chính/trong hẻm), Price. Tình trạng pháp lý không có cột riêng, phải trích từ Description (xem `docs/data_contract.md`).
- Phù hợp với mục tiêu nghiên cứu của dự án.

## 5. Kết luận
Sau khi đánh giá các bộ dữ liệu dựa trên kết quả khảo sát T19 và kiểm tra thực tế T20, nhóm đề xuất lựa chọn **Dataset 3 – Ho Chi Minh City Real Estate Data 2025** làm nguồn dữ liệu chính thức cho các giai đoạn tiếp theo của dự án.
Việc lựa chọn này sẽ là cơ sở để tiến hành các bước xử lý dữ liệu, phân tích khám phá và xây dựng mô hình dự đoán giá bất động sản tại Thành phố Hồ Chí Minh.

## 6. Ảnh và ranh giới dùng trên web

| File | Nguồn | Giấy phép | Thay đổi |
|---|---|---|---|
| `static/hcmc_skyline.jpg` | [Ho Chi Minh City Skyline](https://commons.wikimedia.org/wiki/File:Ho_Chi_Minh_City_Skyline.jpg), tác giả Pimnl, Wikimedia Commons, chụp 25/04/2024 | CC0 | Bản rộng 1280 px |
| `assets/hcmc_districts.geojson` | [geoBoundaries VNM ADM2](https://www.geoboundaries.org/api/current/gbOpen/VNM/ADM2/) (OCHA ROAP), ranh giới năm 2020 | CC BY 3.0 IGO | Chỉ giữ TP.HCM, thêm dấu tiếng Việt, gộp Quận 2, Quận 9 và Thủ Đức thành Thành phố Thủ Đức |

Hai file này chỉ để trình bày, không dùng để huấn luyện mô hình.

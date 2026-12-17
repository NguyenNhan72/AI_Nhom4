# T19-Khảo sát nguồn dữ liệu bất động sản khu vực TPHCM
## 1. Giới thiệu
Trong dự án xây dựng hệ thống dự đoán giá bất động sản khu vực TP.HCM bằng các thuật toán Machine Learning, việc lựa chọn nguồn dữ liệu phù hợp là một bước quan trọng. Vì vậy, việc tiến hành khảo sát các bộ dữ liệu công khai trên nền tảng Kaggle được thực hiện nhằm tìm kiếm nguồn dữ liệu có thông tin về giá bất động sản, diện tích, vị trí và các đặc điểm liên quan.

## 2. Mục tiêu khảo sát
Mỗi dataset cần được khảo sát các thông tin:
- Đường dẫn nguồn Kaggle.
- Giấy phép sử dụng.
- Số lượng mẫu thuộc TP.HCM.
- Năm hoặc khoảng thời gian dữ liệu được thu thập.
- Danh sách các cột có sẵn.

## 3. Khảo sát chi tiết từng dataset
### 3.1. Real Estate in Vietnam
- Tên dataset: Real Estate in Vietnam.
- Đường dẫn: https://www.kaggle.com/datasets/andyvo1009/real-estate-in-vietnam
- Phạm vi địa lý: Toàn quốc Việt Nam.
- Giấy phép: Apache 2.0.
- Số lượng mẫu: 14613.
- Thời gian thu thập: Tháng 2 năm 2024.
- Danh sách các cột: product_id,address,price,area,bedrooms_num,bathrooms_num.
- Ghi chú: sử dụng file sale_real_estate.csv.

### 3.2. House Price Prediction Dataset Vietnam - 2024
- Tên dataset: House Price Prediction Dataset Vietnam - 2024
- Đường dẫn: https://www.kaggle.com/datasets/nguyentiennhan/vietnam-housing-dataset-2024
- Phạm vi địa lý: Toàn quốc Việt Nam.
- Giấy phép: CC0: Public Domain.
- Số mẫu TPHCM: 11797.
- Thời gian thu thập: Năm 2024.
- Danh sách các cột: Address,Area,Frontage,Access Road,House direction,Balcony direction,Floors,Bedrooms,Bathrooms,Legal status,Furniture state,Price.

### 3.3. Ho Chi Minh City Real Estate Data 2025
- Tên dataset: Ho Chi Minh City Real Estate Data 2025.
- Đường dẫn: https://www.kaggle.com/datasets/cnglmph/ho-chi-minh-city-real-estate-data-2025
- Phạm vi địa lý: TP.HCM.
- Giấy phép: CC BY-NC 4.0 (Attribution-NonCommercial 4.0 International).
- Số mẫu TPHCM: 51290.
- Thời gian dữ liệu: Năm 2025.
- Danh sách các cột: Title,Price,Area,Location,Listing ID,Last Updated,Property Type,Width,Length,Bedrooms,Bathrooms,Floors,Position,Direction,Alley Width,Road Type,Description,Latitude,Longitude,VIP Account,Avatar,Agent Role,Agent Name,Agent Listing Count,Province,Property Type Slug,Scraped At,Last Updated Date.

## 4. Kết luận khảo sát
Qua khảo sát nguồn dữ liệu trên Kaggle, ba bộ ứng viên cho bài toán dự đoán giá bất động sản TP.HCM. Các nguồn này có phạm vi và mức độ sẵn có thông tin khác nhau, trong đó một số chi tiết như giấy phép sử dụng, số lượng mẫu TP.HCM thực tế, thời gian thu thập và danh sách cột chi tiết cần được kiểm tra trực tiếp trên tệp dữ liệu và mô tả nguồn trước khi kết luận. Ở bước tiếp theo, dữ liệu thực tế sẽ được tải và rà soát để chọn ra bộ dữ liệu phù hợp nhất cho bài toán dự đoán giá bất động sản khu vực TP.HCM.
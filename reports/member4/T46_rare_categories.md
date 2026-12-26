# T46 — Phân tích nhóm dữ liệu hiếm (Rare Categories)

**Phụ trách:** Member 4 — Machine Learning Development 2  
**Nguồn:** `data/processed/train.csv` tại nhánh `dev`, commit [60e04f8](https://github.com/NguyenNhan72/AI_Nhom4/tree/60e04f874d551c54147c3698f2eafe2514df1a57).  
**Phối hợp:** Member 2. **Trạng thái:** Đã phân tích; đề xuất chờ Member 2 xác nhận.

## 1. Mục tiêu và phương pháp

Đánh giá mức đại diện của từng quận/huyện và từng loại bất động sản trên tập huấn luyện sau làm sạch. Chỉ dùng tập train (14.905 dòng), không dùng tập test để quyết định cách tiền xử lý. Dùng ngưỡng minh họa trong DOC-02: một nhóm là hiếm nếu tỷ lệ nhỏ hơn 1% tổng mẫu train, tương ứng tối đa 149 mẫu. 

Công thức: tỷ lệ (%) = (số dòng thuộc nhóm / tổng số dòng train) × 100.

## 2. Kết quả theo quận/huyện

| STT | Quận/huyện | Số mẫu | Tỷ lệ | Nhóm hiếm (<1%) |
|---:|---|---:|---:|---|
| 1 | Thành phố Thủ Đức | 3.914 | 26,26% | Không |
| 2 | Quận 7 | 1.711 | 11,48% | Không |
| 3 | Quận 12 | 1.134 | 7,61% | Không |
| 4 | Huyện Củ Chi | 1.054 | 7,07% | Không |
| 5 | Huyện Bình Chánh | 894 | 6,00% | Không |
| 6 | Quận Bình Thạnh | 884 | 5,93% | Không |
| 7 | Quận Bình Tân | 785 | 5,27% | Không |
| 8 | Quận Tân Phú | 654 | 4,39% | Không |
| 9 | Huyện Nhà Bè | 652 | 4,37% | Không |
| 10 | Huyện Hóc Môn | 515 | 3,46% | Không |
| 11 | Quận 1 | 447 | 3,00% | Không |
| 12 | Quận Gò Vấp | 425 | 2,85% | Không |
| 13 | Quận Tân Bình | 355 | 2,38% | Không |
| 14 | Quận 8 | 231 | 1,55% | Không |
| 15 | Quận 4 | 224 | 1,50% | Không |
| 16 | Quận 10 | 180 | 1,21% | Không |
| 17 | Quận 3 | 180 | 1,21% | Không |
| 18 | Quận 6 | 175 | 1,17% | Không |
| 19 | Quận Phú Nhuận | 171 | 1,15% | Không |
| 20 | Huyện Cần Giờ | 131 | 0,88% | Hiếm |
| 21 | Quận 11 | 116 | 0,78% | Hiếm |
| 22 | Quận 5 | 73 | 0,49% | Hiếm |

Tổng: **14.905 mẫu, 22 nhóm**. Ba nhóm dưới 1% là Huyện Cần Giờ (131), Quận 11 (116), Quận 5 (73): tổng 320 mẫu, 2,15% tập train. Thành phố Thủ Đức chiếm 26,26%, cao hơn rõ rệt so với các nhóm khác. Tỷ lệ được làm tròn đến hai chữ số thập phân.

## 3. Kết quả theo loại bất động sản

| STT | Loại bất động sản | Số mẫu | Tỷ lệ | Nhóm hiếm (<1%) |
|---:|---|---:|---:|---|
| 1 | Đất | 7.646 | 51,30% | Không |
| 2 | Căn hộ chung cư | 5.238 | 35,14% | Không |
| 3 | Nhà riêng | 2.021 | 13,56% | Không |

Không có loại bất động sản nào dưới 1% số mẫu train. Không có căn cứ từ ngưỡng này để gộp các loại bất động sản hiện có.

## 4. Đề xuất và lý do

- Không tự động gộp ba quận/huyện hiếm vào một nhãn “Khác” trong phiên bản hiện tại. Các khu vực có mặt bằng giá, vị trí và tiện ích khác nhau; gộp nhãn có thể làm mất thông tin và khó diễn giải kết quả trên website.
- Giữ cách OneHotEncoder(handle_unknown="ignore") hiện có. Cảnh báo/ghi chú độ tin cậy thấp hơn cho nhóm ít mẫu; ngưỡng 1% là tín hiệu cần kiểm tra, không tự chứng minh sai số cao.
- Nếu Member 2 và trưởng nhóm đồng ý khảo sát gộp nhãn, thử phương án trong pipeline chỉ fit trên mỗi fold train, dùng cùng các fold cross-validation và so với cấu hình hiện tại. Không dùng tập test đã đánh giá để lựa chọn thay đổi.
- Không thay đổi dữ liệu, mã tiền xử lý, mô hình hay kết quả test đã chốt trong task T46.

## 5. Mã tái lập (chạy từ thư mục gốc repo)

```python
import pandas as pd

train = pd.read_csv("data/processed/train.csv")
n = len(train)

for column in ["district", "property_type"]:
    counts = train[column].value_counts(dropna=False)
    result = counts.rename("count").to_frame()
    result["percent"] = 100 * result["count"] / n
    result["rare"] = result["percent"] < 1.0
    print(f"\n{column}: {n:,} mẫu")
    print(result.to_string(float_format=lambda x: f"{x:.2f}"))
```

## 6. Xác nhận phối hợp

- [ ] Member 2 kiểm tra số lượng và nhãn nhóm.
- [ ] Member 2 và trưởng nhóm xác nhận giữ nguyên hoặc áp dụng phương án gộp sau kiểm chứng bằng CV.

**Kết luận:** Tập train có ba khu vực hiếm, không có nhóm loại bất động sản hiếm theo ngưỡng 1%. Đề xuất giữ nguyên danh mục hiện tại để bảo toàn ý nghĩa vị trí, đồng thời lưu ý hạn chế đại diện dữ liệu.


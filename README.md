# Dự đoán giá bất động sản TP.HCM bằng Machine Learning

Đồ án môn Trí tuệ nhân tạo, Nhóm 4.

Hệ thống ước tính **giá rao bán** của một bất động sản từ diện tích, khu vực, loại nhà và các đặc điểm khác. Nhóm huấn luyện, so sánh ba mô hình hồi quy và đưa kết quả lên một trang web Streamlit.

![Trang Tổng quan](docs/web_tong_quan.jpg)

## 1. Mục tiêu

- Xây dựng quy trình xử lý dữ liệu tin rao thật, chạy lại được từ đầu.
- So sánh công bằng Linear Regression, Polynomial Regression và Decision Tree trên cùng một tập kiểm thử.
- Giải thích yếu tố nào ảnh hưởng nhiều nhất đến giá dự đoán.
- Cho người dùng nhập thông tin và xem giá dự đoán, kèm cảnh báo khi kết quả kém tin cậy.

## 2. Công nghệ

Python (đã kiểm tra với bản 3.14), pandas, NumPy, scikit-learn 1.8.0, Matplotlib, Seaborn, Altair, Streamlit.

scikit-learn được ghim phiên bản vì file mô hình `.pkl` cần đúng phiên bản đã lưu.

## 3. Cài đặt và chạy web

```
git clone https://github.com/NguyenNhan72/AI_Nhom4.git
cd AI_Nhom4
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m streamlit run app.py
```

Trên macOS và Linux, thay dòng thứ tư bằng `source .venv/bin/activate`. Dữ liệu đã xử lý và mô hình có sẵn trong repo nên chạy được web ngay.

Web có 5 trang:

| Trang | Nội dung |
|---|---|
| Tổng quan | Giới thiệu bài toán, phân bố giá, bản đồ giá mỗi m² |
| Phân tích dữ liệu | Thống kê, giá theo khu vực, diện tích và giá, tương quan, bảng dữ liệu có bộ lọc |
| So sánh mô hình | RMSE, R² và nhận xét ba mô hình |
| Dự đoán giá | Nhập thông tin, chọn mô hình, xem giá, đơn giá, cảnh báo và tin tương tự |
| Yếu tố ảnh hưởng | Top 5 đặc trưng, permutation importance, chênh lệch giá giữa các khu vực |

## 4. Dữ liệu

[Ho Chi Minh City Real Estate Data 2025](https://www.kaggle.com/datasets/cnglmph/ho-chi-minh-city-real-estate-data-2025) trên Kaggle, giấy phép CC BY-NC 4.0, thu thập ngày 30/09/2025, 51.304 tin. Lý do chọn nằm ở [docs/DATA_SOURCE.md](docs/DATA_SOURCE.md).

File gốc có số điện thoại người đăng nên **không đưa lên GitHub**.

| Đặc trưng | Ý nghĩa |
|---|---|
| `area` | Diện tích (m²) |
| `width` | Chiều rộng (m), chung cư ghi 0 |
| `bedrooms` | Số phòng ngủ, đất ghi 0 |
| `district` | Quận, huyện (22 khu vực) |
| `property_type` | Căn hộ chung cư, nhà riêng, đất |
| `frontage` | Đường chính, trong hẻm, không rõ |
| `legal_status` | Có sổ, chưa có sổ riêng, không rõ |
| `price` | Giá rao bán (tỷ đồng), là giá trị cần dự đoán |

Không dùng số phòng tắm vì cột này thiếu 79% trong file gốc. Quy tắc cho từng cột nằm ở [Data Contract](docs/data_contract.md).

## 5. Xử lý dữ liệu

1. **Làm sạch bằng quy tắc cố định:** tách quận/huyện, giữ ba loại nhà, loại giá và diện tích sai, xóa tin trùng. Từ 51.304 còn **18.632 tin**.
2. **Chia 80/20** với `random_state=42`: 14.905 tin huấn luyện, 3.727 tin kiểm thử.
3. **Tiền xử lý trong Pipeline:** điền ô thiếu bằng trung vị của cùng loại nhà, lấy log và chuẩn hóa cột số, one-hot cột phân loại.

Các tham số ở bước 3 chỉ học từ tập huấn luyện, nên không rò rỉ dữ liệu. Đơn giá mỗi m² chỉ dùng để mô tả, không làm đầu vào của mô hình. Số dòng sau từng bước nằm ở [reports/data_report.md](reports/data_report.md).

## 6. Ba mô hình

Cả ba học trên log(giá) vì giá lệch rất mạnh, rồi đổi ngược về tỷ đồng khi dự đoán.

| Mô hình | Nguyên lý | Ưu điểm | Hạn chế |
|---|---|---|---|
| Linear Regression | Tổng có trọng số của các đặc trưng | Đơn giản, đọc được hệ số | Không tự học quan hệ cong và tương tác |
| Polynomial Regression (bậc 2) | Thêm bình phương và tích của các đặc trưng | Mô tả được quan hệ phi tuyến | Dễ đoán phi lý ngoài phạm vi dữ liệu |
| Decision Tree | Chia dữ liệu bằng chuỗi câu hỏi có/không | Tự học tương tác, dễ giải thích | Dự đoán theo bậc thang, dễ overfitting |

Lý thuyết chi tiết: [Linear và Polynomial](docs/theory_linear_poly.md), [Decision Tree](docs/theory_decision_tree.md).

## 7. Phương pháp đánh giá

- Bậc đa thức và tham số của cây được chọn bằng cross-validation 5 fold **trên tập huấn luyện**.
- Tập kiểm thử chỉ dùng để chấm điểm sau khi đã chốt cấu hình.
- **RMSE** (tỷ đồng): càng thấp càng tốt, bị kéo lên mạnh bởi vài sai số rất lớn.
- **R²**: phần biến thiên của giá mà mô hình giải thích được, càng gần 1 càng tốt.
- **Sai số trung vị**: một nửa số tin bị lệch ít hơn mức này.

## 8. Kết quả trên tập kiểm thử

| Mô hình | RMSE (tỷ đồng) | R² | Sai số trung vị (tỷ đồng) |
|---|---|---|---|
| Luôn đoán giá trung bình | 38,90 | 0,000 | 12,53 |
| Linear Regression | 28,35 | 0,469 | 1,90 |
| **Polynomial Regression (bậc 2)** | **26,57** | **0,533** | 1,78 |
| Decision Tree | 28,84 | 0,450 | **1,70** |

![So sánh mô hình](reports/figures/model_comparison.png)

- **Polynomial Regression tốt nhất** theo RMSE và R². Decision Tree có sai số trung vị thấp nhất.
- RMSE cao hơn sai số trung vị nhiều vì một số ít bất động sản rất đắt bị đoán lệch lớn.
- Bậc 3 bị loại: RMSE trên tập huấn luyện giảm nhưng RMSE cross-validation tăng vọt, là dấu hiệu overfitting.

**Yếu tố ảnh hưởng:** diện tích đứng đầu và quận/huyện đứng thứ hai ở cả ba mô hình. Mặt tiền/hẻm và pháp lý gần như không ảnh hưởng, nhiều khả năng vì nhiều tin không ghi rõ. Mức quan trọng cho biết mô hình dựa vào đâu, không chứng minh nguyên nhân làm giá tăng.

## 9. Chạy lại từ đầu

Tải `data_public.csv` từ Kaggle, đặt vào `data/raw/` (tạo thư mục nếu chưa có), rồi chạy lần lượt:

```
python -m src.clean_data      # data/processed/train.csv, test.csv
python -m src.visualize       # biểu đồ EDA trong reports/figures/
python -m src.train           # models/*.pkl, reports/cv_results.json (vài phút)
python -m src.evaluate        # reports/metrics.json
python -m src.importance      # reports/feature_importance.json
python -m src.predict         # dự đoán thử một căn hộ
python -m unittest discover -s tests
```

Muốn mở notebook thì cài thêm `pip install notebook`.

## 10. Cấu trúc thư mục

```
app.py                  Khung web và menu
pages/                  5 trang web
ui_t57.py               Thành phần giao diện và biểu đồ dùng chung
web_resources.py        Đọc dữ liệu và mô hình cho web, báo lỗi khi thiếu file
prediction_form.py      Kiểm tra thông tin người dùng nhập
src/                    Làm sạch, tiền xử lý, huấn luyện, đánh giá, dự đoán
notebooks/              01 đến 04: khám phá, tiền xử lý, thực nghiệm, độ quan trọng
data/processed/         Tập huấn luyện và kiểm thử
models/                 Ba mô hình đã huấn luyện và metadata
reports/                Kết quả và biểu đồ
docs/                   Nguồn dữ liệu, Data Contract, lý thuyết
tests/                  Kiểm thử tự động
assets/, static/        Giao diện, bản đồ và ảnh
```

## 11. Hạn chế

- Dữ liệu là giá rao bán, không phải giá giao dịch thật, và chỉ thu thập tại một thời điểm.
- 22.361 tin không ghi quận/huyện cũ đã bị loại.
- Thiếu vị trí chính xác, tuổi nhà, nội thất, tên dự án, đều là những yếu tố lớn của giá.
- Mô hình kém chính xác với bất động sản rất đắt, và với khu vực có ít tin.
- Pháp lý được trích bằng từ khóa trong mô tả, hơn một nửa số tin là "Không rõ".

## 12. Hướng phát triển

- Bổ sung vị trí chính xác và khoảng cách tới trung tâm, metro, trường học.
- Thử Random Forest hoặc Gradient Boosting và so với ba mô hình hiện tại.
- Xây mô hình riêng cho từng loại nhà.
- Thu thập dữ liệu theo thời gian để theo dõi biến động giá.

## 13. Nguồn sử dụng

- Dữ liệu: Kaggle, CC BY-NC 4.0, chỉ dùng cho học tập.
- Ảnh TP.HCM: Pimnl, Wikimedia Commons, CC0.
- Ranh giới quận, huyện: geoBoundaries, OCHA ROAP, CC BY 3.0 IGO.

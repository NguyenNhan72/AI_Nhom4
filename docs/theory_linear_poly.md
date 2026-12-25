# Lý thuyết Linear Regression và Polynomial Regression

Bản đầu do Lạc viết (T33), đã chỉnh định dạng và cập nhật theo mô hình thực tế trong `src/train.py`.

## 1. Bài toán hồi quy

Hồi quy (regression) là bài toán học có giám sát, trong đó mô hình dự đoán một **số liên tục**. Ở đây:

- Đầu vào X: diện tích, chiều rộng, số phòng ngủ, quận/huyện, loại nhà, mặt tiền/hẻm, pháp lý.
- Đầu ra y: giá bất động sản (tỷ đồng).

Mô hình học từ tập train và được đánh giá trên tập test chưa từng thấy.

## 2. Linear Regression

### 2.1. Ý tưởng

Giả định đầu ra là tổng có trọng số của các đặc trưng:

```
y_hat = w0 + w1*x1 + w2*x2 + ... + wn*xn
```

`w1..wn` là hệ số của từng đặc trưng, `w0` là hệ số chặn. Với một đặc trưng, đây là một đường thẳng đi qua đám mây điểm.

### 2.2. Tìm hệ số bằng OLS

Phương pháp bình phương tối thiểu (Ordinary Least Squares) chọn các hệ số để tổng bình phương sai số nhỏ nhất:

```
minimize  Σ (y - y_hat)²
```

Bình phương để sai số âm và dương không triệt tiêu nhau, và để sai số lớn bị phạt nặng hơn.

### 2.3. Vì sao dùng log

Giá nhà không tăng kiểu cộng ("thêm 1 m² thì thêm đúng x tỷ ở mọi nơi") mà gần với kiểu nhân ("ở Quận 1 đắt gấp vài lần"). Nhóm cho mô hình học trên log:

```
log(giá) = w0 + w1*log(1 + diện tích) + ... + w_quận + w_loại nhà
```

Phép cộng trên log chính là phép nhân trên giá. Khi dự đoán, `TransformedTargetRegressor` tự lấy exp để trả về tỷ đồng. Dùng `log(1 + x)` cho đầu vào vì chiều rộng và số phòng có thể bằng 0.

Lưu ý: exp của trung bình log gần với **trung vị** hơn là trung bình của giá, nên mô hình có xu hướng đoán thấp ở nhóm nhà rất đắt.

### 2.4. Đọc hệ số

- **Đặc trưng số** (đã chuẩn hóa): hệ số là mức thay đổi của log(giá) khi đặc trưng tăng 1 độ lệch chuẩn, các yếu tố khác giữ nguyên.
- **Đặc trưng one-hot:** nhóm giữ đủ mọi cột, không bỏ cột nào làm mốc, nên một hệ số đứng riêng không có nghĩa "so với nhóm tham chiếu". Chỉ **hiệu giữa hai hệ số** mới có nghĩa: `exp(w_QuậnA - w_QuậnB)` là số lần giá quận A so với quận B, khi các yếu tố khác như nhau.
- **Đa cộng tuyến:** diện tích và chiều rộng tương quan mạnh, nên hệ số của chúng chia nhau cùng một thông tin và khó đọc riêng.
- Hệ số cho biết **mối liên hệ**, không chứng minh quan hệ nhân quả.

### 2.5. Ưu điểm và hạn chế

- **Ưu điểm:** đơn giản, nhanh, dễ giải thích, là mốc so sánh tốt.
- **Hạn chế:** mỗi đặc trưng chỉ có một mức ảnh hưởng chung. Ví dụ thêm 1% diện tích thì giá tăng cùng một tỷ lệ ở Quận 1 và Củ Chi.

## 3. Polynomial Regression

### 3.1. Ý tưởng

Tạo thêm đặc trưng bậc cao và tích chéo, rồi vẫn giải bằng Linear Regression. Với x1, x2 và bậc 2, `PolynomialFeatures` sinh ra:

```
x1, x2, x1², x1*x2, x2²
```

- `x1²` cho phép quan hệ cong.
- `x1*x2` là **tương tác**: ảnh hưởng của x1 phụ thuộc vào x2. Ví dụ `diện tích × Quận 1` cho phép Quận 1 có mức tăng giá theo diện tích riêng.

Mô hình vẫn gọi là "tuyến tính" vì tuyến tính theo các hệ số w.

### 3.2. Áp dụng trong đề tài

Nhóm sinh đa thức cho các cột số, quận và loại nhà; mặt tiền và pháp lý chỉ cộng thẳng vào. Kết quả CV cho thấy phần có ích là tương tác với quận: nếu chỉ sinh đa thức cho cột số thì gần như không hơn Linear Regression.

### 3.3. Chọn bậc và overfitting

Số cột tăng rất nhanh theo bậc: 28 cột thành 434 cột ở bậc 2 và 4.494 cột ở bậc 3, trong khi tập train chỉ có 14.905 dòng. Khi có quá nhiều hệ số, mô hình học cả nhiễu của tập train: đó là **overfitting**.

- **Dấu hiệu:** RMSE trên train giảm nhưng RMSE trên CV tăng.
- **Ngoại suy:** đa thức bậc cao có thể cho giá phi lý với bất động sản hiếm gặp, và phép exp làm sai số phóng to thêm.
- **Cách xử lý:** chọn bậc theo CV trên tập train, không theo điểm test.

Bảng số liệu nằm ở `notebooks/03_model_experiment.ipynb`.

## 4. Hai chỉ số đánh giá

- **RMSE** = căn bậc hai của trung bình **bình phương** sai số, đơn vị tỷ đồng, càng nhỏ càng tốt. RMSE không phải là "sai số trung bình" (đó là MAE). Vì bình phương, vài căn nhà hàng trăm tỷ bị đoán lệch cũng đủ làm RMSE tăng mạnh.
- **R²** = phần biến thiên của giá mà mô hình giải thích được. R² = 1 là hoàn hảo, R² = 0 là chỉ bằng việc luôn đoán giá trung bình, R² âm là còn kém hơn thế.

## 5. Vì sao dùng Pipeline

`Pipeline` ghép tiền xử lý và mô hình thành một khối. Khi gọi `fit()`, median, trung bình và danh mục quận chỉ được học từ dữ liệu đưa vào fit. Trong cross-validation, mỗi fold cũng tự học lại các tham số này, nên phần kiểm tra không bị rò rỉ.

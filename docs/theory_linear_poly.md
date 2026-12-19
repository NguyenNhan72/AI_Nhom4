\# Lý thuyết Linear \& Polynomial Regression



\## 1. Bài toán hồi quy



Hồi quy (Regression) là bài toán học có giám sát, trong đó mô hình dự đoán một giá trị số liên tục.

Trong đề tài này:



\- Đầu vào (x): các đặc điểm của bất động sản như diện tích, quận/huyện, loại BĐS, số phòng.

\- Đầu ra (y): giá bất động sản, tính bằng tỷ đồng.



Vì giá là số liên tục chứ không phải nhãn (ví dụ "rẻ" hoặc "đắt"), nên đây là bài toán hồi quy.

Mô hình học từ tập train và được đánh giá trên tập test chưa từng thấy, để biết nó dự đoán tốt đến đâu trên dữ liệu mới.



\## 2. Linear Regression (Hồi quy tuyến tính)



\### 2.1. Ý tưởng



Giả định giá là tổ hợp tuyến tính của các đặc trưng:



&#x20;   y\_hat = w0 + w1\*x1 + w2\*x2 + ... + wn\*xn



Trong đó:

\- y\_hat là giá dự đoán.

\- x1, x2, ..., xn là các đặc trưng (diện tích, quận, ...).

\- w1, ..., wn là hệ số (trọng số) của từng đặc trưng; w0 là hệ số chặn (bias).



Với một đặc trưng, đây là việc vẽ một đường thẳng đi qua các điểm (diện tích, giá).



\### 2.2. Hàm mục tiêu và OLS



Với mỗi mẫu, sai số là (y - y\_hat), tức giá thật trừ giá dự đoán.

Phương pháp bình phương tối thiểu (OLS - Ordinary Least Squares) chọn các hệ số w sao cho

tổng bình phương sai số nhỏ nhất:



&#x20;   minimize  Σ (y - y\_hat)^2



Dùng bình phương vì hai lý do: sai số âm và dương không triệt tiêu nhau,

và sai số lớn bị phạt nặng hơn sai số nhỏ.



\### 2.3. Ý nghĩa của hệ số



\- Với đặc trưng số đã chuẩn hóa (StandardScaler): wi là mức thay đổi của giá khi xi tăng

&#x20; 1 độ lệch chuẩn, giữ nguyên các yếu tố khác. Dấu dương nghĩa là đặc trưng làm giá tăng,

&#x20; dấu âm nghĩa là làm giá giảm. Độ lớn |wi| cho biết mức ảnh hưởng.

\- Với đặc trưng one-hot (ví dụ quận): wi là chênh lệch giá so với nhóm tham chiếu.

\- Lưu ý: nếu các đặc trưng tương quan mạnh với nhau (đa cộng tuyến), hệ số khó diễn giải.



\### 2.4. Ưu điểm và hạn chế



\- Ưu điểm: đơn giản, chạy nhanh, dễ giải thích, là baseline tốt để so sánh với mô hình khác.

\- Hạn chế: không bắt được quan hệ cong hoặc tương tác giữa các đặc trưng; nhạy với outlier.



\## 3. Polynomial Regression (Hồi quy đa thức)



\### 3.1. Ý tưởng



Polynomial Regression mở rộng Linear Regression bằng cách thêm các đặc trưng bậc cao

và tích chéo, rồi vẫn giải bằng hồi quy tuyến tính trên các đặc trưng mới.

Nhờ vậy mô hình biểu diễn được quan hệ cong, ví dụ giá không tăng đều theo diện tích.



\### 3.2. PolynomialFeatures



Với hai đặc trưng x1, x2 và degree = 2, PolynomialFeatures sinh ra:



&#x20;   x1, x2, x1^2, x1\*x2, x2^2



Số cột tăng rất nhanh khi tăng degree hoặc số đặc trưng. Vì vậy trong đề tài này chỉ áp dụng

PolynomialFeatures cho các đặc trưng số (như diện tích), không áp dụng cho cột one-hot,

để tránh số cột tăng quá lớn.



\### 3.3. Chọn degree



Đề tài thử degree 2 và 3. Degree được chọn theo điểm cross-validation (CV) trên tập train,

không chọn theo điểm test, để tập test vẫn độc lập.



\## 4. Overfitting



Overfitting là hiện tượng mô hình học quá khớp dữ liệu train (kể cả nhiễu) nên dự đoán kém trên dữ liệu mới.



\- Degree càng cao thì điểm trên train càng tốt, nhưng điểm CV có thể kém đi.

\- Dấu hiệu nhận biết: khoảng cách lớn giữa train RMSE và CV RMSE.

\- Polynomial còn dễ cho giá phi thực tế khi dự đoán ngoài phạm vi dữ liệu train (ngoại suy).

\- Cách xử lý: chọn degree theo CV, không dùng degree quá cao.



\## 5. Triển khai bằng scikit-learn



Các thành phần chính:



\- `LinearRegression`: mô hình hồi quy tuyến tính (giải bằng OLS).

\- `PolynomialFeatures(degree=d)`: sinh đặc trưng đa thức.

\- `Pipeline`: ghép các bước (tiền xử lý, đặc trưng đa thức, mô hình) thành một khối.

&#x20; Khi gọi `fit()` chỉ học trên train, nên tránh rò rỉ dữ liệu từ tập test.

\- `KFold` và `cross\_val\_score`: chạy cross-validation 5-fold trên tập train

&#x20; (shuffle=True, random\_state=42).

\- `joblib.dump`: lưu toàn bộ Pipeline thành file .pkl để website dùng lại.



Mô hình Linear Regression trong đề tài có dạng:



&#x20;   Pipeline(\[preprocessor, LinearRegression()])



Mô hình Polynomial Regression có thêm bước PolynomialFeatures cho cột số, đứng trước LinearRegression.



Để đánh giá, dùng hai chỉ số:

\- RMSE: sai số trung bình cùng đơn vị với giá (tỷ đồng); càng nhỏ càng tốt.

\- R²: tỷ lệ biến thiên của giá được mô hình giải thích; R² = 0 nghĩa là không hơn dự đoán bằng giá trung bình.


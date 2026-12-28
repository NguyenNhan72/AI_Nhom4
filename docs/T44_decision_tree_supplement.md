# T44 — Decision Tree Regressor: nguyên lý và thiết kế thí nghiệm

Tài liệu bổ sung cho `docs/theory_decision_tree.md`, giữ nguyên tài liệu chung của nhóm. Áp dụng vào bài toán giá rao bán bất động sản TP.HCM. Nguồn triển khai: `src/train.py`, `src/preprocessing.py`, `src/evaluate.py`, `src/importance.py`.

## 1. Cây hồi quy và tiêu chí chia

Decision Tree Regressor học một chuỗi câu hỏi nhị phân trên các đặc trưng. Với tập mẫu S tại nút, gọi z là biến mục tiêu mà cây thực sự học. Cây dùng trung bình z̄ của các mẫu trong nút làm dự đoán. Độ không thuần nhất theo tiêu chí squared_error là:

`I(S) = (1/|S|) × Σ(z_i − z̄)^2`.

Một phép chia tại đặc trưng j với ngưỡng t tạo nút trái L (x_j ≤ t) và nút phải R (x_j > t). Cây tối đa hóa mức giảm độ không thuần nhất:

`ΔI = I(S) − (|L|/|S|)I(L) − (|R|/|S|)I(R)`.

Cây chọn greedy split tại từng nút; không bảo đảm tìm được cấu trúc tối ưu toàn cục. Ví dụ minh họa trên mục tiêu tuyến tính (chưa lấy log), bốn căn giá 2, 3, 10, 11 tỷ có MSE 16,25. Phép chia {2,3} và {10,11} tạo hai nhóm MSE 0,25; mức giảm 16,0. Ví dụ chỉ minh họa phép tính, không phải dữ liệu thực nghiệm của nhóm.

## 2. Pipeline thực tế của nhóm

- Dữ liệu đầu vào gồm `area`, `width`, `bedrooms`, `district`, `property_type`, `frontage`, `legal_status`. `price` là mục tiêu, đơn vị tỷ đồng; tuyệt đối không dùng price/m² làm đầu vào vì phụ thuộc giá.
- `TypeMedianImputer` điền ô thiếu width/bedrooms theo loại bất động sản, học từ phần train của từng fold. Các đặc trưng số lấy log(1+x) rồi chuẩn hóa; các cột phân loại one-hot với `handle_unknown="ignore"`.
- Pipeline gồm toàn bộ preprocessor và DecisionTreeRegressor. `TransformedTargetRegressor` học z = ln(price), với price > 0. Khi dự đoán, lấy exp(ẑ) để trở về tỷ đồng. Vì vậy lá cây trả về trung bình log giá, và giá dự đoán là trung bình nhân (geometric mean) của giá các mẫu trong lá, không phải trung bình cộng giá gốc.
- Cây không yêu cầu chuẩn hóa để tìm split theo thứ tự, nhưng nhóm dùng pipeline thống nhất cho cả ba mô hình. Ngưỡng số ở hình cây là giá trị đã biến đổi, không phải m² hay mét nguyên gốc.

## 3. Kiểm soát độ phức tạp

| Tham số | Vai trò | Nếu tăng |
|---|---|---|
| max_depth | Giới hạn số lần chia trên một đường từ gốc | Có thể tăng khả năng học chi tiết và overfit |
| min_samples_split | Số mẫu tối thiểu để cân nhắc chia nút | Hạn chế chia nút có ít mẫu |
| min_samples_leaf | Số mẫu tối thiểu ở mỗi lá | Dự đoán ổn định hơn nhưng có thể underfit |
| random_state | Cố định yếu tố ngẫu nhiên | Tái lập thí nghiệm |

Baseline dùng max_depth=None, min_samples_split=2, min_samples_leaf=1; random_state=42. Khi train RMSE rất thấp nhưng CV RMSE cao, đây là dấu hiệu overfitting. Độ sâu quá nhỏ hoặc yêu cầu quá nhiều mẫu mỗi lá có thể gây underfitting.

## 4. GridSearchCV và đánh giá

Chỉ sử dụng `train.csv` (14.905 mẫu) cho việc chọn cấu hình. KFold có 5 fold, shuffle=True, random_state=42. Lưới: max_depth [8, 12, 16, 20, None], min_samples_split [2, 20, 50], min_samples_leaf [1, 5, 10, 20] = 60 tổ hợp, tổng 300 lần fit trong CV. Scoring `neg_root_mean_squared_error` được đổi dấu để dễ đọc RMSE; đánh giá trên giá sau exp, đơn vị tỷ đồng. Chọn RMSE CV nhỏ nhất, sau đó fit Pipeline trên toàn bộ train và lưu artifact. Tập test 3.727 mẫu chỉ đánh giá sau khi đã chọn mô hình. Giữ nguyên artifact đã chốt khi kiểm chứng lại.

Các chỉ số: RMSE = sqrt(mean((y−ŷ)^2)), phạt mạnh sai số lớn; R² = 1 − SSE/SST trên tập được đánh giá, có thể âm; MedAE = median(|y−ŷ|) bổ sung góc nhìn về mẫu phổ biến, không thay thế RMSE là tiêu chí chọn chính.

## 5. Giải thích đặc trưng

**Mean Decrease in Impurity (MDI)** cộng mức giảm impurity có trọng số theo số mẫu ở các nút dùng một đặc trưng rồi chuẩn hóa để tổng bằng 1. Cột one-hot được cộng về đặc trưng gốc. MDI phản ánh cách cây đã chia trên train, có thể thiên về biến có nhiều điểm chia và ảnh hưởng của tương quan.

**Permutation Importance** lấy sai số trên dữ liệu không xáo làm mốc, sau đó xáo một cột và đo độ tăng sai số. Nhóm xáo từng cột gốc trên tập test 20 lần, seed 42; dùng MedAE (tỷ đồng) vì xáo toàn cột có thể tạo tổ hợp không thực tế và RMSE bị vài dự đoán cực đoan chi phối. Trung bình và độ lệch chuẩn giữa các lần xáo giúp đánh giá độ ổn định. Hai phương pháp khác thang đo, không so trực tiếp độ lớn: MDI là tỷ trọng, permutation là số tỷ đồng sai số tăng thêm. Đặc trưng tương quan có thể thay thế nhau làm permutation thấp; điểm cao không chứng minh nhân quả.

## 6. Điểm cần nhớ khi bảo vệ

- Vì sao log giá? Phân phối lệch phải rất mạnh; log giảm ảnh hưởng lên hàm mục tiêu nhưng dự đoán thấp các tài sản đắt vẫn có thể xảy ra.
- Vì sao dùng CV? So cấu hình trên nhiều phần train/validation, giảm phụ thuộc một lần chia và bảo vệ tập test.
- Vì sao cây không tốt nhất theo RMSE? Cây chỉ dự đoán giá đại diện mỗi lá, có thể khó khái quát với tài sản đắt hoặc hiếm. Cần đọc RMSE cùng MedAE và giới hạn dữ liệu, không quy kết nhân quả.

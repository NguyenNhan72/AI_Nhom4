# Chương: Decision Tree Regressor và phân tích yếu tố ảnh hưởng

*Tài liệu bàn giao Member 4 (T53). Số liệu từ các artifact của nhóm tại commit 60e04f8; có thể chép vào tài liệu Google Docs chung và điều chỉnh số chương theo bố cục báo cáo.*

## 1. Mục tiêu và thiết kế thí nghiệm

Bài toán là dự đoán giá rao bán bất động sản tại TP.HCM, đơn vị tỷ đồng. Sau khi làm sạch dữ liệu Kaggle Ho Chi Minh City Real Estate Data 2025, nhóm có 18.632 tin. Dữ liệu chia 80/20 bằng seed 42 thành 14.905 tin huấn luyện và 3.727 tin kiểm thử. Mô hình sử dụng bảy đặc trưng: diện tích, chiều rộng, số phòng ngủ, quận/huyện, loại bất động sản, mặt tiền/hẻm và tình trạng pháp lý. Không sử dụng giá/m² như biến đầu vào vì có thể rò rỉ thông tin từ biến giá mục tiêu.

Tiền xử lý được đóng gói trong Pipeline: điền ô thiếu bằng trung vị theo loại bất động sản, biến đổi log(1+x) và chuẩn hóa biến số, mã hóa one-hot các biến danh mục. Các tham số tiền xử lý được học từ phần train của mỗi fold. Cả ba mô hình học logarit tự nhiên của giá và chuyển dự đoán về tỷ đồng bằng hàm exp trước khi đánh giá.

## 2. Decision Tree Regressor

Cây hồi quy chia dữ liệu tại mỗi nút thành hai nhóm sao cho mức giảm sai số bình phương có trọng số là lớn nhất. Với biến mục tiêu z = ln(giá) tại nút S, độ không thuần nhất I(S) = Σ(z_i − z̄)² / |S|. Mức giảm khi chia là I(S) − (|L|/|S|)I(L) − (|R|/|S|)I(R). Cây tiếp tục chia theo cách tham lam cho tới khi đạt điều kiện dừng. Mỗi lá dự đoán trung bình log giá; khi lấy exp, giá dự đoán tương đương trung bình nhân giá trong lá, không phải trung bình cộng.

Phương pháp tự học tương tác và quan hệ phi tuyến, có thể diễn giải thông qua các đường đi từ gốc tới lá. Tuy nhiên, cây sâu dễ học thuộc mẫu train và có thể dự đoán kém trên mẫu mới. Vì giá dự đoán trong một lá là hằng số, đáp ứng của mô hình có dạng bậc thang và khả năng ngoại suy bị hạn chế.

## 3. Baseline và GridSearchCV

Thí nghiệm baseline sử dụng max_depth=None, min_samples_split=2, min_samples_leaf=1, random_state=42. Cây được đánh giá bằng 5-fold cross-validation trên tập huấn luyện, sử dụng scorer neg_root_mean_squared_error và đổi dấu sang RMSE (tỷ đồng). Không dùng test để lựa chọn tham số. Ba tham số được khảo sát bằng lưới 5 × 3 × 4 = 60 cấu hình: max_depth ∈ {8,12,16,20,None}, min_samples_split ∈ {2,20,50}, min_samples_leaf ∈ {1,5,10,20}. Tổng số lần fit trong CV là 300.

**Bảng 1. Điểm cross-validation của Decision Tree**

| Cấu hình | RMSE train trung bình qua các fold (tỷ đồng) | RMSE validation trung bình (tỷ đồng) | R² CV |
|---|---:|---:|---:|
| Baseline | 2,580 | 41,942 | 0,035 |
| Tối ưu | 30,839 | 32,880 | 0,413 |

Baseline có khoảng cách RMSE train và validation rất lớn (39,363 tỷ), thể hiện overfitting. Tổ hợp tối ưu max_depth=20, min_samples_split=50, min_samples_leaf=5 giảm RMSE validation khoảng 21,61%, đồng thời thu hẹp khoảng cách còn 2,041 tỷ. Tổ hợp tốt nhất và toàn bộ điểm 60 tổ hợp được lưu tại `reports/member4/T48_grid_search.csv`. Khi fit trên toàn bộ train, nhóm lưu Pipeline tại `models/decision_tree.pkl`; mô hình có 20 tầng sâu và 583 lá. Việc tái lập GridSearch xác nhận đúng cấu hình và điểm CV của nhóm. Model lưu sẵn được load thành công trong môi trường pandas 3.1.2, scikit-learn 1.8.0, không ghi đè.

**Hình 1. Ba tầng đầu của Decision Tree đã chốt.** 

![Ba tầng đầu của Decision Tree đã chốt](../figures/T49_decision_tree_top3.png)
 Ngưỡng thuộc không gian đặc trưng đã tiền xử lý; giá trị nút là log(giá).

## 4. Đánh giá và so sánh mô hình

Sau khi chốt cấu hình, các mô hình được đánh giá trên cùng tập test 20% độc lập. RMSE đo căn bậc hai của sai số bình phương trung bình. R² đo khả năng giải thích biến thiên giá trên tập dữ liệu và có thể âm. MedAE bổ sung sai số tuyệt đối trung vị để xem xét mức sai số điển hình.

**Bảng 2. Kết quả trên tập test 3.727 tin**

| Mô hình | RMSE (tỷ đồng) | R² | MedAE (tỷ đồng) |
|---|---:|---:|---:|
| Mốc trung bình giá train | 38,90 | −0,0002 | 12,53 |
| Linear Regression | 28,35 | 0,469 | 1,90 |
| Polynomial Regression bậc 2 | 26,57 | 0,533 | 1,78 |
| Decision Tree | 28,84 | 0,450 | 1,70 |

Polynomial bậc 2 cho RMSE thấp nhất và R² cao nhất, phù hợp tiêu chí chọn mô hình chính. Decision Tree cho MedAE thấp nhất (1,70 tỷ đồng), cho thấy sai số tuyệt đối trung vị nhỏ hơn hai mô hình còn lại, song không phải tốt nhất theo mọi tiêu chí. RMSE lớn hơn nhiều so với MedAE bởi sai số của một số tin rất đắt có trọng số lớn trong sai số bình phương. Vì mốc dự báo dùng trung bình train thay vì trung bình test, R² của mốc hơi âm. R²=0,533 không đồng nghĩa 53,3% tin được dự đoán đúng.

**Hình 2. So sánh RMSE và R² trên CV và test.** 

![So sánh RMSE và R² trên CV và test](../figures/model_comparison.png)


**Hình 3. Giá rao bán thực tế và giá dự đoán.** 

![Giá rao bán thực tế và giá dự đoán](../figures/model_actual_vs_predicted.png)
 Đường chéo biểu thị dự đoán hoàn hảo; những điểm cách xa đường chéo có sai số lớn; trục log giúp quan sát dải giá rộng.

## 5. Feature Importance và Permutation Importance

MDI (mean decrease in impurity) của cây được tính bằng tổng mức giảm impurity có trọng số tại các nút chia theo từng đặc trưng rồi chuẩn hóa để tổng bằng 1. Mức quan trọng của các cột one-hot được cộng về đặc trưng gốc.

**Bảng 3. Top 5 MDI của Decision Tree**

| Đặc trưng | Tỷ trọng (%) |
|---|---:|
| Diện tích | 53,18 |
| Quận/huyện | 30,14 |
| Chiều rộng | 7,44 |
| Phòng ngủ | 7,19 |
| Loại bất động sản | 1,09 |

Diện tích và quận/huyện tổng cộng chiếm 83,32% mức giảm impurity của cây. MDI có xu hướng ưu ái biến có nhiều ngưỡng chia nên cần đối chiếu bằng Permutation Importance. Nhóm xáo từng đặc trưng gốc trên test 20 lần với seed 42, đo mức tăng MedAE theo tỷ đồng. MedAE được chọn thay cho RMSE vì xáo toàn cột có thể tạo tổ hợp thuộc tính không thực tế và làm vài dự đoán đa thức rất lớn lấn át kết quả.

**Bảng 4. Permutation Importance theo mức tăng MedAE (tỷ đồng)**

| Đặc trưng | Linear Regression | Polynomial Regression | Decision Tree |
|---|---:|---:|---:|
| Diện tích | 2,40 | 2,72 | 2,90 |
| Quận/huyện | 1,90 | 2,15 | 1,71 |
| Chiều rộng | 0,72 | 1,28 | 0,58 |
| Phòng ngủ | 1,10 | 0,39 | 0,35 |
| Loại BĐS | 1,11 | 0,59 | 0,11 |
| Mặt tiền/hẻm | 0,03 | 0,02 | 0,12 |
| Pháp lý | 0,02 | 0,03 | 0,06 |

Diện tích và quận/huyện là hai yếu tố có điểm permutation cao nhất ở cả ba mô hình. Điều này phù hợp với MDI, dù hai thang đo không so sánh trực tiếp được. Chiều rộng và số phòng ngủ cũng phản ánh quy mô loại hình bất động sản; các biến tương quan có thể thay thế nhau trong mô hình. Mức quan trọng thấp của pháp lý và mặt tiền/hẻm có thể liên quan chất lượng thông tin thu thập (nhiều tin không ghi rõ); không có nghĩa hai yếu tố này không ảnh hưởng tới giá thực tế.

**Hình 4. Mức quan trọng theo cây.** 

![Mức quan trọng theo cây](../figures/importance_tree.png)


**Hình 5. Permutation Importance của ba mô hình.** 

![Permutation Importance của ba mô hình](../figures/importance_permutation.png)


## 6. Đối chiếu hệ số Linear Regression và hạn chế

Mô hình tuyến tính học log giá; tỷ số giá dự đoán giữa hai quận khi các đặc trưng khác cố định là exp(hiệu hệ số one-hot tương ứng). Lấy Quận 7 làm mốc, tỷ số Quận 1 là khoảng 2,317; Quận 3 là 1,676; Thành phố Thủ Đức là 0,699. Đây là quan hệ có điều kiện trong mô hình chứ không phải giá trung bình thị trường hoặc tác động nhân quả của vị trí. Các biến số đã log và chuẩn hóa cũng không được diễn giải hệ số trực tiếp như số tỷ đồng/m². Các chỉ số importance chỉ mô tả mức độ phụ thuộc hoặc đóng góp vào mô hình, không xác lập chiều tác động hay quan hệ nhân quả.

Về nhóm dữ liệu hiếm, tập train có 131 tin Huyện Cần Giờ (0,88%), 116 tin Quận 11 (0,78%) và 73 tin Quận 5 (0,49%). Không loại BĐS nào dưới 1%. Đề xuất giữ danh mục khu vực hiện có để bảo toàn ý nghĩa vị trí, chờ Member 2 và trưởng nhóm xác nhận trước khi thay đổi tiền xử lý. Ngưỡng 1% là tín hiệu về mức đại diện, không trực tiếp chứng minh sai số của nhóm.

Mô hình dự đoán giá rao bán ở một thời điểm, không phải giá giao dịch thực tế; thiếu địa chỉ chi tiết, thông tin tuổi nhà, nội thất, dự án và các yếu tố thị trường. Giá rất cao có thể tạo sai số lớn; vì vậy hệ thống phù hợp ước lượng tham khảo, không phải công cụ thẩm định giá chính thức.

## 7. Kết luận

GridSearchCV đã giảm overfitting của Decision Tree bằng cách giới hạn độ phức tạp. Polynomial Regression bậc 2 có hiệu quả tổng thể tốt nhất theo RMSE và R²; Decision Tree có sai số trung vị nhỏ nhất và cung cấp cách diễn giải theo cây. Hai phương pháp feature importance thống nhất rằng diện tích và khu vực là các đặc trưng mô hình dựa vào nhiều nhất. Các kết luận cần đặt trong giới hạn dữ liệu rao bán, không suy diễn quan hệ nhân quả.

### Tài liệu và dữ liệu đối chiếu

- `docs/theory_decision_tree.md`, `docs/T44_decision_tree_supplement.md`.
- `docs/data_contract.md`, `reports/data_report.md`, `reports/member4/T46_rare_categories.md`.
- `reports/cv_results.json`, `reports/member4/T47_baseline.json`, `reports/member4/T48_grid_search.csv`, `reports/member4/T49_model_verification.json`.
- `reports/metrics.json`, `reports/feature_importance.json`, `reports/member4/T50_metrics_audit.json`, `reports/member4/T51_importance_audit.json`, `reports/member4/T52_district_ratios.json`.
- Dữ liệu Kaggle: Ho Chi Minh City Real Estate Data 2025, CC BY-NC 4.0, https://www.kaggle.com/datasets/cnglmph/ho-chi-minh-city-real-estate-data-2025. Ngày thu thập của bộ dữ liệu: 30/09/2025.

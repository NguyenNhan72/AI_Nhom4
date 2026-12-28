# T55 — Slide Kết quả & Insights

**Slide trình bày:** 2 slide được cung cấp riêng cho Member 4 để xuất PowerPoint và tích hợp vào bộ slide chung.

Mở presentation, xuất PowerPoint (.pptx) bằng chức năng Export/Download và gửi cho Member 1 để chèn vào slide của nhóm. Hai slide có biểu đồ và bảng chỉnh sửa được, số liệu dùng đúng JSON của nhóm. Không yêu cầu tạo slide bìa vì đây là hai slide thành phần.

## Slide 1 — Polynomial Regression đạt RMSE thấp nhất

**Lời thuyết trình gợi ý (45–60 giây):**

"Nhóm đánh giá cả ba mô hình trên cùng tập test gồm 3.727 tin, chưa dùng để lựa chọn tham số. Polynomial Regression bậc 2 có RMSE 26,57 tỷ và R² 0,533, đứng đầu theo hai tiêu chí chính. Decision Tree có RMSE 28,84 tỷ nhưng sai số trung vị chỉ 1,70 tỷ, thấp nhất trong ba mô hình. Vì RMSE bình phương sai số, một số bất động sản rất đắt khiến RMSE cao hơn rõ so với sai số trung vị. Trước khi đánh giá, cây được tối ưu bằng 60 tổ hợp GridSearchCV trên tập train; RMSE CV giảm từ 41,94 xuống 32,88 tỷ, với max_depth 20, min_samples_split 50 và min_samples_leaf 5."

## Slide 2 — Diện tích và khu vực chi phối dự đoán

**Lời thuyết trình gợi ý (45–60 giây):**

"Ở Decision Tree, diện tích chiếm 53,18% và quận/huyện 30,14% tổng mức giảm impurity; cộng hai yếu tố được 83,32%. Đối chiếu với Permutation Importance, diện tích và khu vực cũng đứng đầu ở cả ba mô hình. Khi xáo một cột, nhóm đo mức tăng sai số trung vị qua 20 lần lặp; diện tích làm MedAE của cây tăng khoảng 2,90 tỷ, quận/huyện tăng 1,71 tỷ. Điểm này cho biết các mô hình phụ thuộc vào biến nào, không chứng minh biến đó gây ra sự thay đổi giá. Dữ liệu là giá rao bán, còn thiếu nhiều thông tin vị trí chi tiết và chất lượng căn nhà nên kết quả chỉ mang tính tham khảo."

Nguồn: `reports/metrics.json`, `reports/feature_importance.json`, `reports/cv_results.json`, `reports/member4/T47_baseline.json`.

**Nghiệm thu:** luyện thuyết trình, Member 1 duyệt slide và điều chỉnh theme theo bộ chung nếu cần.

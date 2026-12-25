# T47–T49 — Kết quả thực nghiệm Decision Tree

Thực nghiệm tái lập từ dữ liệu train và config đã có ở commit 60e04f8. `src/member4_tree_experiment.py` và `notebooks/T47_T49_decision_tree.ipynb` bổ sung bằng chứng, không sửa notebook chung 03 hoặc artifact đã chốt.

| Mô hình | RMSE train CV (tỷ) | RMSE validation CV (tỷ) | R² CV |
|---|---:|---:|---:|
| Default Decision Tree | 2,58 | 41,94 | 0,035 |
| Decision Tree tối ưu | 30,84 | 32,88 | 0,413 |

Mặc định overfit rõ (khoảng cách RMSE validation − train = 39,36 tỷ). Sau regularization, chênh lệch còn khoảng 2,04 tỷ; RMSE CV giảm khoảng 9,06 tỷ (21,61%). Cả hai điểm được trung bình trên cùng 5 fold train. RMSE train CV không phải điểm khi fit toàn bộ train.

## T48: 60 tổ hợp

- max_depth = [8,12,16,20,None]; min_samples_split = [2,20,50]; min_samples_leaf = [1,5,10,20].
- Tổ hợp tốt nhất: max_depth=20, min_samples_split=50, min_samples_leaf=5; RMSE CV=32,88037422641049 tỷ.
- `T48_grid_search.csv` ghi đủ 60 tổ hợp, rank, trung bình train/CV, độ lệch chuẩn CV và RMSE từng fold. Giá trị `None` nghĩa là không giới hạn độ sâu.
- `T48_grid_summary.json` xác nhận khớp cấu hình và điểm CV đã lưu trong `reports/cv_results.json` của nhóm. Không dùng tập test để chọn cấu hình.

## T49: Model đã chốt

`models/decision_tree.pkl` được nhóm lưu sẵn. Kiểm tra load lại bằng scikit-learn 1.8.0, pandas 3.1.2. Cấu hình khớp, độ sâu 20, 583 lá, dự đoán mẫu train có diện tích 160 m² tại TP Thủ Đức: 14,8886 tỷ (giá rao thật trong dữ liệu là 10 tỷ). Đây là smoke test, không dùng để đánh giá độ chính xác chung.

Hình: `reports/figures/T49_decision_tree_top3.png`. Các ngưỡng là đặc trưng đã transform; giá trị nút là log(giá). Kiểm tra SHA-256 và sample tại `T49_model_verification.json`. Model gốc không được ghi đè.

Tái lập: `python -m src.member4_tree_experiment --task all --jobs 2`.

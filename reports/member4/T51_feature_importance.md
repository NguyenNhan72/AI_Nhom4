# T51 — Feature Importance và Permutation Importance

Nguồn: `reports/feature_importance.json`, `src/importance.py`, notebook 04. Tính lại từ model đã chốt, không tái huấn luyện.

## Top 5 MDI của Decision Tree

| Đặc trưng | Tỷ trọng giảm impurity |
|---|---:|
| Diện tích | 53,18% |
| Quận/huyện | 30,14% |
| Chiều rộng | 7,44% |
| Số phòng ngủ | 7,19% |
| Loại BĐS | 1,09% |

Hai đặc trưng đầu chiếm 83,32% tổng MDI. Phân loại one-hot được cộng gộp trở lại đặc trưng gốc. MDI đo sự đóng góp vào việc giảm impurity trên train, thường thiên về biến có nhiều ngưỡng chia.

## Permutation Importance (tỷ đồng)

Giá trị là mức tăng **MedAE** trung bình khi xáo một cột trên test, lặp 20 lần, seed 42. Không sử dụng RMSE cho phép xáo vì các tổ hợp dữ liệu bất khả thi có thể tạo dự đoán cực lớn, đặc biệt đối với mô hình đa thức.

| Đặc trưng | Linear | Polynomial | Decision Tree |
|---|---:|---:|---:|
| Diện tích | 2,40 | 2,72 | 2,90 |
| Quận/huyện | 1,90 | 2,15 | 1,71 |
| Chiều rộng | 0,72 | 1,28 | 0,58 |
| Số phòng ngủ | 1,10 | 0,39 | 0,35 |
| Loại BĐS | 1,11 | 0,59 | 0,11 |
| Mặt tiền/hẻm | 0,03 | 0,02 | 0,12 |
| Pháp lý | 0,02 | 0,03 | 0,06 |

Diện tích đứng đầu và quận/huyện đứng thứ hai ở cả ba mô hình. MDI và Permutation Importance có đơn vị và ý nghĩa khác nhau; không so trực tiếp hai giá trị số. Độ lệch chuẩn giữa 20 lần thử nằm trong file JSON gốc.

`T51_importance_audit.json` đối chiếu đủ 49 trị số (7 MDI + 3 mô hình × 7 đặc trưng × 2 trị số mean/std); toàn bộ khớp trong tolerance 1e-6. Các hình đã có: `reports/figures/importance_tree.png`, `importance_permutation.png`.

Tái lập: `python -m src.member4_audit --task T51`.

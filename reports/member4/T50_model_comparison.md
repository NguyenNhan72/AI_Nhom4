# T50 — Đối chiếu đánh giá cuối ba mô hình

Dùng ba model đã chốt và `data/processed/test.csv` (3.727 mẫu, train 14.905 mẫu). Không fit hoặc lựa chọn lại tham số theo tập test. Chạy kiểm chứng lại nhằm đối chiếu với `reports/metrics.json`, không tạo một thử nghiệm chọn mô hình mới.

| Mô hình | RMSE test (tỷ) ↓ | R² test ↑ | MedAE test (tỷ) ↓ |
|---|---:|---:|---:|
| Mốc dự báo trung bình train | 38,90 | −0,0002 | 12,53 |
| Linear Regression | 28,35 | 0,469 | 1,90 |
| Polynomial Regression bậc 2 | 26,57 | 0,533 | 1,78 |
| Decision Tree | 28,84 | 0,450 | 1,70 |

Polynomial bậc 2 đứng đầu theo RMSE và R². Decision Tree có MedAE thấp nhất; điều này không mâu thuẫn vì MedAE phản ánh trung vị của sai số tuyệt đối, còn RMSE nhạy với sai số lớn. R² của mốc trung bình train hơi âm do trung bình train không trùng trung bình test. Không diễn giải 0,533 là tỷ lệ dự đoán đúng. Model dự báo giá rao bán, không phải giá giao dịch hoặc thẩm định.

Bằng chứng: `T50_metrics_audit.json` đối chiếu 12 chỉ số (3 chỉ số × 4 phương án) tính lại trực tiếp từ artifact: tất cả khớp trong tolerance 1e-7. Biểu đồ đã có: `reports/figures/model_comparison.png`, `model_actual_vs_predicted.png`.

Tái lập: `python -m src.member4_audit --task T50`.

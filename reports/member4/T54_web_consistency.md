# T54 — Biên bản kiểm thử đối chiếu website

**Phạm vi:** Model Comparison (`pages/3_Model_Comparison.py`) và Model Insights (`pages/5_Model_Insights.py`). Nguồn chuẩn là `reports/metrics.json` và `reports/feature_importance.json` ở phiên bản nhánh Bang commit 60e04f8. Kiểm thử thực thi ứng dụng Streamlit qua AppTest, đọc HTML các bảng và dữ liệu Arrow truyền vào biểu đồ Vega-Lite.

| Mã kiểm tra | Nội dung | Kết quả |
|---|---|---|
| T54-01 | Bảng comparison: RMSE, R², MedAE, CV RMSE của 3 model và mốc; cỡ train/test | PASS |
| T54-02 | Hai biểu đồ RMSE/R²: đúng thứ tự, số liệu đầy đủ và nhãn làm tròn; ảnh actual vs predicted tồn tại trong trang | PASS |
| T54-03 | Bảng Insights: Top 5 theo MDI, permutation của đủ 7 đặc trưng × 3 model, cảnh báo không suy diễn nhân quả | PASS |
| T54-04 | Biểu đồ Top 5: giá trị phần trăm và nhãn; 22 tỷ số khu vực tính từ Linear Regression, Quận 7 = 1 | PASS |

Kết quả thực nghiệm: 4/4 test T54 đạt; toàn bộ các ô và dữ liệu biểu đồ được kiểm tra đều khớp giá trị nguồn sau làm tròn theo định dạng trang. Toàn bộ suite gồm 23 test sẵn có, 4 test T45 và 4 test T54: **31/31 PASS** (Python 3.12.16, pandas 3.1.2, numpy 2.5.5, scikit-learn 1.8.0, Streamlit 1.69.0, Altair 6.4.0).

Chạy lại:

```powershell
python -m unittest discover -s tests -p test_t54_web_consistency.py -v
python -m unittest discover -s tests -v
python -m streamlit run app.py
```

AppTest xác minh dữ liệu gửi đến giao diện và không có exception, không thay thế việc kiểm tra trực quan bằng trình duyệt trên máy người dùng (màu sắc, responsive, độ vừa màn hình). Member 4 và Member 5 cần mở hai trang và nghiệm thu trực quan trước khi đánh dấu hoàn thành chính thức; không sửa code trang của Member 5 nếu chưa phối hợp.

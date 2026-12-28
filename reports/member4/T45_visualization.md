# T45 — Kiểm chứng biểu đồ hiện có

`src/visualize.py` đã được tích hợp trên dev. Giữ nguyên module chung, thêm `tests/test_t45_visualize.py` để xác nhận các hàm vẽ hoạt động và dữ liệu đưa vào hình chính xác.

| Hàm | Dữ liệu | Điều kiểm tra |
|---|---|---|
| model_comparison | metrics.json | 3 mô hình, cả RMSE và R² trên CV/test |
| actual_vs_predicted | ví dụ 3 dự đoán hợp lệ | 3 trục log, dữ liệu scatter và đường y=x |
| tree_importance_bars | feature_importance.json | MDI chuyển sang %, đúng thứ tự |
| permutation_bars | feature_importance.json | So sánh 3 mô hình cùng thứ tự đặc trưng |
| eda_figures | train.csv | 9 hình EDA chạy được |

Chạy kiểm thử từ thư mục dự án: `python -m unittest discover -s tests -p test_t45_visualize.py -v`. Đây cũng là ví dụ thực thi từng hàm, không ghi đè các hình của nhóm.

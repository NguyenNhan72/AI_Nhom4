# Lý thuyết Decision Tree Regressor

## 1. Ý tưởng

Cây quyết định chia dữ liệu bằng một chuỗi câu hỏi có/không, ví dụ "diện tích ≤ 110 m²?", "có ở Quận 1 không?". Mỗi tin đi từ gốc xuống một **lá**. Giá dự đoán là trung bình của các tin train nằm trong lá đó.

Trong đề tài, cây học trên log(giá) như hai mô hình kia, nên giá trị ở lá là trung bình của log(giá), rồi đổi ngược về tỷ đồng.

## 2. Cách chọn câu hỏi

Tại mỗi nút, cây thử mọi đặc trưng và mọi ngưỡng, rồi chọn cách chia làm sai số bình phương giảm nhiều nhất:

```
MSE(nút) = trung bình (y - trung bình của nút)²
Mức giảm = MSE(cha) - [n_trái/n * MSE(trái) + n_phải/n * MSE(phải)]
```

**Ví dụ:** bốn căn nhà giá 2, 3, 10, 11 tỷ. Trung bình là 6,5 và MSE = 16,25. Nếu chia thành {2, 3} và {10, 11} thì mỗi bên có MSE = 0,25, nên mức giảm là 16. Đây là cách chia rất tốt.

Cây làm việc này theo kiểu tham lam: chọn cách chia tốt nhất ngay tại nút, không nhìn trước các bước sau.

## 3. Các tham số

| Tham số | Ý nghĩa | Khi tăng lên |
|---|---|---|
| `max_depth` | Số tầng câu hỏi tối đa | Cây phức tạp hơn, dễ overfit |
| `min_samples_split` | Số tin tối thiểu để được chia tiếp | Cây đơn giản hơn |
| `min_samples_leaf` | Số tin tối thiểu trong một lá | Cây đơn giản hơn, dự đoán ổn định hơn |

Nếu không giới hạn, cây chia đến khi mỗi lá chỉ còn vài tin, tức là học thuộc tập train. `GridSearchCV` thử mọi tổ hợp trong lưới, chấm từng tổ hợp bằng cross-validation 5 fold trên tập train và chọn tổ hợp có RMSE nhỏ nhất.

## 4. Ưu điểm và hạn chế

**Ưu điểm**
- Tự học quan hệ phi tuyến và tương tác, không cần tạo tích chéo như Polynomial Regression.
- Không cần chuẩn hóa dữ liệu. Nhóm vẫn dùng chung bước tiền xử lý để ba mô hình được so công bằng; việc này gần như không đổi kết quả của cây.
- Giải thích được bằng chuỗi câu hỏi.

**Hạn chế**
- Rất dễ overfit nếu không giới hạn.
- Dự đoán theo bậc thang: mọi tin trong cùng một lá có cùng một giá.
- Không ngoại suy được: không bao giờ đoán giá cao hơn mức đã gặp trong tập train.
- Không ổn định: dữ liệu đổi một chút, cây có thể khác nhiều.

## 5. Feature Importance

Độ quan trọng của một đặc trưng là tổng mức giảm sai số mà nó mang lại trên toàn cây, chia tỷ lệ để cộng lại bằng 1. Chỉ số này cho biết cây **dùng** đặc trưng nào nhiều, không có nghĩa đặc trưng đó là **nguyên nhân** làm giá thay đổi. Phần so sánh với Permutation Importance nằm ở `notebooks/04_feature_importance.ipynb`.

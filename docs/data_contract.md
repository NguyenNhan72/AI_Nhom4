# T06 – DATA CONTRACT

Tài liệu này quy định dữ liệu dùng chung của cả nhóm: tên cột, đơn vị, giá trị hợp lệ và định dạng các file trao đổi. Muốn đổi nội dung thì mở Pull Request để cả nhóm cùng biết.

## 1. Nguồn dữ liệu

| Mục | Nội dung |
|---|---|
| Dataset | Ho Chi Minh City Real Estate Data 2025 |
| Nguồn | Kaggle: `cnglmph/ho-chi-minh-city-real-estate-data-2025` |
| File gốc | `data_public.csv`, 51.304 dòng × 28 cột |
| Thời điểm thu thập | 30/09/2025 |
| Giấy phép | CC BY-NC 4.0 (ghi nguồn, không dùng thương mại) |

File gốc có tên người đăng và số điện thoại trong `Description`. Mỗi người tự tải về `data/raw/` trên máy, **không commit file gốc lên GitHub**. File trong `data/processed/` chỉ chứa các cột ở mục 3.

## 2. Phạm vi dữ liệu

- **Địa lý:** TP.HCM theo địa giới cũ (trước 01/07/2025), gồm 22 quận, huyện, thành phố. Chỉ giữ tin ghi rõ quận/huyện. Tin chỉ ghi phường/xã mới, có đuôi `(Mới)`, bị loại vì không có quận và lẫn cả Bình Dương, Bà Rịa - Vũng Tàu.
- **Loại bất động sản:** `Đất`, `Căn hộ chung cư`, `Nhà riêng`. Các loại còn lại (kho xưởng, nhà trọ, khách sạn, văn phòng) bị loại vì ít mẫu và cách định giá khác.

## 3. Các cột sau khi xử lý

`train.csv` và `test.csv` có đúng 8 cột sau.

| Tên cột | Cột gốc | Vai trò | Kiểu | Đơn vị / giá trị hợp lệ | Xử lý khi thiếu |
|---|---|---|---|---|---|
| `area` | `Area` | X | Số thực | m², từ 10 đến 10.000 | Loại dòng |
| `width` | `Width` | X | Số thực | m, từ 1 đến 100; chung cư ghi 0 | Ngoài khoảng thì coi là thiếu, điền median theo loại trong Pipeline |
| `bedrooms` | `Bedrooms` | X | Số nguyên | 1 đến 20; đất ghi 0 | Ngoài khoảng thì coi là thiếu, điền median theo loại trong Pipeline |
| `district` | tách từ `Location` | X | Phân loại | 22 giá trị ở mục 4.1 | Loại dòng |
| `property_type` | `Property Type` | X | Phân loại | `Đất`, `Căn hộ chung cư`, `Nhà riêng` | Loại dòng |
| `frontage` | `Position` | X | Phân loại | `Đường chính`, `Trong hẻm`, `Không rõ` | Ghi `Không rõ` |
| `legal_status` | trích từ `Description` | X | Phân loại | `Có sổ`, `Chưa có sổ riêng`, `Không rõ` | Ghi `Không rõ` |
| `price` | `Price` | **y** | Số thực | **tỷ đồng** (giá gốc là triệu đồng, chia 1000), từ 0,1 đến 1.000 | Loại dòng |

- Số 0 ở `width` (chung cư) và `bedrooms` (đất) nghĩa là "không áp dụng", không phải dữ liệu thiếu.
- `price` và giá/m² **không bao giờ** được dùng làm đầu vào của mô hình.
- Median của `width` và `bedrooms` tính riêng cho từng `property_type`, chỉ trên tập train, trong Pipeline (`TypeMedianImputer`). Không dùng median chung, vì hơn nửa dữ liệu là đất nên median chung của `bedrooms` bằng 0. File CSV để trống các ô này.
- `legal_status` là cột tự trích. Khoảng một nửa số tin không nhắc đến pháp lý, nên `Không rõ` không có nghĩa là nhà không có sổ. Cần ghi hạn chế này trong báo cáo.

## 4. Quy tắc xử lý

### 4.1. Tách `district` từ `Location`

1. Chuẩn hóa Unicode NFC, tách chuỗi theo dấu phẩy.
2. Phần cuối phải đúng là `TP. Hồ Chí Minh`, nếu không thì loại dòng.
3. Bỏ đuôi ` (Cũ)`, rồi gộp `Quận 2`, `Quận 9`, `Quận Thủ Đức` thành `Thành phố Thủ Đức`.
4. Chỉ nhận 22 giá trị sau, không khớp thì loại dòng:
   - `Quận 1`, `Quận 3`, `Quận 4`, `Quận 5`, `Quận 6`, `Quận 7`, `Quận 8`, `Quận 10`, `Quận 11`, `Quận 12`
   - `Quận Bình Tân`, `Quận Bình Thạnh`, `Quận Gò Vấp`, `Quận Phú Nhuận`, `Quận Tân Bình`, `Quận Tân Phú`
   - `Thành phố Thủ Đức`
   - `Huyện Bình Chánh`, `Huyện Cần Giờ`, `Huyện Củ Chi`, `Huyện Hóc Môn`, `Huyện Nhà Bè`

### 4.2. Trích `legal_status` từ `Description`

Xét theo đúng thứ tự dưới đây. Phải xét "chưa có sổ" trước, vì chuỗi này cũng chứa cụm "có sổ".

```python
import re
import unicodedata

CHUA_CO_SO = (
    r"chưa (?:có |ra )?sổ|(?:đang |đợi |chờ )(?:ra |cấp )?sổ"
    r"|(?<!không )(?<!ko )(?<!k )(?:sổ (?:hồng |đỏ )?chung(?! cư)|vi bằng|giấy tay)"
)
CO_SO = r"sổ hồng|sổ đỏ|sổ riêng|\bshr\b|có sổ|sẵn sổ|sổ sẵn"
HOP_DONG = r"hợp đồng mua bán|\bhđmb\b"


def legal_status(description):
    text = unicodedata.normalize("NFC", str(description)).lower()
    if re.search(CHUA_CO_SO, text):
        return "Chưa có sổ riêng"
    if re.search(CO_SO, text):
        return "Có sổ"
    if re.search(HOP_DONG, text):
        return "Chưa có sổ riêng"
    return "Không rõ"
```

### 4.3. Loại giá bị sai 10 hoặc 100 lần

Nhiều tin trong file gốc bị mất dấu thập phân ở `Price`. Ví dụ tin ghi "12,2 tỷ" nhưng `Price` là 122.000 triệu, tức 122 tỷ. Lỗi này tập trung ở chung cư và đất.

1. Lấy số tỷ đầu tiên ghi trong `Title` + `Description` (chữ thường) bằng mẫu `(\d+(?:[.,]\d+)?)\s*tỷ(?!\s*\d)`, đổi dấu phẩy thành dấu chấm.
2. Tính tỷ lệ = (`Price` / 1000) / số tỷ trong tin.
3. Tỷ lệ từ 9 đến 11 hoặc từ 90 đến 110: **loại dòng**.
4. Giá/m² dưới 1 triệu: loại dòng.
5. Giá/m² vượt ngưỡng (chung cư 250, đất 300, nhà riêng 1.000 triệu/m²): loại dòng, **trừ khi** tỷ lệ ở bước 2 từ 0,9 đến 1,1, tức là giá trong tin xác nhận đúng.

Ngưỡng ở bước 5 đặt tại mức mà giá trong tin bắt đầu không còn khớp với `Price`. Giá/m² ở đây chỉ để phát hiện lỗi nhập liệu, không lưu vào file.

### 4.4. Thứ tự làm sạch

Số dòng còn lại sau mỗi bước đo trên file gốc. Khi làm T22–T24, số dòng phải khớp bảng này; nếu lệch thì kiểm tra lại quy tắc.

| Bước | Việc làm | Số dòng còn lại |
|---|---|---|
| 0 | Đọc file gốc | 51.304 |
| 1 | Tách `district`, loại dòng không có quận | 28.943 |
| 2 | Giữ 3 loại bất động sản | 26.654 |
| 3 | Giữ `price` và `area` trong khoảng hợp lệ | 26.239 |
| 4 | Loại giá sai 10 hoặc 100 lần (4.3, bước 1–3) | 23.075 |
| 5 | Loại giá/m² bất thường (4.3, bước 4–5) | 21.506 |
| 6 | Xóa tin trùng, giữ dòng đầu tiên | 19.184 |
| 7 | Xóa dòng trùng cả 8 cột sau khi xử lý | 18.632 |

- Tin trùng là tin giống nhau cả 7 cột gốc: `Price`, `Area`, `Location`, `Property Type`, `Width`, `Position`, `Bedrooms`. Phải xóa **trước** khi chia train/test.
- Bước 7 cần thiết vì nhiều tin đăng lại chỉ khác cách ghi địa chỉ. Nếu để lại, khoảng 5% tập test giống hệt một dòng trong tập train.
- Còn lại 9.644 tin đất, 6.476 chung cư, 2.512 nhà riêng.
- Chia 80/20 với `random_state=42`, một lần duy nhất.
- Các ngưỡng trên là quy tắc cố định nên áp dụng trước khi chia. Ngưỡng thống kê như IQR chỉ được tính trên tập train, sau khi chia.

## 5. Kiểm kê 28 cột trong file gốc

| Cột gốc | Kiểu | Thiếu | Quyết định | Lý do |
|---|---|---|---|---|
| `Title` | Chuỗi | 0,00% | Không làm X | Có thể chứa giá, gây rò rỉ; chỉ dùng để kiểm tra lỗi giá (4.3) |
| `Price` | Số thực | 0,00% | **y** | Biến cần dự đoán |
| `Area` | Số thực | 0,20% | **X** | Diện tích |
| `Location` | Chuỗi | 0,00% | **X** (tách `district`) | Vị trí; quá nhiều giá trị nên không dùng nguyên văn |
| `Listing ID` | Số thực | 0,00% | Không dùng | Mã định danh |
| `Last Updated` | Chuỗi | 0,00% | Không dùng | Thời gian tương đối ("2 giờ trước") |
| `Property Type` | Chuỗi | 0,00% | **X** | Loại bất động sản |
| `Width` | Số thực | 33,15% | **X** | Chiều rộng; thiếu chủ yếu ở chung cư |
| `Length` | Số thực | 50,75% | Không dùng | Thiếu nhiều, đã có diện tích và chiều rộng |
| `Bedrooms` | Số thực | 67,56% | **X** | Thiếu chủ yếu vì đất không có phòng; trong phạm vi mục 2, chung cư chỉ thiếu khoảng 12% |
| `Bathrooms` | Số thực | 79,02% | Không dùng | Thiếu nhiều kể cả ở chung cư và nhà riêng |
| `Floors` | Số thực | 83,08% | Không dùng | Thiếu nhiều, có giá trị sai |
| `Position` | Chuỗi | 42,63% | **X** (`frontage`) | Đường chính hoặc trong hẻm |
| `Direction` | Chuỗi | 79,19% | Không dùng | Thiếu nhiều |
| `Alley Width` | Số thực | 76,12% | Không dùng | Thiếu nhiều |
| `Road Type` | Chuỗi | 72,39% | Không dùng | Thiếu nhiều |
| `Description` | Chuỗi | 12,11% | Không làm X | Có giá và số điện thoại; chỉ dùng để trích `legal_status` và kiểm tra lỗi giá, sau đó bỏ |
| `Latitude` | Số thực | 58,19% | Không dùng | Thiếu nhiều |
| `Longitude` | Số thực | 58,19% | Không dùng | Thiếu nhiều |
| `VIP Account` | Boolean | 0,00% | Không dùng | Tất cả đều là `False` |
| `Avatar` | Số nguyên | 0,00% | Không dùng | Thông tin tài khoản người đăng |
| `Agent Role` | Chuỗi | 0,00% | Không dùng | Thông tin người đăng |
| `Agent Name` | Chuỗi | 1,81% | Không dùng | Dữ liệu cá nhân |
| `Agent Listing Count` | Số thực | 0,00% | Không dùng | Thông tin người đăng |
| `Province` | Chuỗi | 0,00% | Không dùng | Chỉ có một giá trị, và sai với một số tin ở tỉnh khác |
| `Property Type Slug` | Chuỗi | 0,00% | Không dùng | Trùng ý nghĩa với `Property Type` |
| `Scraped At` | Chuỗi | 0,00% | Không dùng | Thời điểm thu thập |
| `Last Updated Date` | Chuỗi | 0,00% | Không dùng | Ngày cập nhật tin |

## 6. Định dạng các file trao đổi

`null` trong ví dụ là chỗ chờ kết quả thật, không điền tay. Tên mô hình trong file luôn là `linear_regression`, `polynomial_regression`, `decision_tree`, trùng tên file `.pkl` trong `models/`.

### 6.1. `models/metadata.json`

Do `src/train.py` (T11) tạo. `src/predict.py` và trang Dự đoán giá đọc file này.

```json
{
  "target": "price",
  "target_unit": "tỷ đồng",
  "features": ["area", "width", "bedrooms", "district", "property_type", "frontage", "legal_status"],
  "ranges": {
    "area": {"min": null, "max": null},
    "width": {"min": null, "max": null},
    "bedrooms": {"min": null, "max": null}
  },
  "categories": {
    "district": ["Quận 1", "Quận 3"],
    "property_type": ["Căn hộ chung cư", "Nhà riêng", "Đất"],
    "frontage": ["Trong hẻm", "Đường chính", "Không rõ"],
    "legal_status": ["Có sổ", "Chưa có sổ riêng", "Không rõ"]
  },
  "n_train": null,
  "sklearn_version": null,
  "trained_at": null
}
```

- `ranges` và `categories` lấy từ tập **train**. Danh sách `district` ở trên chỉ là ví dụ rút gọn.
- `min` của `width` và `bedrooms` không tính số 0 "không áp dụng".

### 6.2. `reports/metrics.json`

Do T50 tạo. RMSE tính bằng tỷ đồng trên thang giá gốc, kể cả khi mô hình học trên log của giá.

```json
{
  "unit": "tỷ đồng",
  "n_train": null,
  "n_test": null,
  "baseline_mean": {"test_rmse": null, "test_r2": null, "test_medae": null},
  "models": {
    "linear_regression": {
      "config": {},
      "train_rmse": null, "cv_rmse": null, "cv_r2": null, "cv_medae": null,
      "test_rmse": null, "test_r2": null, "test_medae": null
    },
    "polynomial_regression": {
      "config": {"degree": null},
      "train_rmse": null, "cv_rmse": null, "cv_r2": null, "cv_medae": null,
      "test_rmse": null, "test_r2": null, "test_medae": null
    },
    "decision_tree": {
      "config": {"max_depth": null, "min_samples_split": null, "min_samples_leaf": null},
      "train_rmse": null, "cv_rmse": null, "cv_r2": null, "cv_medae": null,
      "test_rmse": null, "test_r2": null, "test_medae": null
    }
  }
}
```

- `medae` là sai số tuyệt đối trung vị: một nửa số tin sai ít hơn mức này.
- `train_rmse` tính trên toàn bộ tập train bằng mô hình đã lưu. `cv_*` là trung bình 5 fold trên tập train.
- `baseline_mean` là điểm khi luôn đoán giá trung bình của tập train.
- Tạo bằng `python -m src.evaluate`.

### 6.3. `reports/feature_importance.json`

Do T51 tạo. Mỗi danh sách xếp từ quan trọng nhất đến ít nhất. `feature` dùng tên cột gốc ở mục 3, các cột one-hot phải cộng gộp lại.

```json
{
  "decision_tree_importance": [{"feature": "area", "importance": null}],
  "permutation_metric": "medae",
  "permutation_unit": "tỷ đồng",
  "permutation_importance": {
    "linear_regression": [{"feature": "area", "mean": null, "std": null}],
    "polynomial_regression": [{"feature": "area", "mean": null, "std": null}],
    "decision_tree": [{"feature": "area", "mean": null, "std": null}]
  }
}
```

`mean` là mức tăng của sai số trung vị (tỷ đồng) khi xáo trộn cột đó trên tập test, `std` là độ dao động giữa các lần xáo trộn. Tạo bằng `python -m src.importance`.

## 7. Ai cần làm gì theo contract

| Người | Việc |
|---|---|
| Diệp | T22–T26: làm sạch theo mục 4, `train.csv` và `test.csv` có đúng 8 cột ở mục 3 |
| Lạc | `src/evaluate.py` trả về đủ chỉ số ở mục 6.2; `src/predict.py` kiểm tra input theo mục 3 |
| Băng | T50, T51 xuất file theo mục 6.2 và 6.3 |
| Phát | Form thêm `width`, `frontage`, `legal_status`, bỏ phòng tắm; chọn đất thì ẩn phòng ngủ và gửi 0, chọn chung cư thì ẩn chiều rộng và gửi 0 |
| Nhân | Duyệt contract; `src/data_loader.py` kiểm tra đủ cột và kiểu theo mục 3; `src/train.py` xuất `metadata.json` |

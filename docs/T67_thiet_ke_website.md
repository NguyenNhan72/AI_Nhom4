# T67 — Thiết kế website Nhà Sài Gòn

**Châu Thành Phát (Q1Patrick) · Thành viên 5 · Nhóm 4**

## 1. Bài toán và giới hạn sử dụng

Website giúp người dùng khảo sát tin nhà đất tại TP.HCM, so sánh ba mô hình hồi quy và ước tính giá rao bán cho một bất động sản. Ví dụ, người dùng có thể nhập căn hộ 70 m² tại Quận 7, xem ba dự đoán và đối chiếu với các tin cùng loại trong khu vực. Giá rao bán có thể khác giá giao dịch. Website không cập nhật giá thị trường theo thời gian thực.

Nhóm sử dụng [Ho Chi Minh City Real Estate Data 2025](DATA_SOURCE.md) trên Kaggle, giấy phép CC BY-NC 4.0, thu thập ngày 30/09/2025. Theo [báo cáo dữ liệu](../reports/data_report.md), từ 51.304 tin ban đầu, nhóm giữ 18.632 tin sau xử lý. Trong đó, 14.905 tin dùng để huấn luyện và 3.727 tin dành cho kiểm thử. Phạm vi gồm 22 khu vực theo địa giới cũ và ba loại bất động sản. Các tin thiếu thông tin để xác định quận, huyện cũ đã bị loại. Điều này hạn chế mức độ đại diện của dữ liệu.

## 2. Kiến trúc và công nghệ

Ứng dụng viết bằng Python và Streamlit. Trình duyệt nhận giao diện và gửi thao tác về tiến trình Python. Khi người dùng thay đổi lựa chọn, Streamlit chạy lại mã với trạng thái của phiên hiện tại. Dữ liệu và mô hình là các tệp đã được nhóm bàn giao. Với chức năng tra cứu và dự đoán hiện tại, ứng dụng không cần cơ sở dữ liệu riêng.

```text
Trình duyệt
    ↓
app.py → trang được chọn trong pages/ → ui_t57.py + assets/nhasaigon.css
    │                   │
    │                   ├─ web_resources.py → train.csv, báo cáo JSON, metadata, mô hình
    │                   ├─ src/visualize.py và src/importance.py → phân tích
    │                   └─ prediction_form.py → src/predict.py → giá, đơn giá, cảnh báo
    └─ thanh điều hướng Nhà Sài Gòn
```

[app.py](../app.py) đăng ký đúng năm trang bằng `st.Page` và `st.navigation`. [ui_t57.py](../ui_t57.py) cung cấp tiêu đề, thẻ, bảng, bản đồ, định dạng số Việt Nam và khung biểu đồ. pandas xử lý bảng và tính thống kê. Altair tạo các biểu đồ tương tác. CSS giữ màu xanh đặc trưng của Nhà Sài Gòn. Khi thiếu chiều ngang, bảng HTML chuyển sang bố cục có nhãn từng ô, còn biểu đồ và biểu mẫu xếp theo chiều dọc.

## 3. Thiết kế năm trang

| Trang | Nguồn và cách xử lý | Người dùng quan sát được |
|---|---|---|
| [Tổng quan](../pages/1_Dashboard.py) | Cộng số mẫu train và test trong báo cáo đánh giá, lấy số đầu vào từ cấu hình. Dùng riêng tập train cho biểu đồ | 18.632 tin, 7 đặc trưng, 22 khu vực, phân bố giá và bản đồ đơn giá trung vị |
| [Phân tích dữ liệu](../pages/2_Data_Analysis.py) | Lọc nhiều khu vực và loại nhà. Tính thống kê và tương quan Spearman trên tập sau lọc | Bảng mô tả, hai biểu đồ trung vị, biểu đồ phân tán, ma trận tương quan và bảng bản ghi |
| [So sánh mô hình](../pages/3_Model_Comparison.py) | Đọc [metrics.json](../reports/metrics.json). Phân biệt điểm kiểm thử và RMSE kiểm định chéo | So sánh RMSE, R², sai số tuyệt đối trung vị và mốc dự đoán bằng giá trung bình |
| [Dự đoán giá](../pages/4_Price_Prediction.py) | Đọc danh mục từ metadata và gọi mô hình đã chọn sau khi kiểm tra biểu mẫu | Giá, đơn giá, mức sai số tham khảo, cảnh báo và khoảng giá của tin tương tự |
| [Yếu tố ảnh hưởng](../pages/5_Model_Insights.py) | Đọc [feature_importance.json](../reports/feature_importance.json) và hệ số hồi quy tuyến tính | Năm đặc trưng đứng đầu của cây, kết quả hoán vị và tỷ số giá theo khu vực so với Quận 7 |

Trang Phân tích dùng 50 hoặc 100 tin mỗi trang và có lựa chọn xem tất cả. Đổi bộ lọc hay kích thước trang sẽ đưa bảng về trang đầu. Sắp xếp bằng tiêu đề cột áp dụng cho bảng đang xem. Muốn sắp xếp toàn bộ kết quả, người dùng chọn “Tất cả”. Biểu đồ phân tán lấy tối đa 2.000 tin từ tập sau lọc với hạt giống cố định 42 để giới hạn số điểm hiển thị. Các ô tương quan không xác định được ghi bằng dấu “—”. Giá trị 0 biểu thị trường không áp dụng được loại khỏi phép tính tương quan ở cột tương ứng.

## 4. Luồng dự đoán giá

1. Đọc [metadata.json](../models/metadata.json) để lấy danh mục và khoảng giá trị huấn luyện theo [Data Contract](data_contract.md). Người dùng chọn mô hình và nhập thông tin. Mô hình mặc định là Polynomial Regression.
2. [prediction_form.py](../prediction_form.py) kiểm tra khu vực, loại bất động sản, mặt tiền, pháp lý và các trường số. Diện tích phải dương. Phòng ngủ phải là số nguyên dương nếu được nhập. Chung cư ẩn chiều rộng, đất ẩn số phòng ngủ và trường ẩn nhận 0. Trường có áp dụng nhưng chưa biết có thể để trống đối với chiều rộng và số phòng ngủ.
3. [src/predict.py](../src/predict.py) sắp bảy đầu vào theo cấu hình. Pipeline đã lưu xử lý ô trống theo loại nhà, biến đổi dữ liệu và trả giá về thang tỷ đồng. Giá và đơn giá không nằm trong bảy đầu vào.
4. Đơn giá tính bằng giá dự đoán nhân 1.000 rồi chia diện tích, đơn vị triệu đồng/m². Phép tính dùng giá chưa làm tròn. Website hiển thị giá với hai chữ số thập phân và đơn giá với một chữ số.
5. Hệ thống cảnh báo khi đầu vào nằm ngoài khoảng huấn luyện, tổ hợp thuộc tính hiếm hoặc kết quả vượt khoảng giá quan sát. Ví dụ, 15.000 m² là số dương nhưng vượt mức 10.000 m² của tập train. Người dùng cần phân biệt cảnh báo ngoại suy với lỗi nhập liệu như diện tích âm.
6. Các tin tương tự thuộc cùng khu vực, cùng loại, diện tích chênh tối đa 20%. Nếu có ít nhất năm tin, trang hiển thị trung vị và khoảng từ phân vị 25% đến 75%. Khoảng này mô tả các tin quan sát được, không phải khoảng tin cậy của dự đoán.

## 5. Bộ nhớ đệm và xử lý lỗi

[web_resources.py](../web_resources.py) dùng đường dẫn từ cấu hình nhóm. Mỗi lần cần tài nguyên, ứng dụng đọc nội dung tệp để tạo khóa cache. Cách này vẫn tốn một lần đọc đĩa, nhưng phát hiện được tệp bị xóa hoặc thay nội dung dù giữ nguyên kích thước và thời gian sửa.

- `st.cache_data` lưu kết quả đọc và kiểm tra CSV, JSON. Các lần gọi nhận bản sao để không làm thay đổi dữ liệu dùng chung.
- `st.cache_resource` tái sử dụng đối tượng mô hình theo mã và nội dung tệp. Chỉ nạp mô hình trong danh sách nhóm bàn giao. Pipeline dùng chung chỉ thực hiện suy luận.
- Khi thiếu tài nguyên bắt buộc, trang báo lỗi bằng tiếng Việt và dừng phần phụ thuộc. Nếu thiếu mô hình tuyến tính, trang Yếu tố ảnh hưởng vẫn hiển thị bảng và biểu đồ từ JSON. Nếu thiếu báo cáo sai số, trang dự đoán vẫn có thể trả giá và cảnh báo từ dữ liệu train. Không điền số giả khi tệp bị lỗi.

## 6. Kết quả và kiểm chứng

| Mô hình | RMSE kiểm thử (tỷ đồng) | R² kiểm thử | Sai số tuyệt đối trung vị (tỷ đồng) |
|---|---:|---:|---:|
| Linear Regression | 28,35 | 0,469 | 1,90 |
| Polynomial Regression bậc 2 | 26,57 | 0,533 | 1,78 |
| Decision Tree | 28,84 | 0,450 | 1,70 |

Polynomial Regression có RMSE thấp nhất và R² cao nhất. Decision Tree có sai số tuyệt đối trung vị thấp nhất. Một số tin có giá rất cao làm RMSE nhạy với các sai số lớn. Ở cây quyết định, diện tích và quận, huyện chiếm khoảng 83,32% tổng mức giảm độ bất thuần. Kết quả mô tả cách mô hình sử dụng dữ liệu, không chứng minh quan hệ nhân quả.

Nhóm dùng unittest để kiểm tra hàm xử lý và AppTest để thao tác trên giao diện. Kiểm thử tích hợp đối chiếu giá hiển thị với ba mô hình đã lưu. Các trường hợp tệp hỏng được tạo trong thư mục tạm hoặc mô phỏng tại bộ nạp. Kiểm tra bố cục bằng Chrome tách riêng với AppTest. Xem thêm [kiểm thử T54](../reports/member4/T54_web_consistency.md) và [kịch bản trình diễn](T68_demo_website.md).

## 7. Phân định đóng góp

| Thành viên | Phạm vi và bằng chứng |
|---|---|
| Châu Thành Phát (Q1Patrick) | Khung năm trang và điều hướng [T57](https://github.com/NguyenNhan72/AI_Nhom4/pull/2), biểu mẫu và kiểm tra ban đầu [T58](https://github.com/NguyenNhan72/AI_Nhom4/pull/5). Phần bổ sung cục bộ gồm xử lý tài nguyên, hoàn thiện bộ lọc và phân trang, responsive, kiểm thử và tài liệu website |
| Nhân | Tích hợp dữ liệu và mô hình thật vào năm trang qua [PR #19](https://github.com/NguyenNhan72/AI_Nhom4/pull/19), cập nhật cảnh báo và tài liệu. Lịch sử repo cũng ghi nhận các commit của Nhân về huấn luyện, đánh giá và phân tích đặc trưng |
| Diệp | Khảo sát và kiểm tra dữ liệu, notebook xử lý T22–T24 trong [PR #25](https://github.com/NguyenNhan72/AI_Nhom4/pull/25) |
| Băng | Thực nghiệm cây, kiểm tra kết quả, biểu đồ và đối chiếu web T54 trong [PR #24](https://github.com/NguyenNhan72/AI_Nhom4/pull/24) |
| Lạc | Theo phân công tại mục 7 của T06, phụ trách đánh giá và kiểm tra đầu vào dự đoán. Cần phân biệt phân công với tác giả từng commit trong lịch sử repo |

## 8. Nội dung slide cho phần website

| Slide | Nội dung ngắn trên màn hình | Gợi ý lời trình bày |
|---|---|---|
| 1. Nhà Sài Gòn | 18.632 tin · 22 khu vực · 7 đầu vào. Ảnh Tổng quan và bản đồ | “Từ tập tin rao ngày 30/09/2025, người dùng có thể khảo sát giá và ước tính giá rao cho một căn nhà.” |
| 2. Từ dữ liệu đến giao diện | Streamlit → kiểm tra đầu vào → Pipeline → giá và cảnh báo. CSV, JSON, mô hình lưu sẵn | “Dữ liệu và mô hình đã được chuẩn bị từ trước. Mỗi lần bấm dự đoán, ứng dụng tái sử dụng mô hình phù hợp.” |
| 3. Demo trực tiếp | Quận 7 · chung cư · 70 m² · 2 phòng ngủ · đường chính · có sổ | “Em giữ nguyên căn hộ, chỉ đổi mô hình để so sánh giá và kiểm tra cách tính đơn giá.” |
| 4. Kiểm chứng và giới hạn | Đối chiếu báo cáo, thử thiếu tệp, cảnh báo ngoại suy. Giá rao bán tại một thời điểm | “Mức sai số được tính trên tập kiểm thử. Với từng căn cụ thể, người dùng nên xem thêm các tin tương tự và cảnh báo.” |

Phần giải thích sâu về lựa chọn mô hình và độ quan trọng có thể nối tiếp bằng [slide T55 của Băng](../reports/member4/T55_slides_va_loi_thuyet_trinh.md).

## Phụ lục — Kết quả kiểm thử T66 ngày 27/12/2026

- Nền trước khi sửa tại `6a9fa0e` gồm 31 test đạt. Sau khi bổ sung 11 test, kết quả là 42 đạt, 0 thất bại, 0 lỗi, 0 bỏ qua.
- Môi trường cục bộ dùng Python 3.12.10, scikit-learn 1.8.0 và Streamlit 1.68.0. [requirements.txt](../requirements.txt) yêu cầu Streamlit từ 1.69.0. Cần chạy lại bộ test mới trên phiên bản đáp ứng yêu cầu trước khi nghiệm thu môi trường.
- Chrome headless đã mở Tổng quan, chuyển bằng liên kết sang Dự đoán giá, đi qua Phân tích, So sánh, Yếu tố ảnh hưởng và về Tổng quan ở 390, 768 và 1440 px. Không ghi nhận tràn ngang toàn trang ở các kích thước này. Bảng bản ghi tương tác cho phép cuộn trong khung.
- Cảnh báo khi chạy test gồm thiếu ngữ cảnh Streamlit, cache trong bộ nhớ khi chạy ngoài máy chủ và cảnh báo Seaborn sử dụng tham số Matplotlib sắp bị bỏ. Những cảnh báo này không làm test thất bại.

```powershell
.\.venv\Scripts\python.exe -X utf8 -B -m unittest discover -s tests -p 'test_*.py' -v
```

| File trong tests/ | Lớp và phương thức | Kết quả |
|---|---|---|
| [test_data.py](../tests/test_data.py) | `CleanTests.test_bad_rows_removed` | Đạt |
| [test_data.py](../tests/test_data.py) | `CleanTests.test_contract_check` | Đạt |
| [test_data.py](../tests/test_data.py) | `CleanTests.test_duplicates_and_values` | Đạt |
| [test_data.py](../tests/test_data.py) | `CleanTests.test_high_unit_price_kept_when_text_confirms` | Đạt |
| [test_data.py](../tests/test_data.py) | `ProcessedTests.test_split_and_no_leakage` | Đạt |
| [test_data.py](../tests/test_data.py) | `RuleTests.test_district` | Đạt |
| [test_data.py](../tests/test_data.py) | `RuleTests.test_legal_status` | Đạt |
| [test_models.py](../tests/test_models.py) | `EvaluateTests.test_cv_is_repeatable` | Đạt |
| [test_models.py](../tests/test_models.py) | `EvaluateTests.test_hand_calculated` | Đạt |
| [test_models.py](../tests/test_models.py) | `SavedModelTests.test_importance` | Đạt |
| [test_models.py](../tests/test_models.py) | `SavedModelTests.test_metadata_matches_contract` | Đạt |
| [test_models.py](../tests/test_models.py) | `SavedModelTests.test_metrics_file_matches_saved_models` | Đạt |
| [test_models.py](../tests/test_models.py) | `SavedModelTests.test_models_predict` | Đạt |
| [test_t45_visualize.py](../tests/test_t45_visualize.py) | `VisualizationTests.test_actual_vs_predicted` | Đạt |
| [test_t45_visualize.py](../tests/test_t45_visualize.py) | `VisualizationTests.test_eda_figures` | Đạt |
| [test_t45_visualize.py](../tests/test_t45_visualize.py) | `VisualizationTests.test_model_comparison` | Đạt |
| [test_t45_visualize.py](../tests/test_t45_visualize.py) | `VisualizationTests.test_tree_and_permutation` | Đạt |
| [test_t54_web_consistency.py](../tests/test_t54_web_consistency.py) | `WebConsistencyTests.test_insights_charts` | Đạt |
| [test_t54_web_consistency.py](../tests/test_t54_web_consistency.py) | `WebConsistencyTests.test_insights_tables` | Đạt |
| [test_t54_web_consistency.py](../tests/test_t54_web_consistency.py) | `WebConsistencyTests.test_model_comparison_charts` | Đạt |
| [test_t54_web_consistency.py](../tests/test_t54_web_consistency.py) | `WebConsistencyTests.test_model_comparison_table` | Đạt |
| [test_t58.py](../tests/test_t58.py) | `PageTests.test_all_pages_open` | Đạt |
| [test_t58.py](../tests/test_t58.py) | `PageTests.test_fields_follow_property_type` | Đạt |
| [test_t58.py](../tests/test_t58.py) | `PageTests.test_filter_without_match` | Đạt |
| [test_t58.py](../tests/test_t58.py) | `PageTests.test_map_matches_data` | Đạt |
| [test_t58.py](../tests/test_t58.py) | `PageTests.test_predict` | Đạt |
| [test_t58.py](../tests/test_t58.py) | `PredictTests.test_price` | Đạt |
| [test_t58.py](../tests/test_t58.py) | `PredictTests.test_similar` | Đạt |
| [test_t58.py](../tests/test_t58.py) | `PredictTests.test_warnings` | Đạt |
| [test_t58.py](../tests/test_t58.py) | `ValidationTests.test_invalid` | Đạt |
| [test_t58.py](../tests/test_t58.py) | `ValidationTests.test_valid` | Đạt |
| [test_t61_resources.py](../tests/test_t61_resources.py) | `ResourceTests.test_contract_violations` | Đạt |
| [test_t61_resources.py](../tests/test_t61_resources.py) | `ResourceTests.test_csv_missing_empty_bad_columns_and_values` | Đạt |
| [test_t61_resources.py](../tests/test_t61_resources.py) | `ResourceTests.test_json_missing_empty_invalid_and_wrong_type` | Đạt |
| [test_t61_resources.py](../tests/test_t61_resources.py) | `ResourceTests.test_model_failure_retry_cache_and_replacement` | Đạt |
| [test_t61_resources.py](../tests/test_t61_resources.py) | `ResourceTests.test_refresh_csv_and_json` | Đạt |
| [test_t66_streamlit.py](../tests/test_t66_streamlit.py) | `SiteTests.test_dashboard_matches_report_after_navigation` | Đạt |
| [test_t66_streamlit.py](../tests/test_t66_streamlit.py) | `SiteTests.test_filtered_paging_and_charts` | Đạt |
| [test_t66_streamlit.py](../tests/test_t66_streamlit.py) | `SiteTests.test_missing_model_does_not_block_other_models_or_importance` | Đạt |
| [test_t66_streamlit.py](../tests/test_t66_streamlit.py) | `SiteTests.test_missing_train_and_invalid_reports` | Đạt |
| [test_t66_streamlit.py](../tests/test_t66_streamlit.py) | `SiteTests.test_recover_empty_filter` | Đạt |
| [test_t66_streamlit.py](../tests/test_t66_streamlit.py) | `SiteTests.test_ui_prices_units_and_range_for_each_model` | Đạt |

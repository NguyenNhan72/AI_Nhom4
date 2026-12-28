import pandas as pd
import streamlit as st

from src.config import FIGURES_DIR
from src.evaluate import MODEL_NAMES
from ui_t57 import bar_chart, card, heading, note, resource_panel, row, show_chart, table, vn
from web_resources import read_bytes, report

with resource_panel(required=True):
    metrics = report("metrics")
scores = pd.DataFrame(metrics["models"]).T.rename(index=MODEL_NAMES)
baseline = metrics["baseline_mean"]

heading(
    "So sánh mô hình",
    f"Ba mô hình học trên cùng {vn(metrics['n_train'])} tin và chấm trên cùng {vn(metrics['n_test'])} tin chưa từng thấy.",
)
best_rmse, best_r2 = scores["test_rmse"].astype(float).idxmin(), scores["test_r2"].astype(float).idxmax()
if best_rmse == best_r2:
    note(f"{best_rmse} có hiệu suất tốt nhất: RMSE thấp nhất và R² cao nhất trên tập kiểm thử.")
else:
    note(f"{best_rmse} có RMSE thấp nhất, còn {best_r2} có R² cao nhất.")

row(card("Kết quả trên tập kiểm thử", table(
    ["Mô hình", "RMSE (tỷ đồng) ↓", "R² ↑", "Sai số trung vị (tỷ đồng) ↓", "RMSE cross-validation"],
    [[name, vn(s["test_rmse"], 2), vn(s["test_r2"], 3), vn(s["test_medae"], 2), vn(s["cv_rmse"], 2)]
     for name, s in scores.iterrows()]
    + [["Luôn đoán giá trung bình", vn(baseline["test_rmse"], 2), vn(round(baseline["test_r2"], 3) + 0.0, 3), vn(baseline["test_medae"], 2), "—"]],
)))

left, right = st.columns(2, gap="medium")
with left:
    show_chart("rmse", "Sai số RMSE", "Càng thấp càng tốt.", bar_chart(scores["test_rmse"].astype(float), "Tỷ đồng", 2))
with right:
    show_chart("r2", "Hệ số R²", "Càng gần 1 càng tốt.", bar_chart(scores["test_r2"].astype(float), "R²", 3))

row(card("Vì sao RMSE cao hơn sai số trung vị nhiều?",
         "<p>RMSE bình phương sai số nên vài bất động sản hàng trăm tỷ bị đoán lệch sẽ kéo con số lên rất mạnh. "
         "Sai số trung vị cho biết một nửa số tin bị lệch ít hơn mức đó, gần với trường hợp thường gặp hơn. "
         "R² bằng 0 nghĩa là không hơn gì luôn đoán giá trung bình, R² âm nghĩa là còn kém hơn.</p>"))

row(
    card("Linear Regression", "<p>Cộng ảnh hưởng của từng đặc trưng theo trọng số học được, trên log của giá.</p>"
         "<p><b>Ưu điểm:</b> đơn giản, đọc được hệ số.</p><p><b>Hạn chế:</b> không tự học được quan hệ cong và tương tác.</p>"),
    card("Polynomial Regression", "<p>Thêm bình phương và tích của các đặc trưng rồi dùng hồi quy tuyến tính (bậc 2).</p>"
         "<p><b>Ưu điểm:</b> mô tả được quan hệ phi tuyến.</p><p><b>Hạn chế:</b> dễ đoán phi lý ngoài phạm vi dữ liệu, bậc cao dễ overfitting.</p>"),
    card("Decision Tree", "<p>Chia nhà đất thành các nhóm bằng những câu hỏi có/không, lấy giá đại diện của mỗi nhóm.</p>"
         "<p><b>Ưu điểm:</b> tự học tương tác, dễ giải thích.</p><p><b>Hạn chế:</b> kết quả nhảy bậc, dễ overfitting nếu cây quá sâu.</p>"),
)

with st.container(key="sg-box-actual"):
    st.html("<h2>Giá thật và giá dự đoán</h2><p>Mỗi chấm là một tin kiểm thử. Chấm càng gần đường đứt nét thì đoán càng đúng.</p>")
    with resource_panel():
        st.image(read_bytes(FIGURES_DIR / "model_actual_vs_predicted.png"), width="stretch")

import pandas as pd
import streamlit as st

from src.evaluate import MODEL_NAMES
from src.importance import district_ratio
from src.visualize import LABELS
from ui_t57 import bar_chart, card, heading, note, resource_panel, row, show_chart, table, vn
from web_resources import ResourceError, model, report

MEANING = {
    "area": "Nhà rộng hơn thì đắt hơn, nhưng giá mỗi m² giảm dần.",
    "district": "Đại diện cho vị trí: gần trung tâm, hạ tầng, tiện ích.",
    "width": "Mặt đất rộng dễ xây và kinh doanh. Cũng giúp nhận ra chung cư (ghi 0).",
    "bedrooms": "Cho biết quy mô nhà. Cũng giúp nhận ra đất (ghi 0).",
    "property_type": "Đất, nhà riêng và chung cư có mặt bằng giá khác nhau.",
    "frontage": "Mặt tiền hay trong hẻm. Hơn một phần ba số tin không ghi rõ.",
    "legal_status": "Tình trạng sổ. Hơn một nửa số tin không ghi rõ.",
}

with resource_panel(required=True):
    data = report("feature_importance")
tree = pd.DataFrame(data["decision_tree_importance"]).set_index("feature")["importance"] * 100
perm = pd.DataFrame({name: {r["feature"]: r["mean"] for r in rows}
                     for name, rows in data["permutation_importance"].items()}).loc[tree.index]

leaders = perm.idxmax().unique()
heading("Yếu tố ảnh hưởng", "Mô hình dựa vào thông tin nào nhiều nhất khi dự đoán giá?")
if len(leaders) == 1:
    note(f"{LABELS[leaders[0]]} là yếu tố quan trọng nhất ở cả ba mô hình.")

left, right = st.columns([1, 1.2], gap="medium")
with left:
    show_chart("tree", "Top 5 của Decision Tree", "Phần giảm sai số mà mỗi đặc trưng mang lại khi cây chia nhánh.",
               bar_chart(tree.head(5).rename(LABELS), "% tổng mức giảm sai số", 1))
with right:
    row(card("Ý nghĩa thực tế", table(["Hạng", "Đặc trưng", "Ý nghĩa"], [
        [str(i), LABELS[f], MEANING[f]] for i, f in enumerate(tree.head(5).index, 1)])))

row(card("Permutation importance ở ba mô hình",
         "<p>Xáo trộn một cột rồi xem sai số trung vị trên tập kiểm thử tăng bao nhiêu tỷ đồng. Tăng càng nhiều, mô hình càng phụ thuộc vào cột đó.</p>"
         + table(["Đặc trưng", *(MODEL_NAMES[m] for m in perm)],
                 [[LABELS[f], *(vn(v, 2) for v in values)] for f, values in perm.iterrows()])))

with resource_panel():
    try:
        ratios = district_ratio(model("linear_regression"))
    except (AttributeError, KeyError, IndexError, TypeError, ValueError) as exc:
        raise ResourceError("Không đọc được hệ số khu vực của Linear Regression.") from exc
    show_chart("ratio", "Giá theo khu vực so với Quận 7", "Từ hệ số của Linear Regression, khi các yếu tố khác như nhau. Quận 7 bằng 1.",
               bar_chart(ratios, "Số lần", 2))
row(
    card("Mặt tiền và pháp lý", "<p>Hai yếu tố này gần như không ảnh hưởng trong dữ liệu, nhiều khả năng vì rất nhiều tin không ghi rõ. "
         "Không nên kết luận rằng chúng không ảnh hưởng đến giá thật.</p>"),
    card("Quan trọng không phải là nguyên nhân", "<p>Điểm quan trọng cho biết mô hình dựa vào đâu để đoán, không chứng minh yếu tố đó làm giá tăng. "
         "Ví dụ, Quận 1 đắt vì vị trí và hạ tầng đi kèm, những thứ không có trong dữ liệu.</p>"),
)

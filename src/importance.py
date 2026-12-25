"""Mức quan trọng của từng đặc trưng. Chạy: python -m src.importance

- Decision Tree importance: phần giảm sai số mà mỗi đặc trưng mang lại khi cây chia nhánh.
- Permutation importance: xáo trộn một cột của tập test rồi xem sai số tăng bao nhiêu.
  Chỉ để giải thích mô hình đã chốt, không dùng để chỉnh mô hình.
"""
import json

import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance

from src.config import CATEGORICAL_FEATURES, FEATURES, FIGURES_DIR, RANDOM_STATE, ROOT_DIR
from src.data_loader import load_split
from src.evaluate import MODEL_NAMES, load_models

IMPORTANCE_FILE = ROOT_DIR / "reports" / "feature_importance.json"


def original_feature(column):
    """'num__area' -> 'area', 'cat__district_Quận 1' -> 'district'."""
    name = column.split("__", 1)[1]
    return next((c for c in CATEGORICAL_FEATURES if name.startswith(c + "_")), name)


def tree_importance(model):
    """Cộng gộp các cột one-hot về đặc trưng gốc; tổng bằng 1."""
    preprocessor, tree = model.regressor_[0], model.regressor_[-1]
    values = pd.Series(tree.feature_importances_, index=preprocessor[-1].get_feature_names_out())
    return values.groupby(original_feature).sum().sort_values(ascending=False)


def permutation(model, X, y):
    """Sai số tuyệt đối trung vị tăng bao nhiêu tỷ khi xáo trộn từng cột.

    Không đo bằng RMSE: xáo trộn tạo ra nhà không có thật (đất có phòng ngủ), mô hình đa thức
    đoán giá phi lý cho vài dòng đó và chúng lấn át cả kết quả.
    """
    res = permutation_importance(model, X, y, scoring="neg_median_absolute_error",
                                 n_repeats=20, random_state=RANDOM_STATE)
    table = pd.DataFrame({"mean": res.importances_mean, "std": res.importances_std}, index=FEATURES)
    return table.sort_values("mean", ascending=False)


def district_ratio(model, reference="Quận 7"):
    """Giá mỗi khu vực gấp mấy lần khu vực gốc, khi các yếu tố khác như nhau (chỉ cho Linear Regression).

    Mô hình học log(giá) nên exp của hiệu hai hệ số là số lần chênh lệch.
    """
    preprocessor, linear = model.regressor_[0], model.regressor_[-1]
    coef = pd.Series(linear.coef_, index=preprocessor[-1].get_feature_names_out()).filter(like="cat__district_")
    coef.index = coef.index.str.removeprefix("cat__district_")
    return np.exp(coef - coef[reference]).sort_values(ascending=False)


def main():
    from src import visualize

    models = load_models()
    X_test, y_test = load_split("test")
    tree = tree_importance(models["decision_tree"])
    perm = {name: permutation(model, X_test, y_test) for name, model in models.items()}

    result = {
        "decision_tree_importance": [{"feature": f, "importance": float(v)} for f, v in tree.items()],
        "permutation_metric": "medae",
        "permutation_unit": "tỷ đồng",
        "permutation_importance": {
            name: [{"feature": f, "mean": float(r["mean"]), "std": float(r["std"])} for f, r in table.iterrows()]
            for name, table in perm.items()
        },
    }
    IMPORTANCE_FILE.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    for file, fig in {
        "importance_tree": visualize.tree_importance_bars(tree),
        "importance_permutation": visualize.permutation_bars({MODEL_NAMES[n]: t for n, t in perm.items()}),
    }.items():
        fig.savefig(FIGURES_DIR / f"{file}.png", dpi=130, facecolor="white")

    print("Decision Tree:", tree.round(3).to_dict())
    for name, table in perm.items():
        print(f"{name}:", table["mean"].round(2).to_dict())


if __name__ == "__main__":
    main()

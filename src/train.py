"""Chọn cấu hình bằng cross-validation trên tập train rồi lưu ba mô hình.

Chạy từ thư mục gốc: python -m src.train   (khoảng 2-3 phút)
File này không đọc tập test.
"""
import json
from datetime import datetime

import joblib
import numpy as np
import sklearn
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor, make_column_selector
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from sklearn.tree import DecisionTreeRegressor

from src.config import (CATEGORICAL_FEATURES, FEATURES, MODELS_DIR, NUMERIC_FEATURES, RANDOM_STATE,
                        ROOT_DIR, TARGET)
from src.data_loader import load_split
from src.evaluate import cv_scores, kfold
from src.preprocessing import build_preprocessor

CV_FILE = ROOT_DIR / "reports" / "cv_results.json"
JOBS = 3    # số tiến trình song song; tăng lên thì nhanh hơn nhưng tốn RAM hơn

DEGREES = [2, 3]
TREE_GRID = {
    "max_depth": [8, 12, 16, 20, None],
    "min_samples_split": [2, 20, 50],
    "min_samples_leaf": [1, 5, 10, 20],
}
# Cột được sinh đa thức: nhờ tích chéo, mỗi quận và mỗi loại nhà có mức tăng giá theo diện tích riêng.
POLY_COLUMNS = r"^(?:num__|cat__district|cat__property_type)"


def on_log_price(pipeline):
    """Mô hình học log(giá), khi dự đoán tự đổi ngược về tỷ đồng."""
    return TransformedTargetRegressor(pipeline, func=np.log, inverse_func=np.exp)


def linear_model():
    return on_log_price(make_pipeline(build_preprocessor(), LinearRegression()))


def polynomial_model(degree, columns=POLY_COLUMNS):
    expand = ColumnTransformer(
        [("poly", PolynomialFeatures(degree, include_bias=False), make_column_selector(columns))],
        remainder="passthrough",
    )
    return on_log_price(make_pipeline(build_preprocessor(), expand, LinearRegression()))


def tree_model(**params):
    return on_log_price(make_pipeline(
        build_preprocessor(), DecisionTreeRegressor(random_state=RANDOM_STATE, **params)))


def choose_degree(X, y):
    """Trả về bậc có CV RMSE nhỏ nhất và điểm của từng bậc."""
    scores = {d: cv_scores(polynomial_model(d), X, y, n_jobs=JOBS) for d in DEGREES}
    return min(scores, key=lambda d: scores[d]["cv_rmse"]), scores


def choose_tree_params(X, y):
    prefix = "regressor__decisiontreeregressor__"
    grid = GridSearchCV(tree_model(), {prefix + k: v for k, v in TREE_GRID.items()}, cv=kfold(),
                        scoring="neg_root_mean_squared_error", refit=False, n_jobs=JOBS)
    grid.fit(X, y)
    return {k.removeprefix(prefix): v for k, v in grid.best_params_.items()}


def build_metadata(X):
    """Thông tin cho website, định dạng theo docs/data_contract.md mục 6.1."""
    ranges = {}
    for col in NUMERIC_FEATURES:
        used = X.loc[X[col] > 0, col]   # 0 là "không áp dụng"
        ranges[col] = {"min": float(used.min()), "max": float(used.max())}
    return {
        "target": TARGET,
        "target_unit": "tỷ đồng",
        "features": FEATURES,
        "ranges": ranges,
        "categories": {col: sorted(X[col].unique()) for col in CATEGORICAL_FEATURES},
        "n_train": len(X),
        "sklearn_version": sklearn.__version__,
        "trained_at": datetime.now().isoformat(timespec="seconds"),
    }


def save_json(data, path):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def main():
    X, y = load_split("train")
    degree, degree_scores = choose_degree(X, y)
    tree_params = choose_tree_params(X, y)

    models = {
        "linear_regression": (linear_model(), {}),
        "polynomial_regression": (polynomial_model(degree), {"degree": degree}),
        "decision_tree": (tree_model(**tree_params), tree_params),
    }
    results = {}
    MODELS_DIR.mkdir(exist_ok=True)
    for name, (model, config) in models.items():
        scores = degree_scores[degree] if name == "polynomial_regression" else cv_scores(model, X, y, JOBS)
        results[name] = {"config": config, **scores}
        joblib.dump(model.fit(X, y), MODELS_DIR / f"{name}.pkl", compress=3)
        print(f"{name:22} {config}  CV RMSE {scores['cv_rmse']:.2f} tỷ, CV R2 {scores['cv_r2']:.3f}")

    save_json({"unit": "tỷ đồng", "models": results,
               "polynomial_degrees": {str(d): s for d, s in degree_scores.items()}}, CV_FILE)
    save_json(build_metadata(X), MODELS_DIR / "metadata.json")


if __name__ == "__main__":
    main()

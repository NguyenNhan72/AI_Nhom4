"""Đánh giá mô hình: RMSE (tỷ đồng), R2 và cross-validation.

Chấm ba mô hình đã lưu trên tập test: python -m src.evaluate
Chỉ chạy bước này sau khi đã chốt cấu hình bằng src.train, không quay lại chỉnh mô hình theo điểm test.
"""
import json

import joblib
import numpy as np
from sklearn.metrics import mean_squared_error, median_absolute_error, r2_score
from sklearn.model_selection import KFold, cross_validate

from src.config import FIGURES_DIR, MODELS_DIR, RANDOM_STATE, ROOT_DIR
from src.data_loader import load_split

METRICS_FILE = ROOT_DIR / "reports" / "metrics.json"
MODEL_NAMES = {
    "linear_regression": "Linear Regression",
    "polynomial_regression": "Polynomial Regression",
    "decision_tree": "Decision Tree",
}

SCORING = {"rmse": "neg_root_mean_squared_error", "r2": "r2", "medae": "neg_median_absolute_error"}


def kfold():
    """5 fold cố định, để mọi cấu hình được so trên cùng cách chia."""
    return KFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)


def rmse(y_true, y_pred):
    """Căn bậc hai của trung bình bình phương sai số (cùng đơn vị với giá, tỷ đồng)."""
    return float(np.sqrt(mean_squared_error(y_true, y_pred)))


def evaluate_model(y_true, y_pred):
    return {
        "rmse": rmse(y_true, y_pred),
        "r2": float(r2_score(y_true, y_pred)),
        "medae": float(median_absolute_error(y_true, y_pred)),
    }


def cv_scores(model, X, y, n_jobs=None):
    """Cross-validation trên tập train.

    train_rmse thấp hơn cv_rmse nhiều là dấu hiệu overfitting. cv_medae là sai số tuyệt đối
    trung vị: ít bị vài bất động sản giá hàng trăm tỷ chi phối như RMSE.
    """
    res = cross_validate(model, X, y, cv=kfold(), scoring=SCORING, return_train_score=True, n_jobs=n_jobs)
    return {
        "train_rmse": float(-res["train_rmse"].mean()),
        "cv_rmse": float(-res["test_rmse"].mean()),
        "cv_rmse_std": float(res["test_rmse"].std()),
        "cv_r2": float(res["test_r2"].mean()),
        "cv_medae": float(-res["test_medae"].mean()),
    }


def load_models():
    return {name: joblib.load(MODELS_DIR / f"{name}.pkl") for name in MODEL_NAMES}


def final_metrics(models, X_train, y_train, X_test, y_test, cv_results):
    """Gộp điểm CV và điểm test, định dạng theo docs/data_contract.md mục 6.2."""
    def on_test(pred):
        return {f"test_{k}": v for k, v in evaluate_model(y_test, pred).items()}

    result = {
        "unit": "tỷ đồng",
        "n_train": len(X_train),
        "n_test": len(X_test),
        # Mốc so sánh: luôn đoán giá trung bình của tập train.
        "baseline_mean": on_test(np.full(len(y_test), y_train.mean())),
        "models": {},
    }
    for name, model in models.items():
        cv = cv_results["models"][name]
        result["models"][name] = {
            "config": cv["config"],
            "train_rmse": rmse(y_train, model.predict(X_train)),
            **{k: cv[k] for k in ("cv_rmse", "cv_r2", "cv_medae")},
            **on_test(model.predict(X_test)),
        }
    return result


def main():
    from src import visualize   # chỉ cần khi vẽ hình

    cv_file = ROOT_DIR / "reports" / "cv_results.json"
    if not cv_file.exists():
        raise FileNotFoundError(f"Chưa có {cv_file}. Chạy: python -m src.train")
    X_train, y_train = load_split("train")
    X_test, y_test = load_split("test")
    models = load_models()
    metrics = final_metrics(models, X_train, y_train, X_test, y_test,
                            json.loads(cv_file.read_text(encoding="utf-8")))
    METRICS_FILE.write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    predictions = {MODEL_NAMES[name]: model.predict(X_test) for name, model in models.items()}
    for file, fig in {
        "model_comparison": visualize.model_comparison(metrics, MODEL_NAMES),
        "model_actual_vs_predicted": visualize.actual_vs_predicted(y_test, predictions),
    }.items():
        fig.savefig(FIGURES_DIR / f"{file}.png", dpi=130, facecolor="white")

    print(f"{'mốc: giá trung bình':22} test RMSE {metrics['baseline_mean']['test_rmse']:.2f}")
    for name, m in metrics["models"].items():
        print(f"{name:22} test RMSE {m['test_rmse']:.2f} tỷ, R2 {m['test_r2']:.3f}, "
              f"sai số trung vị {m['test_medae']:.2f} tỷ")


if __name__ == "__main__":
    main()

"""Đánh giá mô hình: RMSE (tỷ đồng), R2 và cross-validation."""
import numpy as np
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_validate

from src.config import RANDOM_STATE

SCORING = {"rmse": "neg_root_mean_squared_error", "r2": "r2", "medae": "neg_median_absolute_error"}


def kfold():
    """5 fold cố định, để mọi cấu hình được so trên cùng cách chia."""
    return KFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)


def rmse(y_true, y_pred):
    """Căn bậc hai của trung bình bình phương sai số (cùng đơn vị với giá, tỷ đồng)."""
    return float(np.sqrt(mean_squared_error(y_true, y_pred)))


def evaluate_model(y_true, y_pred):
    return {"rmse": rmse(y_true, y_pred), "r2": float(r2_score(y_true, y_pred))}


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

"""Danh gia mo hinh: RMSE, R2."""
import numpy as np
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_val_score

from src.config import RANDOM_STATE


def rmse(y_true, y_pred):
    """Can bac hai cua trung binh binh phuong sai so (cung don vi voi gia, ty dong)."""
    return float(np.sqrt(mean_squared_error(y_true, y_pred)))


def evaluate_model(y_true, y_pred):
    """Tra ve dict gom RMSE va R2 cua mot mo hinh."""
    return {"rmse": rmse(y_true, y_pred), "r2": float(r2_score(y_true, y_pred))}


def cv_scores(model, X, y, n_splits=5):
    """Cross-validation KFold (shuffle, random_state chung) tren tap train.

    Tra ve dict gom RMSE va R2 trung binh qua cac fold.
    """
    cv = KFold(n_splits=n_splits, shuffle=True, random_state=RANDOM_STATE)
    neg_rmse = cross_val_score(model, X, y, cv=cv, scoring="neg_root_mean_squared_error")
    r2 = cross_val_score(model, X, y, cv=cv, scoring="r2")
    return {"cv_rmse": float(-neg_rmse.mean()), "cv_r2": float(r2.mean())}

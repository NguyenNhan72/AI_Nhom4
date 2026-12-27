"""Đọc tài nguyên cho Streamlit theo T06. Chỉ nạp mô hình đã bàn giao trong repo."""

import json
import math
from io import BytesIO

import joblib
import numpy as np
import pandas as pd
import streamlit as st

from src.clean_data import DISTRICTS, MAX_UNIT_PRICE
from src.config import (CATEGORICAL_FEATURES, DATA_PROCESSED, FEATURES, MODELS_DIR,
                        NUMERIC_FEATURES, ROOT_DIR, TARGET)
from src.data_loader import check_processed
from src.evaluate import MODEL_NAMES

TRAIN = DATA_PROCESSED / "train.csv"
REPORTS = ROOT_DIR / "reports"
CATEGORIES = {
    "district": DISTRICTS,
    "property_type": set(MAX_UNIT_PRICE),
    "frontage": {"Không rõ", "Đường chính", "Trong hẻm"},
    "legal_status": {"Không rõ", "Có sổ", "Chưa có sổ riêng"},
}


class ResourceError(Exception):
    """Thông báo an toàn để hiển thị, không đưa đường dẫn máy hoặc traceback lên web."""


def read_bytes(path):
    # Khóa cache là nội dung, nên thay file cùng tên hoặc xóa file đều có hiệu lực.
    try:
        content = path.read_bytes()
    except FileNotFoundError as exc:
        raise ResourceError(f"Thiếu tệp {path.name}. Vui lòng kiểm tra lại bộ tệp của nhóm.") from exc
    except OSError as exc:
        raise ResourceError(f"Không đọc được {path.name}. Hãy kiểm tra quyền truy cập.") from exc
    if not content.strip():
        raise ResourceError(f"Tệp {path.name} rỗng. Cần bản có dữ liệu.")
    return content


def train_data():
    return _train(read_bytes(TRAIN))


@st.cache_data(max_entries=2, show_spinner=False)
def _train(content):
    try:
        df = pd.read_csv(BytesIO(content), encoding="utf-8-sig")
        if df.empty:
            raise ResourceError("train.csv không có bản ghi.")
        check_processed(df)
        if not isinstance(df.index, pd.RangeIndex):
            raise ValueError
        for key in NUMERIC_FEATURES + [TARGET]:
            if df[key].dtype == bool or not np.isfinite(df[key].dropna()).all():
                raise ValueError
        if not df.area.between(10, 10000).all() or not df.price.between(.1, 1000).all():
            raise ValueError
        for key in CATEGORICAL_FEATURES:
            if not df[key].isin(CATEGORIES[key]).all():
                raise ValueError
        for key, kind, upper in (("width", "Căn hộ chung cư", 100), ("bedrooms", "Đất", 20)):
            hidden = df.property_type == kind
            values = df.loc[~hidden, key].dropna()
            if not df.loc[hidden, key].eq(0).all() or not values.between(1, upper).all():
                raise ValueError
            if key == "bedrooms" and (values % 1 != 0).any():
                raise ValueError
    except (ValueError, TypeError, OverflowError) as exc:
        raise ResourceError("train.csv sai định dạng, thiếu cột hoặc có giá trị không hợp lệ theo T06.") from exc
    return df


def _number(x):
    return type(x) in (int, float) and math.isfinite(x)


def _metadata(data):
    if data["features"] != FEATURES or data["target"] != TARGET or data["target_unit"] != "tỷ đồng":
        raise ValueError
    for key in CATEGORICAL_FEATURES:
        choices = data["categories"][key]
        if not isinstance(choices, list) or not choices or not all(isinstance(x, str) and x.strip() for x in choices):
            raise ValueError
        if not set(choices) <= CATEGORIES[key] or len(set(choices)) != len(choices):
            raise ValueError
        if key in ("frontage", "legal_status") and "Không rõ" not in choices:
            raise ValueError
    for key in NUMERIC_FEATURES:
        limits = data["ranges"][key]
        low, high = limits["min"], limits["max"]
        if not (_number(low) and _number(high) and 0 < low <= high):
            raise ValueError


def _metrics(data):
    if data["unit"] != "tỷ đồng" or set(data["models"]) != set(MODEL_NAMES):
        raise ValueError
    for key in ("n_train", "n_test"):
        if type(data[key]) is not int or data[key] <= 0:
            raise ValueError
    for name in [None, *MODEL_NAMES]:
        scores = data["models"][name] if name else data["baseline_mean"]
        keys = ["test_rmse", "test_medae", "test_r2"]
        if name:
            keys.append("cv_rmse")
        for key in keys:
            value = scores[key]
            if not _number(value) or (value > 1 if key == "test_r2" else value < 0):
                raise ValueError


def _importance(data):
    perm = data["permutation_importance"]
    if data["permutation_metric"] != "medae" or data["permutation_unit"] != "tỷ đồng" or set(perm) != set(MODEL_NAMES):
        raise ValueError
    tree = data["decision_tree_importance"]
    for rows in [tree, *perm.values()]:
        if not isinstance(rows, list) or len(rows) != len(FEATURES) or {r["feature"] for r in rows} != set(FEATURES):
            raise ValueError
        for row in rows:
            if rows is tree:
                if not _number(row["importance"]) or not 0 <= row["importance"] <= 1:
                    raise ValueError
            elif not _number(row["mean"]) or not _number(row["std"]) or row["std"] < 0:
                raise ValueError
    tree.sort(key=lambda r: -r["importance"])  # Giữ thứ tự báo cáo khi bằng điểm.


def report(name):
    folder = MODELS_DIR if name == "metadata" else REPORTS
    return _json(name, read_bytes(folder / f"{name}.json"))


@st.cache_data(max_entries=6, show_spinner=False)
def _json(name, content):
    try:
        data = json.loads(content.decode("utf-8-sig"))
    except (ValueError, RecursionError) as exc:
        raise ResourceError(f"{name}.json không phải JSON UTF-8 hợp lệ.") from exc
    try:
        if not isinstance(data, dict):
            raise ValueError
        validators = {"metadata": _metadata, "metrics": _metrics, "feature_importance": _importance}
        validators[name](data)
    except (KeyError, TypeError, ValueError, OverflowError, AttributeError) as exc:
        raise ResourceError(f"{name}.json thiếu trường hoặc có dữ liệu không đúng quy định T06.") from exc
    return data


def model(name):
    if name not in MODEL_NAMES:
        raise ResourceError("Mô hình không nằm trong danh sách của nhóm.")
    return _model(name, read_bytes(MODELS_DIR / f"{name}.pkl"))


@st.cache_resource(max_entries=3, show_spinner=False)
def _model(name, content):
    # Một mô hình lỗi không chặn hai lựa chọn còn lại. Không cache lần nạp thất bại.
    try:
        estimator = joblib.load(BytesIO(content))
        if not callable(getattr(estimator, "predict", None)):
            raise TypeError
    except Exception as exc:
        raise ResourceError(f"Không tải được {MODEL_NAMES[name]}. Kiểm tra tệp mô hình và phiên bản scikit-learn.") from exc
    return estimator

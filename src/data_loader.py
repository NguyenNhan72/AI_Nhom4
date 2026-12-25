"""Đọc dữ liệu gốc và train/test, kiểm tra đủ cột theo docs/data_contract.md."""
import pandas as pd

from src.config import CATEGORICAL_FEATURES, DATA_PROCESSED, DATA_RAW, FEATURES, NUMERIC_FEATURES, TARGET

RAW_FILES = ("data_public.csv", "dataset3.zip")
RAW_COLUMNS = ["Title", "Price", "Area", "Location", "Property Type",
               "Width", "Bedrooms", "Position", "Description"]


def load_raw():
    """Đọc file Kaggle trong data/raw (file .csv, hoặc file .zip chứa đúng một .csv)."""
    for name in RAW_FILES:
        path = DATA_RAW / name
        if path.exists():
            df = pd.read_csv(path)
            missing = set(RAW_COLUMNS) - set(df.columns)
            if missing:
                raise ValueError(f"{path} thiếu cột: {sorted(missing)}")
            return df
    raise FileNotFoundError(
        f"Không thấy {' hoặc '.join(RAW_FILES)} trong {DATA_RAW}. "
        "Tải tại https://www.kaggle.com/datasets/cnglmph/ho-chi-minh-city-real-estate-data-2025"
    )


def check_processed(df):
    """Báo lỗi nếu bảng đã xử lý không đúng Data Contract."""
    if list(df.columns) != FEATURES + [TARGET]:
        raise ValueError(f"Cột phải là {FEATURES + [TARGET]}, đang có {list(df.columns)}")
    for col in NUMERIC_FEATURES + [TARGET]:
        if not pd.api.types.is_numeric_dtype(df[col]):
            raise ValueError(f"Cột {col} phải là số")
    # Chỉ width và bedrooms được phép thiếu, vì Pipeline sẽ điền median của tập train.
    required = ["area", TARGET] + CATEGORICAL_FEATURES
    if df[required].isna().any().any():
        raise ValueError(f"Các cột {required} không được thiếu giá trị")
    return df


def load_split(name):
    """Đọc 'train' hoặc 'test', trả về X, y."""
    path = DATA_PROCESSED / f"{name}.csv"
    if not path.exists():
        raise FileNotFoundError(f"Chưa có {path}. Chạy: python -m src.clean_data")
    df = check_processed(pd.read_csv(path))
    return df[FEATURES], df[TARGET]

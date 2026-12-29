"""
Tiền xử lý dữ liệu dùng chung cho cả ba mô hình Machine Learning.
Các bước:
1. Điền giá trị thiếu bằng median theo property_type.
2. Log Transformation cho các biến số.
3. StandardScaler để chuẩn hóa dữ liệu số.
4. One-Hot Encoding cho dữ liệu phân loại.
Tất cả các bước học thông tin từ Train thông qua fit().
"""

import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler
from src.config import CATEGORICAL_FEATURES, NUMERIC_FEATURES

# Hai cột cần xử lý giá trị thiếu
IMPUTED = ["width", "bedrooms"]

# Điền giá trị thiếu bằng median của cùng loại bất động sản
class TypeMedianImputer(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None):
        self.medians_ = X.groupby("property_type")[IMPUTED].median()
        return self

    def transform(self, X):
        X = X.copy()

        for col in IMPUTED:
            X[col] = X[col].fillna(
                X["property_type"].map(self.medians_[col])
            )

        return X


def build_preprocessor(log=True):
    # Chuẩn hóa dữ liệu số
    scale = StandardScaler()

    # Log Transformation nếu được bật
    if log:
        scale = make_pipeline(
            FunctionTransformer(
                np.log1p,
                feature_names_out="one-to-one"
            ),
            StandardScaler()
        )

    # Xử lý riêng dữ liệu số và dữ liệu phân loại
    columns = ColumnTransformer(
        transformers=[
            ("num", scale, NUMERIC_FEATURES),

            ("cat", OneHotEncoder(
                handle_unknown="ignore",
                sparse_output=False
            ), CATEGORICAL_FEATURES)
        ]
    )

    # Kết hợp thành một Pipeline hoàn chỉnh
    preprocessor = make_pipeline(
        TypeMedianImputer(),
        columns.set_output(transform="pandas")
    )

    return preprocessor
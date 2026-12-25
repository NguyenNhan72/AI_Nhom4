"""Bước tiền xử lý dùng chung cho cả ba mô hình.

Luôn đặt trong Pipeline cùng mô hình: khi gọi fit(X_train, y_train) thì median, trung bình,
độ lệch chuẩn và danh mục chỉ được học từ tập train, nên không rò rỉ thông tin tập test.
"""
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.config import CATEGORICAL_FEATURES, NUMERIC_FEATURES

IMPUTED = ["width", "bedrooms"]


class TypeMedianImputer(BaseEstimator, TransformerMixin):
    """Điền ô thiếu bằng median của cùng loại bất động sản.

    Không dùng median chung vì hơn nửa dữ liệu là đất (0 phòng ngủ): median chung bằng 0,
    căn hộ thiếu số phòng sẽ bị hiểu thành "không có phòng ngủ".
    """

    def fit(self, X, y=None):
        self.medians_ = X.groupby("property_type")[IMPUTED].median()
        return self

    def transform(self, X):
        X = X.copy()
        for col in IMPUTED:
            X[col] = X[col].fillna(X["property_type"].map(self.medians_[col]))
        return X


def build_preprocessor():
    """Điền ô thiếu, chuẩn hóa cột số, one-hot cột phân loại (giá trị lạ thành toàn số 0)."""
    return make_pipeline(
        TypeMedianImputer(),
        ColumnTransformer([
            ("num", StandardScaler(), NUMERIC_FEATURES),
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL_FEATURES),
        ]),
    )

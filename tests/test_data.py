"""Chạy từ thư mục dự án: python -m unittest discover -s tests"""

import unittest

import numpy as np
import pandas as pd

from src.clean_data import clean, district, legal_status
from src.config import DATA_PROCESSED, FEATURES, TARGET
from src.data_loader import check_processed, load_split
from src.preprocessing import build_preprocessor

GOOD = {"Title": "Bán nhà", "Price": 5000.0, "Area": 50.0, "Location": "Đường A, Phường B, Quận 7, TP. Hồ Chí Minh",
        "Property Type": "Nhà riêng", "Width": 4.0, "Bedrooms": 3.0, "Position": "Trong hẻm",
        "Description": "Giá 5 tỷ, sổ hồng riêng"}


def raw(*changes):
    return pd.DataFrame([{**GOOD, **c} for c in changes])


class RuleTests(unittest.TestCase):
    def test_district(self):
        cases = {
            "Phường X, Quận 7, TP. Hồ Chí Minh": "Quận 7",
            "Phường X, Quận 2 (Cũ), TP. Hồ Chí Minh": "Thành phố Thủ Đức",
            "Phường X, TP. Hồ Chí Minh(Mới)": None,
            "Phường X, TP. Hồ Chí Minh": None,
        }
        for location, expected in cases.items():
            with self.subTest(location=location):
                self.assertEqual(district(location), expected)

    def test_legal_status(self):
        cases = {"Nhà chưa có sổ": "Chưa có sổ riêng", "Sổ hồng riêng": "Có sổ",
                 "Sổ riêng, không vi bằng": "Có sổ", "Ký HĐMB": "Chưa có sổ riêng", "": "Không rõ"}
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(legal_status(text), expected)


class CleanTests(unittest.TestCase):
    def rows(self, change):
        return len(clean(raw(change))[0])

    def test_bad_rows_removed(self):
        self.assertEqual(self.rows({}), 1)
        for change in ({"Price": 0}, {"Area": np.nan}, {"Area": 5}, {"Property Type": "Khách sạn"},
                       {"Price": 50000.0}, {"Price": 500000.0},             # tin ghi 5 tỷ: sai 10, 100 lần
                       {"Price": 60000.0, "Description": ""}):              # 1.200 triệu/m², không ai xác nhận
            with self.subTest(change=change):
                self.assertEqual(self.rows(change), 0)

    def test_high_unit_price_kept_when_text_confirms(self):
        self.assertEqual(self.rows({"Price": 60000.0, "Description": "giá 60 tỷ"}), 1)

    def test_duplicates_and_values(self):
        out, log = clean(raw({}, {"Title": "Đăng lại"}, {"Location": "Quận 7, TP. Hồ Chí Minh"}, {"Property Type": "Đất", "Bedrooms": 9},
                             {"Property Type": "Căn hộ chung cư", "Width": 8, "Position": None},
                             {"Width": 500, "Bedrooms": 99}))
        self.assertEqual(log["rows"].tolist()[-3:], [6, 5, 4])
        self.assertEqual(out["price"].tolist(), [5.0] * 4)
        self.assertEqual(out.loc[1, "bedrooms"], 0)
        self.assertEqual((out.loc[2, "width"], out.loc[2, "frontage"]), (0, "Không rõ"))
        self.assertTrue(out.loc[3, ["width", "bedrooms"]].isna().all())

    def test_contract_check(self):
        out, _ = clean(raw({}))
        with self.assertRaises(ValueError):
            check_processed(out.drop(columns="width"))
        with self.assertRaises(ValueError):
            check_processed(out.assign(district=None))


@unittest.skipUnless((DATA_PROCESSED / "train.csv").exists(), "chưa chạy src.clean_data")
class ProcessedTests(unittest.TestCase):
    def test_split_and_no_leakage(self):
        X_train, y_train = load_split("train")
        X_test, y_test = load_split("test")
        self.assertEqual((len(X_train), len(X_test)), (14905, 3727))
        both = pd.concat([X_train.assign(price=y_train), X_test.assign(price=y_test)])
        self.assertFalse(both.duplicated().any(), "một tin nằm ở cả train và test")
        self.assertNotIn(TARGET, X_train.columns)
        self.assertTrue(set(X_test["district"]) <= set(X_train["district"]))

        prep = build_preprocessor().fit(X_train)
        medians = prep[0].medians_
        self.assertEqual(medians.loc["Đất", "bedrooms"], 0)
        self.assertEqual(medians.loc["Căn hộ chung cư", "bedrooms"],
                         X_train[X_train["property_type"] == "Căn hộ chung cư"]["bedrooms"].median())
        self.assertGreater(medians.loc["Căn hộ chung cư", "bedrooms"], 0)
        out = prep.transform(X_test.assign(district="Quận lạ"))
        self.assertFalse(out.isna().any().any())


if __name__ == "__main__":
    unittest.main()

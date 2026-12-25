"""Form dự đoán, src/predict.py và 5 trang web. Chạy: python -m unittest discover -s tests"""

import json
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

from prediction_form import validate
from src.data_loader import load_split
from src.evaluate import load_models
from src.predict import load_metadata, predict_price, similar_prices, warnings_for

ROOT = Path(__file__).resolve().parents[1]
FLAT = {"area": 70.0, "width": 0, "bedrooms": 2.0, "district": "Quận 7", "property_type": "Căn hộ chung cư",
        "frontage": "Đường chính", "legal_status": "Có sổ"}


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.categories = load_metadata()["categories"]

    def test_valid(self):
        self.assertEqual(validate(FLAT, self.categories), {})
        self.assertEqual(validate({**FLAT, "bedrooms": None}, self.categories), {})
        land = {**FLAT, "property_type": "Đất", "width": None, "bedrooms": 0}
        self.assertEqual(validate(land, self.categories), {})

    def test_invalid(self):
        house = {**FLAT, "property_type": "Nhà riêng", "width": 4.0}
        bad = {"area": (None, 0, -1, "abc", True, float("inf"), float("nan")), "width": (0, -2, float("nan")),
               "bedrooms": (0, -1, 1.5, "hai"), "district": (None, "Hà Nội"), "property_type": (None, "Lâu đài"),
               "frontage": (None,), "legal_status": ("",)}
        for name, values in bad.items():
            for value in values:
                with self.subTest(field=name, value=value):
                    self.assertEqual(list(validate({**house, name: value}, self.categories)), [name])


class PredictTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        X, y = load_split("train")
        cls.train, cls.models, cls.metadata = X.assign(price=y), load_models(), load_metadata()

    def test_price(self):
        for name, model in self.models.items():
            with self.subTest(model=name):
                price, unit_price = predict_price(model, FLAT)
                self.assertGreater(price, 0)
                self.assertAlmostEqual(unit_price, price * 1000 / 70)
                self.assertGreater(predict_price(model, {**FLAT, "bedrooms": None})[0], 0)

    def test_warnings(self):
        self.assertEqual(warnings_for(FLAT, 4.5, self.metadata, self.train), [])
        self.assertEqual(warnings_for({**FLAT, "bedrooms": None}, 4.5, self.metadata, self.train), [])
        self.assertIn("Diện tích", warnings_for({**FLAT, "area": 15000.0}, 4.5, self.metadata, self.train)[0])
        self.assertIn("chỉ có 0 tin", warnings_for({**FLAT, "district": "Huyện Củ Chi"}, 4.5, self.metadata, self.train)[0])

        tiny = {**FLAT, "property_type": "Nhà riêng", "area": 10.0, "width": 4.0, "bedrooms": 20.0}
        self.assertTrue(any("mỗi phòng ngủ" in m for m in warnings_for(tiny, 4.5, self.metadata, self.train)))
        self.assertTrue(any("Chiều dài" in m for m in warnings_for({**tiny, "width": 50.0}, 4.5, self.metadata, self.train)))
        self.assertIn("Giá dự đoán", warnings_for(FLAT, 5000, self.metadata, self.train)[0])

        # Số lớn phải viết đầy đủ kiểu Việt Nam, không phải 2.5e+03.
        self.assertIn("2.500 m²", warnings_for({**FLAT, "area": 5000.0}, 4.5, self.metadata, self.train)[0])
        self.assertIn("2.000.000 m²", warnings_for({**FLAT, "area": 2e6}, 4.5, self.metadata, self.train)[0])

    def test_similar(self):
        self.assertGreater(len(similar_prices(FLAT, self.train)), 100)


class PageTests(unittest.TestCase):
    def open(self, page):
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
        app.switch_page(f"pages/{page}.py").run()
        self.assertFalse(app.exception, page)
        return app

    def test_all_pages_open(self):
        for path in sorted((ROOT / "pages").glob("*.py")):
            with self.subTest(page=path.stem):
                self.open(path.stem)

    def test_map_matches_data(self):
        shapes = json.loads((ROOT / "assets" / "hcmc_districts.geojson").read_text(encoding="utf-8"))["features"]
        self.assertEqual(sorted(s["properties"]["district"] for s in shapes), sorted(load_metadata()["categories"]["district"]))

    def test_filter_without_match(self):
        app = self.open("2_Data_Analysis")
        app.multiselect(key="filter_district").set_value(["Huyện Củ Chi"])
        app.multiselect(key="filter_type").set_value(["Căn hộ chung cư"]).run()
        self.assertFalse(app.exception)
        self.assertIn("Không có tin nào", app.info[0].value)

    def test_predict(self):
        app = self.open("4_Price_Prediction")
        self.assertEqual([n.key for n in app.number_input], ["house_area", "house_bedrooms"])
        app.button[0].click().run()
        self.assertEqual(len(app.error), 2)   # thiếu khu vực và diện tích
        app.selectbox(key="house_district").select("Quận 7")
        app.number_input(key="house_area").set_value(70.0).run()
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertFalse(app.error)
        self.assertTrue(any("triệu đồng/m²" in h.proto.body for h in app.get("html")))
        # Đổi mô hình vẫn giữ thông tin đã nhập, vượt phạm vi thì có cảnh báo.
        app.selectbox(key="house_model").select("decision_tree")
        app.number_input(key="house_area").set_value(15000.0).run()
        app.button[0].click().run()
        self.assertEqual(app.selectbox(key="house_district").value, "Quận 7")
        self.assertIn("nằm ngoài", app.warning[0].value)

    def test_fields_follow_property_type(self):
        app = self.open("4_Price_Prediction")
        for kind, fields in {"Đất": ["house_area", "house_width"],
                             "Nhà riêng": ["house_area", "house_bedrooms", "house_width"]}.items():
            app.segmented_control(key="house_property_type").set_value(kind).run()
            self.assertEqual([n.key for n in app.number_input], fields)


if __name__ == "__main__":
    unittest.main()

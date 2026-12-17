"""Chạy từ thư mục dự án: python -m unittest discover -s tests -p test_t58.py"""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from prediction_form import MODELS, read_options, validate


# Các nhãn chỉ dùng trong kiểm thử, không ghi vào models/ của dự án.
OPTIONS = {"district": ["Khu vực thử"], "property_type": ["Loại thử"]}
ROOMS = ("bedrooms", "bathrooms")
VALID = dict(area=35.5, district="Khu vực thử", property_type="Loại thử",
             bedrooms=0, bathrooms=1, model=MODELS[0])


class ValidationTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate(VALID, OPTIONS, ROOMS), {})

    def test_area(self):
        for value in (None, 0, -1, "abc", True, float("inf"), float("nan")):
            with self.subTest(area=value):
                self.assertIn("area", validate(dict(VALID, area=value), OPTIONS, ROOMS))

    def test_rooms(self):
        for name in ROOMS:
            for value in (None, -1, 1.5, "hai", False):
                with self.subTest(room=name, value=value):
                    self.assertIn(name, validate({**VALID, name: value}, OPTIONS, ROOMS))

    def test_missing_or_unknown_choices(self):
        for name in ("district", "property_type", "model"):
            for value in (None, "Nằm ngoài danh sách"):
                with self.subTest(field=name, value=value):
                    self.assertIn(name, validate({**VALID, name: value}, OPTIONS, ROOMS))

    def test_no_metadata_never_validates_full_form(self):
        self.assertIn("metadata", validate(VALID, {}, ()))

    def test_missing_or_malformed_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "metadata.json"
            self.assertTrue(read_options(path)[2])
            for content in ("{", "[]", "{}", '{"features":[null]}'):
                path.write_text(content, encoding="utf-8")
                self.assertTrue(read_options(path)[2])

    def test_optional_fields_and_unsupported_features(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "metadata.json"
            fields = ["area", *OPTIONS, "bedrooms"]
            data = {"features": fields, "categories": OPTIONS}
            path.write_text(json.dumps(data), encoding="utf-8")
            self.assertEqual(read_options(path), (OPTIONS, ("bedrooms",), None))
            fields.append("new_column")
            path.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(read_options(path)[2])


class FormTests(unittest.TestCase):
    def open_page(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=12).run()
        app.switch_page("pages/4_Price_Prediction.py").run()
        self.assertFalse(app.exception)
        return app

    @patch("prediction_form.read_options", return_value=({}, (), "Đang chờ danh mục."))
    def test_area_only(self, _):
        app = self.open_page()
        self.assertTrue(app.selectbox[0].disabled)
        self.assertTrue(app.selectbox[1].disabled)
        self.assertEqual(len(app.number_input), 1)
        app.button[0].click().run()
        self.assertIn("Vui lòng nhập", app.error[0].value)
        app.number_input[0].set_value(0.0).run()
        app.button[0].click().run()
        self.assertIn("lớn hơn 0", app.error[0].value)
        app.number_input[0].set_value(35.5).run()
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertFalse(app.success)
        self.assertIn("Diện tích hợp lệ", app.info[-1].value)

    @patch("prediction_form.read_options", return_value=({}, (), "Đang chờ danh mục."))
    def test_negative_after_valid(self, _):
        app = self.open_page()
        app.number_input[0].set_value(52.5).run()
        app.button[0].click().run()
        app.number_input[0].set_value(-1.0).run()
        app.button[0].click().run()
        self.assertIn("lớn hơn 0", app.error[0].value)
        self.assertFalse(app.success)

    @patch("prediction_form.read_options", return_value=(OPTIONS, ROOMS, None))
    def test_full_form_and_model_change(self, _):
        app = self.open_page()
        app.button[0].click().run()
        self.assertEqual(len(app.error), 6)
        app.number_input(key="house_bedrooms").set_value(1.5).run()
        app.button[0].click().run()
        self.assertTrue(any("số nguyên" in e.value for e in app.error))
        for name in OPTIONS:
            app.selectbox(key=f"house_{name}").select(VALID[name])
        for name in ("area", *ROOMS):
            app.number_input(key=f"house_{name}").set_value(VALID[name])
        app.selectbox(key="house_model").select(MODELS[0]).run()
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertTrue(app.success)
        app.selectbox(key="house_model").select(MODELS[-1]).run()
        self.assertEqual(app.number_input(key="house_area").value, VALID["area"])
        self.assertEqual(app.selectbox(key="house_district").value, VALID["district"])
        self.assertFalse(app.success)


if __name__ == "__main__":
    unittest.main()

"""T66. Kiểm tra luồng liên trang và kết quả thật ngoài phạm vi T54, T58."""

import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pyarrow as pa
from streamlit.testing.v1 import AppTest

import web_resources as web
from src.config import MODELS_DIR, ROOT_DIR
from src.evaluate import MODEL_NAMES, load_models
from src.predict import predict_price


def chart_data(chart):
    return pa.ipc.open_stream(chart.proto.datasets[0].data.data).read_all().to_pandas()


class SiteTests(unittest.TestCase):
    def setUp(self):
        self.app = AppTest.from_file(str(ROOT_DIR / "app.py"), default_timeout=45).run()
        self.assertFalse(self.app.exception)

    def page(self, name):
        self.app.switch_page(f"pages/{name}.py").run()
        self.assertFalse(self.app.exception)
        return self.app

    def content(self):
        self.assertFalse(self.app.exception)
        return " ".join(h.value for h in self.app.main.get("html"))

    def test_dashboard_matches_report_after_navigation(self):
        text = (ROOT_DIR / "reports/data_report.md").read_text(encoding="utf-8")
        counts = re.search(r"([\d.]+) dòng train, ([\d.]+) dòng test", text)
        self.assertIsNotNone(counts)
        train, test = (int(n.replace(".", "")) for n in counts.groups())
        self.assertIn("18.632", text)
        self.assertEqual(train + test, 18632)
        self.assertIn("trung vị 6,6 tỷ", text)
        self.assertEqual(self.app.main.get("page_link")[0].proto.page, "du-doan")
        for page in sorted((ROOT_DIR / "pages").glob("*.py")):
            self.page(page.stem)
            self.assertFalse(self.app.error)
        self.page("1_Dashboard")
        for value in ("18.632", "7", "22", f"{counts[1]} / {counts[2]}"):
            self.assertIn(f"<strong>{value}</strong>", self.content())
        self.assertIn("6,6 tỷ", self.content())
        prices, unit, _ = self.app.get("vega_lite_chart")
        self.assertEqual(chart_data(prices)["value"].sum(), train)
        first = chart_data(unit).iloc[0]
        self.assertEqual((first["name"], round(first["value"])), ("Quận 1", 222))

    def test_filtered_paging_and_charts(self):
        app = self.page("2_Data_Analysis")
        self.assertTrue(app.button(key="prev_page").disabled)
        app.button(key="next_page").click().run()
        self.assertIn("Trang 2/", app.caption[0].value)
        app.multiselect(key="filter_district").set_value(["Quận 5"]).run()
        self.assertIn("Trang 1/2 · 73 tin", app.caption[0].value)
        self.assertEqual(len(app.dataframe[0].value), 50)
        self.assertIn("Thống kê mô tả (73 tin)", self.content())
        before = chart_data(app.get("vega_lite_chart")[2])
        self.assertEqual(len(before), 73)
        self.assertEqual(set(before.district), {"Quận 5"})
        app.button(key="next_page").click().run()
        self.assertTrue(app.button(key="next_page").disabled)
        self.assertEqual(len(app.dataframe[0].value), 23)
        self.assertTrue(before.equals(chart_data(app.get("vega_lite_chart")[2])))
        app.multiselect(key="filter_type").set_value(["Đất"]).run()
        self.assertIn("Trang 1/1 · 1 tin", app.caption[0].value)
        self.assertEqual(set(chart_data(app.get("vega_lite_chart")[3])["text"]), {"—"})
        app.button(key="clear_filters").click().run()
        self.assertIn("Trang 1/299 · 14.905 tin", app.caption[0].value)
        app.selectbox(key="page_size").select("Tất cả").run()
        self.assertEqual(len(app.dataframe[0].value), 14905)

    def test_recover_empty_filter(self):
        app = self.page("2_Data_Analysis")
        app.multiselect(key="filter_district").set_value(["Huyện Củ Chi"])
        app.multiselect(key="filter_type").set_value(["Căn hộ chung cư"]).run()
        self.assertFalse(app.dataframe)
        self.assertFalse(app.get("vega_lite_chart"))
        app.button(key="clear_filters").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.get("vega_lite_chart")), 4)
        self.assertTrue(app.button(key="prev_page").disabled)

    def flat(self):
        app = self.page("4_Price_Prediction")
        for field, choice in (("district", "Quận 7"), ("frontage", "Đường chính"), ("legal_status", "Có sổ")):
            app.selectbox(key="house_" + field).select(choice)
        app.number_input(key="house_area").set_value(70.0)
        app.number_input(key="house_bedrooms").set_value(2.0).run()
        return app

    def test_ui_prices_units_and_range_for_each_model(self):
        app = self.flat()
        flat = dict(area=70, width=0, bedrooms=2, district="Quận 7", property_type="Căn hộ chung cư",
                    frontage="Đường chính", legal_status="Có sổ")
        for code, estimator in load_models().items():
            with self.subTest(model=code):
                app.selectbox(key="house_model").select(code)
                app.number_input(key="house_area").set_value(70.0).run()
                app.button[0].click().run()
                self.assertFalse(app.error)
                self.assertFalse(app.warning)
                price, _ = predict_price(estimator, flat)
                html = self.content()
                self.assertIn(f"<b>{MODEL_NAMES[code]}</b>", html)
                self.assertIn(f"{price:.2f} tỷ đồng".replace(".", ","), html)
                self.assertIn(f"{price * 1000 / 70:.1f} triệu đồng/m²".replace(".", ","), html)
                app.number_input(key="house_area").set_value(15000.0).run()
                app.button[0].click().run()
                self.assertFalse(app.exception)
                self.assertTrue(any("nằm ngoài dữ liệu huấn luyện" in w.value for w in app.warning))

    def test_missing_train_and_invalid_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(web, "TRAIN", root / "train.csv"):
                # Mở từ app.py vì AppTest chạy riêng file trang ở các lần chạy lại.
                self.app = AppTest.from_file(str(ROOT_DIR / "app.py"), default_timeout=45).run()
                self.assertEqual(len(self.app.sidebar.get("page_link")), 5)
                self.assertIn("train.csv", self.app.error[0].value)
                self.assertIn("<strong>18.632</strong>", self.content())
                self.assertIn("train.csv", self.page("2_Data_Analysis").error[0].value)
            with patch.multiple(web, REPORTS=root, MODELS_DIR=root):
                (root / "metrics.json").write_text("{", encoding="utf-8")
                (root / "metadata.json").write_text("{}", encoding="utf-8")
                for page, file in (("3_Model_Comparison", "metrics.json"), ("4_Price_Prediction", "metadata.json"),
                                   ("5_Model_Insights", "feature_importance.json")):
                    self.assertIn(file, self.page(page).error[0].value)

        self.assertFalse(self.page("1_Dashboard").error)

    def test_missing_model_does_not_block_other_models_or_importance(self):
        app = self.flat()
        with tempfile.TemporaryDirectory() as tmp, patch.object(web, "MODELS_DIR", Path(tmp)):
            for file in ("metadata.json", "decision_tree.pkl"):
                (Path(tmp) / file).write_bytes((MODELS_DIR / file).read_bytes())
            app.button[0].click().run()
            self.assertIn("polynomial_regression.pkl", app.error[0].value)
            self.assertNotIn("triệu đồng/m²", self.content())
            app.selectbox(key="house_model").select("decision_tree").run()
            app.button[0].click().run()
            self.assertFalse(app.error)
            self.assertIn("triệu đồng/m²", self.content())
            self.page("5_Model_Insights")
            self.assertIn("linear_regression.pkl", app.error[0].value)
            self.assertIn("Top 5", self.content())

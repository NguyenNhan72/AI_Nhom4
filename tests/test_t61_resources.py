"""T61. Chỉ thay đường dẫn trong test. Không ghi vào tài nguyên nhóm."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import web_resources as web
from src.config import MODELS_DIR, ROOT_DIR


class ResourceTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.train = self.root / "train.csv"
        self.enterContext(patch.multiple(web, TRAIN=self.train, REPORTS=self.root, MODELS_DIR=self.root))
        for reader in (web._train, web._model, web._json):
            reader.clear()
            self.addCleanup(reader.clear)

    def test_csv_missing_empty_bad_columns_and_values(self):
        header = "area,width,bedrooms,district,property_type,frontage,legal_status,price\n"
        with self.assertRaisesRegex(web.ResourceError, "Thiếu tệp train.csv"):
            web.train_data()
        for text in ("", header, "area,price\n70,4", header + "inf,4,2,A,B,C,D,3",
                     header + "50,4,2,A,B,C,D,-5", 'area,price\n"unfinished'):
            with self.subTest(text=text), self.assertRaises(web.ResourceError):
                self.train.write_text(text, encoding="utf-8")
                web.train_data()
        self.train.write_bytes(b"\xff")
        with self.assertRaises(web.ResourceError):
            web.train_data()

    def test_refresh_csv_and_json(self):
        lines = (ROOT_DIR / "data/processed/train.csv").read_bytes().splitlines()[:2]
        path = self.root / "metrics.json"
        data = json.loads((ROOT_DIR / "reports" / path.name).read_bytes())
        for value in (2, 3):
            self.train.write_bytes(lines[0] + b"\n" + lines[1].rsplit(b",", 1)[0] + b"," + str(value).encode())
            data["models"]["linear_regression"].update(test_rmse=0, test_r2=-value)
            path.write_text(json.dumps(data), encoding="utf-8")
            for file in (self.train, path):
                os.utime(file, (1000000000, 1000000000))
            self.assertEqual(web.train_data().price.iloc[0], value)
            self.assertEqual(web.report("metrics")["models"]["linear_regression"]["test_r2"], -value)
        self.train.unlink()
        with self.assertRaises(web.ResourceError):
            web.train_data()

    def test_json_missing_empty_invalid_and_wrong_type(self):
        for name in ("metrics", "metadata", "feature_importance"):
            with self.subTest(name=name), self.assertRaisesRegex(web.ResourceError, "Thiếu tệp"):
                web.report(name)
            for raw in (b" ", b"\xff", b"{", b"{}", b"[]", b"null"):
                with self.subTest(name=name, raw=raw), self.assertRaises(web.ResourceError):
                    (self.root / f"{name}.json").write_bytes(raw)
                    web.report(name)

    def test_contract_violations(self):
        cases = [
            ("metrics", lambda d: d["models"]["decision_tree"].pop("test_r2")),
            ("metrics", lambda d: d["models"]["decision_tree"].update(test_rmse=-1)),
            ("metrics", lambda d: d["baseline_mean"].update(test_r2=float("nan"))),
            ("metrics", lambda d: d.update(unit="đồng")),
            ("metadata", lambda d: d["ranges"]["area"].update(max=None)),
            ("metadata", lambda d: d["categories"]["frontage"].remove("Không rõ")),
            ("metadata", lambda d: d["categories"].update(district=[])),
            ("metadata", lambda d: d["categories"].update(property_type=["Căn hộ"])),
            ("feature_importance", lambda d: d["decision_tree_importance"].pop()),
            ("feature_importance", lambda d: d["permutation_importance"]["decision_tree"][0].pop("mean")),
        ]
        for name, change in cases:
            source = MODELS_DIR if name == "metadata" else ROOT_DIR / "reports"
            data = json.loads((source / f"{name}.json").read_bytes())
            change(data)
            (self.root / f"{name}.json").write_text(json.dumps(data), encoding="utf-8")
            with self.subTest(name=name, change=change), self.assertRaisesRegex(web.ResourceError, "T06"):
                web.report(name)

    def test_model_failure_retry_cache_and_replacement(self):
        path = self.root / "linear_regression.pkl"
        with self.assertRaisesRegex(web.ResourceError, "Thiếu tệp"):
            web.model(path.stem)
        path.write_bytes(b"")
        with self.assertRaisesRegex(web.ResourceError, "rỗng"):
            web.model(path.stem)
        # Giả lập bộ giải tuần tự, không nạp pickle thử.
        with patch("web_resources.joblib.load") as load:
            path.write_bytes(b"v1")
            load.side_effect = EOFError("private diagnostic")
            with self.assertRaisesRegex(web.ResourceError, "Không tải được Linear Regression") as failure:
                web.model(path.stem)
            self.assertNotIn("private", str(failure.exception))
            load.side_effect = None
            model = web.model(path.stem)
            self.assertIs(web.model(path.stem), model)
            self.assertEqual(load.call_count, 2)
            path.write_bytes(b"v2")
            load.return_value = None
            with self.assertRaises(web.ResourceError):
                web.model(path.stem)
            self.assertEqual(load.call_count, 3)

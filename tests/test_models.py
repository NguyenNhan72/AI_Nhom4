"""Chạy từ thư mục dự án: python -m unittest discover -s tests"""

import json
import math
import unittest

import numpy as np

from src.config import CATEGORICAL_FEATURES, FEATURES, MODELS_DIR
from src.data_loader import load_split
from src.evaluate import METRICS_FILE, MODEL_NAMES, cv_scores, evaluate_model, load_models
from src.importance import IMPORTANCE_FILE, original_feature, tree_importance
from src.train import linear_model


class EvaluateTests(unittest.TestCase):
    def test_hand_calculated(self):
        # Sai số 0, 0, 2: RMSE = căn(4/3); R2 = 1 - 4/2 = -1 (kém hơn đoán bằng trung bình)
        scores = evaluate_model([1, 2, 3], [1, 2, 5])
        self.assertEqual(scores["medae"], 0)
        self.assertAlmostEqual(scores["rmse"], math.sqrt(4 / 3))
        self.assertAlmostEqual(scores["r2"], -1)

    def test_cv_is_repeatable(self):
        X, y = load_split("train")
        X, y = X.head(1000), y.head(1000)
        self.assertEqual(cv_scores(linear_model(), X, y), cv_scores(linear_model(), X, y))


@unittest.skipUnless((MODELS_DIR / "metadata.json").exists(), "chưa chạy src.train")
class SavedModelTests(unittest.TestCase):
    def test_models_predict(self):
        X, _ = load_split("train")
        sample = X.head(200).copy()
        sample.loc[0, "district"] = "Quận lạ"
        sample.loc[1, ["width", "bedrooms"]] = np.nan
        for name, model in load_models().items():
            with self.subTest(model=name):
                price = model.predict(sample)
                self.assertTrue(np.isfinite(price).all() and (price > 0).all())

    def test_metadata_matches_contract(self):
        meta = json.loads((MODELS_DIR / "metadata.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["features"], FEATURES)
        self.assertEqual(list(meta["categories"]), CATEGORICAL_FEATURES)
        self.assertEqual(len(meta["categories"]["district"]), 22)
        self.assertGreater(meta["ranges"]["bedrooms"]["min"], 0)

    @unittest.skipUnless(METRICS_FILE.exists(), "chưa chạy src.evaluate")
    def test_metrics_file_matches_saved_models(self):
        metrics = json.loads(METRICS_FILE.read_text(encoding="utf-8"))
        self.assertEqual(list(metrics["models"]), list(MODEL_NAMES))
        X_test, y_test = load_split("test")
        for name, model in load_models().items():
            for key, value in evaluate_model(y_test, model.predict(X_test)).items():
                with self.subTest(model=name, metric=key):
                    self.assertAlmostEqual(metrics["models"][name][f"test_{key}"], value, places=6)

    @unittest.skipUnless(IMPORTANCE_FILE.exists(), "chưa chạy src.importance")
    def test_importance(self):
        self.assertEqual(original_feature("num__area"), "area")
        self.assertEqual(original_feature("cat__property_type_Đất"), "property_type")
        tree = tree_importance(load_models()["decision_tree"])
        self.assertEqual(set(tree.index), set(FEATURES))
        self.assertAlmostEqual(tree.sum(), 1)
        saved = json.loads(IMPORTANCE_FILE.read_text(encoding="utf-8"))
        self.assertEqual([r["feature"] for r in saved["decision_tree_importance"]], list(tree.index))
        self.assertEqual(list(saved["permutation_importance"]), list(MODEL_NAMES))


if __name__ == "__main__":
    unittest.main()

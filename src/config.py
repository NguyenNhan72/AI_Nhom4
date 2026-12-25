"""Cau hinh chung cho project."""
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_RAW = ROOT_DIR / "data" / "raw"
DATA_PROCESSED = ROOT_DIR / "data" / "processed"
MODELS_DIR = ROOT_DIR / "models"
FIGURES_DIR = ROOT_DIR / "reports" / "figures"

RANDOM_STATE = 42   # co dinh de tai lap thuc nghiem
TEST_SIZE = 0.2     # 80% train / 20% test

# Ten cot dung chung, theo docs/data_contract.md muc 3
NUMERIC_FEATURES = ["area", "width", "bedrooms"]
CATEGORICAL_FEATURES = ["district", "property_type", "frontage", "legal_status"]
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES
TARGET = "price"    # ty dong

"""Làm sạch dữ liệu gốc và chia train/test theo docs/data_contract.md mục 4.

Chạy từ thư mục gốc: python -m src.clean_data
Mọi ngưỡng ở đây là quy tắc cố định, không tính từ dữ liệu, nên áp dụng trước khi
chia train/test không gây rò rỉ.
"""
import re
import unicodedata

import pandas as pd
from sklearn.model_selection import train_test_split

from src.config import DATA_PROCESSED, FEATURES, RANDOM_STATE, ROOT_DIR, TARGET, TEST_SIZE
from src.data_loader import check_processed, load_raw

LOG_FILE = ROOT_DIR / "reports" / "cleaning_log.csv"

THU_DUC = "Thành phố Thủ Đức"
MERGED = {"Quận 2": THU_DUC, "Quận 9": THU_DUC, "Quận Thủ Đức": THU_DUC}
DISTRICTS = {
    "Quận 1", "Quận 3", "Quận 4", "Quận 5", "Quận 6", "Quận 7", "Quận 8", "Quận 10",
    "Quận 11", "Quận 12", "Quận Bình Tân", "Quận Bình Thạnh", "Quận Gò Vấp",
    "Quận Phú Nhuận", "Quận Tân Bình", "Quận Tân Phú", THU_DUC, "Huyện Bình Chánh",
    "Huyện Cần Giờ", "Huyện Củ Chi", "Huyện Hóc Môn", "Huyện Nhà Bè",
}
# Giá/m² tối đa (triệu đồng) theo loại; vượt mức này thì Price thường bị nhập sai.
MAX_UNIT_PRICE = {"Căn hộ chung cư": 250, "Đất": 300, "Nhà riêng": 1000}

CHUA_CO_SO = (
    r"chưa (?:có |ra )?sổ|(?:đang |đợi |chờ )(?:ra |cấp )?sổ"
    r"|(?<!không )(?<!ko )(?<!k )(?:sổ (?:hồng |đỏ )?chung(?! cư)|vi bằng|giấy tay)"
)
CO_SO = r"sổ hồng|sổ đỏ|sổ riêng|\bshr\b|có sổ|sẵn sổ|sổ sẵn"
HOP_DONG = r"hợp đồng mua bán|\bhđmb\b"
PRICE_IN_TEXT = r"(\d+(?:[.,]\d+)?)\s*tỷ(?!\s*\d)"

DUPLICATE_KEYS = ["Price", "Area", "Location", "Property Type", "Width", "Position", "Bedrooms"]


def nfc(text):
    return unicodedata.normalize("NFC", str(text))


def district(location):
    """Tách quận/huyện cũ từ Location; None nếu không xác định được."""
    parts = [p.strip() for p in nfc(location).split(",")]
    if parts[-1] != "TP. Hồ Chí Minh":
        return None
    for part in parts[:-1]:
        name = part.replace(" (Cũ)", "")
        name = MERGED.get(name, name)
        if name in DISTRICTS:
            return name
    return None


def legal_status(description):
    """Xét 'chưa có sổ' trước, vì cụm này cũng chứa 'có sổ'."""
    text = nfc(description).lower()
    if re.search(CHUA_CO_SO, text):
        return "Chưa có sổ riêng"
    if re.search(CO_SO, text):
        return "Có sổ"
    if re.search(HOP_DONG, text):
        return "Chưa có sổ riêng"
    return "Không rõ"


def price_ratio(df):
    """Price (tỷ) chia cho số tỷ ghi trong tin; NaN nếu tin không ghi giá."""
    text = (df["Title"].fillna("") + " " + df["Description"].fillna("")).map(nfc).str.lower()
    stated = text.str.extract(PRICE_IN_TEXT)[0].str.replace(",", ".").astype(float)
    return df["Price"] / 1000 / stated.where(stated > 0)


def clean(raw):
    """Trả về (bảng 8 cột theo contract, bảng log số dòng sau mỗi bước)."""
    log = [("Đọc file gốc", len(raw))]

    df = raw.assign(district=raw["Location"].map(district))
    df = df[df["district"].notna()]
    log.append(("Tách district, loại dòng không có quận", len(df)))

    df = df[df["Property Type"].isin(MAX_UNIT_PRICE)]
    log.append(("Giữ đất, chung cư, nhà riêng", len(df)))

    df = df[df["Price"].between(100, 1_000_000) & df["Area"].between(10, 10_000)]
    log.append(("Giữ giá 0,1-1.000 tỷ và diện tích 10-10.000 m²", len(df)))

    ratio = price_ratio(df)
    df = df[~(ratio.between(9, 11) | ratio.between(90, 110))]
    log.append(("Loại giá sai 10 hoặc 100 lần so với tin", len(df)))

    unit_price = df["Price"] / df["Area"]
    limit = df["Property Type"].map(MAX_UNIT_PRICE).astype(float)
    confirmed = ratio[df.index].between(0.9, 1.1)
    df = df[(unit_price >= 1) & ((unit_price <= limit) | confirmed)]
    log.append(("Loại giá/m² bất thường", len(df)))

    df = df.drop_duplicates(DUPLICATE_KEYS)
    log.append(("Xóa tin trùng", len(df)))

    kind = df["Property Type"]
    out = pd.DataFrame({
        "area": df["Area"],
        # 0 nghĩa là "không áp dụng"; ngoài khoảng hợp lệ thì để trống cho Pipeline điền.
        "width": df["Width"].where(df["Width"].between(1, 100)).mask(kind == "Căn hộ chung cư", 0),
        "bedrooms": df["Bedrooms"].where(df["Bedrooms"].between(1, 20)).mask(kind == "Đất", 0).astype("Int64"),
        "district": df["district"],
        "property_type": kind,
        "frontage": df["Position"].fillna("Không rõ"),
        "legal_status": df["Description"].fillna("").map(legal_status),
        "price": df["Price"] / 1000,
    })[FEATURES + [TARGET]]
    # Tin đăng lại nhưng ghi địa chỉ khác nhau: nếu nằm ở cả train và test thì rò rỉ đáp án.
    out = out.drop_duplicates().reset_index(drop=True)
    log.append(("Xóa dòng trùng cả 8 cột sau xử lý", len(out)))
    return check_processed(out), pd.DataFrame(log, columns=["step", "rows"])


def main():
    data, log = clean(load_raw())
    train, test = train_test_split(data, test_size=TEST_SIZE, random_state=RANDOM_STATE)
    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    train.to_csv(DATA_PROCESSED / "train.csv", index=False, encoding="utf-8", lineterminator="\n")
    test.to_csv(DATA_PROCESSED / "test.csv", index=False, encoding="utf-8", lineterminator="\n")
    log.to_csv(LOG_FILE, index=False, encoding="utf-8", lineterminator="\n")
    print(log.to_string(index=False))
    print(f"train: {len(train)} dòng, test: {len(test)} dòng")


if __name__ == "__main__":
    main()

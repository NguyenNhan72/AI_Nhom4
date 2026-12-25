# Du doan gia BDS TP.HCM

Do an mon Tri tue nhan tao - Nhom 4.

## Cach chay

```
pip install -r requirements.txt
streamlit run app.py               # 5 trang: tong quan, phan tich, so sanh, du doan, yeu to
python -m src.predict              # du doan thu mot can ho
```

Tao lai du lieu, bieu do va mo hinh (can `data_public.csv` tai tu Kaggle trong `data/raw/`):

```
python -m src.clean_data      # data/processed/train.csv, test.csv
python -m src.visualize       # reports/figures/eda_*.png
python -m src.train           # models/*.pkl, reports/cv_results.json (2-3 phut)
python -m src.evaluate        # reports/metrics.json: diem tren tap test
python -m src.importance      # reports/feature_importance.json
python -m unittest discover -s tests
```

Du lieu goc dat trong `data/raw/`, chi doc, khong sua truc tiep. `data/processed/` va `models/` duoc commit de ca nhom dung chung mot tap train/test va model.

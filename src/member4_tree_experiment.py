"""T47–T49: kiểm chứng Decision Tree bằng train-only CV, không ghi đè model đã chốt.

Chạy từ gốc repo: python -m src.member4_tree_experiment --task all --jobs 2
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import joblib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.model_selection import GridSearchCV
from sklearn.tree import plot_tree

from src.config import ROOT_DIR, FIGURES_DIR, MODELS_DIR, RANDOM_STATE
from src.data_loader import load_split
from src.evaluate import cv_scores, kfold
from src.train import TREE_GRID, tree_model

OUT = ROOT_DIR / 'reports' / 'member4'
PREFIX = 'regressor__decisiontreeregressor__'


def save_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def baseline(jobs=2):
    X, y = load_split('train')
    scores = cv_scores(tree_model(), X, y, n_jobs=jobs)
    result = {
        'n_train': len(X), 'folds': 5, 'random_state': RANDOM_STATE,
        'target_training': 'log(price)', 'score_unit': 'tỷ đồng',
        'config': {'max_depth': None, 'min_samples_split': 2, 'min_samples_leaf': 1},
        'scores': scores,
        'rmse_gap_cv_minus_train': scores['cv_rmse'] - scores['train_rmse'],
    }
    save_json(OUT / 'T47_baseline.json', result)
    return result


def grid_search(jobs=2):
    X, y = load_split('train')
    search = GridSearchCV(tree_model(), {PREFIX + k: v for k, v in TREE_GRID.items()},
                          cv=kfold(), scoring='neg_root_mean_squared_error', refit=False,
                          return_train_score=True, n_jobs=jobs, error_score='raise')
    search.fit(X, y)
    raw = search.cv_results_
    rows = []
    for i, params in enumerate(raw['params']):
        row = {k.removeprefix(PREFIX): ('None' if v is None else v) for k, v in params.items()}
        row.update(rank=int(raw['rank_test_score'][i]),
                   mean_train_rmse=float(-raw['mean_train_score'][i]),
                   mean_cv_rmse=float(-raw['mean_test_score'][i]),
                   std_cv_rmse=float(raw['std_test_score'][i]))
        for fold in range(5):
            row[f'fold_{fold+1}_rmse'] = float(-raw[f'split{fold}_test_score'][i])
        rows.append(row)
    out = pd.DataFrame(rows).sort_values(['rank','mean_cv_rmse'], kind='stable')
    OUT.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT / 'T48_grid_search.csv', index=False, encoding='utf-8')
    chosen = {k.removeprefix(PREFIX): v for k,v in search.best_params_.items()}
    recorded = json.loads((ROOT_DIR/'reports'/'cv_results.json').read_text(encoding='utf-8'))['models']['decision_tree']
    result = {'n_train':len(X),'folds':5,'random_state':RANDOM_STATE,'unit':'tỷ đồng',
              'grid':TREE_GRID,'n_candidates':len(out),'best_params':chosen,
              'best_cv_rmse':float(-search.best_score_),
              'matches_frozen_config':chosen==recorded['config'],
              'matches_frozen_cv_rmse':bool(np.isclose(-search.best_score_,recorded['cv_rmse'],rtol=1e-8,atol=1e-8))}
    save_json(OUT/'T48_grid_summary.json',result)
    if not (result['matches_frozen_config'] and result['matches_frozen_cv_rmse']):
        raise RuntimeError('CV không khớp cấu hình đã chốt; báo trưởng nhóm, không sửa model.')
    return result


def verify_tree():
    path = MODELS_DIR/'decision_tree.pkl'
    model = joblib.load(path)  # chỉ dùng artifact có sẵn của repository nhóm
    X,y = load_split('train')
    preprocessor, tree = model.regressor_[0], model.regressor_[-1]
    names = list(preprocessor[-1].get_feature_names_out())
    frozen = json.loads((ROOT_DIR/'reports'/'cv_results.json').read_text(encoding='utf-8'))['models']['decision_tree']['config']
    actual = {k:tree.get_params()[k] for k in frozen}
    if actual != frozen:
        raise RuntimeError('Tham số model không khớp cv_results.json')
    sample = X.iloc[[0]]
    prediction = float(model.predict(sample)[0])
    if not np.isfinite(prediction) or prediction <= 0:
        raise RuntimeError('Dự đoán mẫu không hợp lệ')
    result = {'model':'models/decision_tree.pkl','sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
              'n_train':len(X),'params':actual,'depth':int(tree.get_depth()),'leaves':int(tree.get_n_leaves()),
              'sample_input':json.loads(sample.to_json(orient='records',force_ascii=False))[0],
              'sample_actual_price_billion_vnd':float(y.iloc[0]),
              'sample_predicted_price_billion_vnd':prediction,'prediction_finite_positive':True,
              'note':'Chỉ load model đã chốt; không huấn luyện hay sửa artifact.'}
    save_json(OUT/'T49_model_verification.json',result)
    short = [n.replace('num__','').replace('cat__','').replace('property_type_','loại: ').replace('district_','quận: ') for n in names]
    fig, ax = plt.subplots(figsize=(17,8),layout='constrained')
    plot_tree(tree, max_depth=2, feature_names=short, filled=True, rounded=True,
              precision=2, fontsize=9, ax=ax)
    ax.set_title('Decision Tree đã chốt — 3 tầng đầu (gốc và hai mức chia)\nNgưỡng ở không gian đã tiền xử lý; giá trị nút là log(giá)',fontsize=15,pad=20)
    FIGURES_DIR.mkdir(parents=True,exist_ok=True)
    fig.savefig(FIGURES_DIR/'T49_decision_tree_top3.png',dpi=160,facecolor='white')
    plt.close(fig)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--task',choices=['T47','T48','T49','all'],default='all')
    parser.add_argument('--jobs',type=int,default=2)
    args=parser.parse_args()
    if args.task in ('T47','all'): print('T47',baseline(args.jobs),flush=True)
    if args.task in ('T48','all'): print('T48',grid_search(args.jobs),flush=True)
    if args.task in ('T49','all'): print('T49',verify_tree(),flush=True)

if __name__=='__main__': main()

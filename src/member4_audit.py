"""T50–T52: kiểm chứng artifact đã chốt. Không huấn luyện hoặc đổi file JSON gốc."""
from __future__ import annotations
import argparse
import json
import numpy as np
from src.config import ROOT_DIR, FEATURES
from src.data_loader import load_split
from src.evaluate import evaluate_model, load_models, MODEL_NAMES
from src.importance import tree_importance, permutation, district_ratio
from src.member4_tree_experiment import OUT, save_json


def check_metrics(models):
    source=json.loads((ROOT_DIR/'reports/metrics.json').read_text(encoding='utf-8'))
    Xtr,ytr=load_split('train'); Xte,yte=load_split('test')
    assert len(Xtr)==source['n_train'] and len(Xte)==source['n_test']
    checks=[]
    all_preds={'baseline_mean':np.full(len(yte),ytr.mean())}
    all_preds.update({name:model.predict(Xte) for name,model in models.items()})
    for name,pred in all_preds.items():
        original=source['baseline_mean'] if name=='baseline_mean' else source['models'][name]
        measured=evaluate_model(yte,pred)
        for key,v in measured.items():
            expected=original['test_'+key]
            checks.append({'model':name,'metric':key,'recorded':expected,'recomputed':v,
                           'abs_difference':abs(expected-v),'pass':bool(np.isclose(expected,v,rtol=1e-7,atol=1e-7))})
    result={'n_train':len(Xtr),'n_test':len(Xte),'same_frozen_models':True,
            'verified_without_retraining':True,'checks':checks,'all_pass':all(c['pass'] for c in checks)}
    save_json(OUT/'T50_metrics_audit.json',result)
    if not result['all_pass']: raise AssertionError('Metrics không khớp artifact đã chốt')
    return result


def check_importance(models):
    source=json.loads((ROOT_DIR/'reports/feature_importance.json').read_text(encoding='utf-8'))
    actual=tree_importance(models['decision_tree'])
    assert set(actual.index)==set(FEATURES)
    checks=[]
    def check(model,feature,metric,original,current):
        checks.append({'model':model,'feature':feature,'metric':metric,'recorded':float(original),
                       'recomputed':float(current),'abs_difference':float(abs(original-current)),
                       'pass':bool(np.isclose(original,current,rtol=1e-6,atol=1e-6))})
    for item in source['decision_tree_importance']:
        check('decision_tree',item['feature'],'mdi',item['importance'],actual[item['feature']])
    Xte,yte=load_split('test')
    for name, model in models.items():
        values=permutation(model,Xte,yte)
        for item in source['permutation_importance'][name]:
            feature=item['feature']
            for col in ('mean','std'):
                check(name,feature,'permutation_'+col,item[col],values.loc[feature,col])
    result={'n_test':len(Xte),'tree_importance_sum':float(actual.sum()),'permutation_metric':'medae',
            'n_repeats':20,'all_pass':all(c['pass'] for c in checks),'checks':checks}
    save_json(OUT/'T51_importance_audit.json',result)
    if not result['all_pass']: raise AssertionError('Importance không khớp artifact đã chốt')
    return result


def coefficients(models):
    model=models['linear_regression']
    ratios=district_ratio(model,reference='Quận 7')
    result={'model':'linear_regression','reference':'Quận 7','interpretation':'Tỷ số giá dự đoán có điều kiện, không có ý nghĩa nhân quả',
            'district_ratios':{str(key):float(v) for key,v in ratios.items()}}
    save_json(OUT/'T52_district_ratios.json',result)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--task',choices=['T50','T51','T52','all'],default='all'); args=p.parse_args()
    models=load_models()
    if args.task in ('T50','all'):
        r=check_metrics(models); print('T50:',len(r['checks']),'checks, pass=',r['all_pass'],flush=True)
    if args.task in ('T51','all'):
        r=check_importance(models); print('T51:',len(r['checks']),'checks, pass=',r['all_pass'],flush=True)
    if args.task in ('T52','all'):
        r=coefficients(models); print('T52:',len(r['district_ratios']),'district ratios',flush=True)

if __name__=='__main__': main()

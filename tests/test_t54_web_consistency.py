"""T54. Chạy thật hai trang Streamlit qua AppTest, đối chiếu dữ liệu HTML và Arrow."""
import json
import unittest
from html.parser import HTMLParser
import numpy as np
import pyarrow as pa
from streamlit.testing.v1 import AppTest
from src.config import ROOT_DIR
from src.evaluate import MODEL_NAMES
from src.visualize import LABELS
from src.evaluate import load_models
from src.importance import district_ratio


def expected_format(v,d):
    # Định dạng Việt Nam (độc lập với hàm trình bày ui_t57.vn).
    return f'{v:,.{d}f}'.replace(',', '\u0001').replace('.',',').replace('\u0001','.')


class TableParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.tables=[];self.rows=None;self.row=None;self.cell=None
    def handle_starttag(self,tag,attrs):
        if tag=='table': self.rows=[]
        elif tag=='tr' and self.rows is not None: self.row=[]
        elif tag in ('th','td') and self.row is not None: self.cell=[]
    def handle_data(self,data):
        if self.cell is not None:self.cell.append(data)
    def handle_endtag(self,tag):
        if tag in ('td','th') and self.cell is not None:
            self.row.append(''.join(self.cell).strip());self.cell=None
        elif tag=='tr' and self.row is not None:self.rows.append(self.row);self.row=None
        elif tag=='table' and self.rows is not None:self.tables.append(self.rows);self.rows=None


def get_tables(app):
    p=TableParser()
    for e in app.get('html'):p.feed(e.proto.body)
    return p.tables


def chart_frame(chart):
    # Chart dùng dataset Arrow của Streamlit; lấy dữ liệu số thay vì OCR hình.
    ds=chart.proto.datasets
    if len(ds)!=1:raise AssertionError(f'Expected 1 chart dataset, got {len(ds)}')
    return pa.ipc.open_stream(pa.BufferReader(ds[0].data.data)).read_all().to_pandas()


class WebConsistencyTests(unittest.TestCase):
    def open(self,page):
        app=AppTest.from_file(str(ROOT_DIR/'app.py'),default_timeout=60).run()
        self.assertFalse(app.exception)
        app.switch_page(f'pages/{page}.py').run()
        self.assertFalse(app.exception)
        return app

    def test_model_comparison_table(self):
        m=json.loads((ROOT_DIR/'reports/metrics.json').read_text(encoding='utf-8'))
        a=self.open('3_Model_Comparison')
        rows=next(t for t in get_tables(a) if t[0][0]=='Mô hình' and 'RMSE' in t[0][1])
        expected=[]
        for code,name in MODEL_NAMES.items():
            s=m['models'][code]
            expected.append([name,expected_format(s['test_rmse'],2),expected_format(s['test_r2'],3),
                             expected_format(s['test_medae'],2),expected_format(s['cv_rmse'],2)])
        b=m['baseline_mean'];expected.append(['Luôn đoán giá trung bình',expected_format(b['test_rmse'],2),
            expected_format(round(b['test_r2'],3)+0.0,3),expected_format(b['test_medae'],2),'—'])
        self.assertEqual(rows[1:],expected)
        html=' '.join(e.proto.body for e in a.get('html'))
        self.assertIn(expected_format(m['n_train'],0),html);self.assertIn(expected_format(m['n_test'],0),html)
        best=min(MODEL_NAMES,key=lambda key:m['models'][key]['test_rmse'])
        self.assertIn(MODEL_NAMES[best],html)

    def test_model_comparison_charts(self):
        m=json.loads((ROOT_DIR/'reports/metrics.json').read_text(encoding='utf-8'))
        a=self.open('3_Model_Comparison')
        charts=a.get('vega_lite_chart');self.assertEqual(len(charts),2)
        for chart,key,digits in zip(charts,['test_rmse','test_r2'],[2,3]):
            df=chart_frame(chart)
            self.assertEqual(list(df['name']),list(MODEL_NAMES.values()))
            values=[m['models'][k][key] for k in MODEL_NAMES]
            np.testing.assert_allclose(df['value'].to_numpy(),values,rtol=1e-12)
            self.assertEqual(list(df['text']),[expected_format(v,digits) for v in values])
        self.assertEqual(len(a.get('image')),1)

    def test_insights_tables(self):
        src=json.loads((ROOT_DIR/'reports/feature_importance.json').read_text(encoding='utf-8'))
        a=self.open('5_Model_Insights');tables=get_tables(a)
        top=next(t for t in tables if t[0][0]=='Hạng')
        self.assertEqual([r[:2] for r in top[1:]],[[str(i),LABELS[r['feature']]] for i,r in enumerate(src['decision_tree_importance'][:5],1)])
        perm=next(t for t in tables if t[0][0]=='Đặc trưng')
        names=list(src['permutation_importance']);self.assertEqual(perm[0][1:],[MODEL_NAMES[n] for n in names])
        means={n:{r['feature']:r['mean'] for r in src['permutation_importance'][n]} for n in names}
        expected=[[LABELS[r['feature']],*[expected_format(means[n][r['feature']],2) for n in names]] for r in src['decision_tree_importance']]
        self.assertEqual(perm[1:],expected)
        self.assertTrue(any('không chứng minh' in e.proto.body.lower() for e in a.get('html')))

    def test_insights_charts(self):
        s=json.loads((ROOT_DIR/'reports/feature_importance.json').read_text(encoding='utf-8'))
        a=self.open('5_Model_Insights');charts=a.get('vega_lite_chart');self.assertEqual(len(charts),2)
        tree=chart_frame(charts[0]);rows=s['decision_tree_importance'][:5]
        self.assertEqual(list(tree['name']),[LABELS[r['feature']] for r in rows])
        values=[r['importance']*100 for r in rows]
        np.testing.assert_allclose(tree['value'],values,rtol=1e-12)
        self.assertEqual(list(tree['text']),[expected_format(v,1) for v in values])
        ratio=chart_frame(charts[1]);expected=district_ratio(load_models()['linear_regression'])
        self.assertEqual(list(ratio['name']),list(expected.index))
        np.testing.assert_allclose(ratio['value'],expected.to_numpy(),rtol=1e-12)
        self.assertAlmostEqual(float(ratio.loc[ratio['name']=='Quận 7','value'].iloc[0]),1.0)

if __name__=='__main__':unittest.main()

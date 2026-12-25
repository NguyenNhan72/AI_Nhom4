"""T45. Ví dụ tái lập và smoke test biểu đồ (headless)."""
import json
import unittest
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from src import visualize as viz
from src.config import ROOT_DIR
from src.data_loader import load_split
from src.evaluate import MODEL_NAMES

class VisualizationTests(unittest.TestCase):
    def tearDown(self):
        plt.close('all')

    def test_model_comparison(self):
        metrics=json.loads((ROOT_DIR/'reports/metrics.json').read_text(encoding='utf-8'))
        fig=viz.model_comparison(metrics,MODEL_NAMES)
        self.assertEqual(len(fig.axes),2)
        for ax,key in zip(fig.axes,['rmse','r2']):
            self.assertEqual(len(ax.containers),2)
            for container,split in zip(ax.containers,['cv','test']):
                np.testing.assert_allclose([p.get_width() for p in container],
                    [metrics['models'][n][f'{split}_{key}'] for n in MODEL_NAMES])
        fig.canvas.draw()

    def test_actual_vs_predicted(self):
        actual=pd.Series([1.0,2.0,4.0])
        preds={name:actual.to_numpy()*factor for name,factor in zip(MODEL_NAMES.values(),[1.0,.8,1.2])}
        fig=viz.actual_vs_predicted(actual,preds)
        self.assertEqual(len(fig.axes),3)
        for ax, pred in zip(fig.axes,preds.values()):
            self.assertEqual((ax.get_xscale(),ax.get_yscale()),('log','log'))
            np.testing.assert_allclose(ax.collections[0].get_offsets(),np.column_stack((actual,pred)))
            self.assertEqual(list(ax.lines[0].get_xdata()),list(ax.lines[0].get_ydata()))
            self.assertFalse(any(t.get_text() == "đoán đúng" for t in ax.texts))
        self.assertEqual(len(fig.legends), 1)
        self.assertEqual([t.get_text() for t in fig.legends[0].get_texts()],
                         ["Giá dự đoán = Giá thực tế (y = x)"])
        fig.canvas.draw()

    def test_tree_and_permutation(self):
        raw=json.loads((ROOT_DIR/'reports/feature_importance.json').read_text(encoding='utf-8'))
        series=pd.Series({r['feature']:r['importance'] for r in raw['decision_tree_importance']})
        tree=viz.tree_importance_bars(series)
        np.testing.assert_allclose([p.get_width() for p in tree.axes[0].containers[0]], sorted(series*100))
        tables={MODEL_NAMES[m]: pd.DataFrame(rows).set_index('feature') for m,rows in raw['permutation_importance'].items()}
        perm=viz.permutation_bars(tables)
        self.assertEqual(len(perm.axes),3)
        order=sum(t['mean'] for t in tables.values()).sort_values().index
        for ax,t in zip(perm.axes,tables.values()):
            np.testing.assert_allclose([p.get_width() for p in ax.containers[0]], t.loc[order,'mean'])
        tree.canvas.draw(); perm.canvas.draw()

    def test_eda_figures(self):
        X,y=load_split('train')
        figs=viz.eda_figures(X.assign(price=y))
        self.assertEqual(len(figs),9)
        for name,fig in figs.items():
            with self.subTest(name=name):
                self.assertTrue(fig.axes);fig.canvas.draw()

if __name__=='__main__': unittest.main()

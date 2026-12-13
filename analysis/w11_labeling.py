"""11주차 · 불량 판정과 라벨링 — defect_labeling_practice.ipynb 셀 1~7 재현 → build/data_w11.js"""
import json, os
import numpy as np, pandas as pd
from math import erf, sqrt
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import confusion_matrix, accuracy_score
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H)
a = pd.read_csv(os.path.join(R, 'data', 'ai4i_2024_mini_v2.csv'), dtype={'UID': str}); d = pd.read_csv(os.path.join(R, 'data', 'defect_judgement_v2.csv'))
O = {'n': len(d), 'ab': int((d.nomal_abnormal == 'abnormal').sum())}
w = d.with_mm; mu, sd = w.mean(), w.std(); Phi = lambda z: .5 * (1 + erf(z / sqrt(2)))
O.update(mu=round(mu, 3), sd=round(sd, 3), in1=round(((w - mu).abs() <= sd).mean() * 100, 1), in2=round(((w - mu).abs() <= 2 * sd).mean() * 100, 1),
         out=int(((w < 4.75) | (w > 5.25)).sum()), exp_out=round(((1 - Phi((5.25 - mu) / sd)) + Phi((4.75 - mu) / sd)) * 100, 1),
         cpk=round(min(5.25 - mu, mu - 4.75) / (3 * sd), 2), wmax=float(w.max()), z=round((w.max() - mu) / sd, 2))
O['hist'] = np.histogram(w, bins=np.arange(4.6, 5.42, 0.02))[0].tolist()
rule = pd.DataFrame({'폭': w.between(4.75, 5.25), '거칠기': d.surface_roughness_um <= 5.0, '초음파': (d.UT_dB - d.UT_dB.mean()).abs() <= 3 * d.UT_dB.std(), '온도': d.oven_temp_c.between(180, 215)})
O['rule_fail'] = {k: int(v) for k, v in (~rule).sum().items()}
d['cl'] = np.where(rule.all(1), 'pass', 'fail')
O['xtab'] = pd.crosstab(d.cl, d.nomal_abnormal).loc[['fail', 'pass'], ['abnormal', 'nomal']].values.tolist()
y = (d.nomal_abnormal == 'abnormal').astype(int); cv = StratifiedKFold(5, shuffle=True, random_state=0)
def rep(X, yy, m):
    p = cross_val_predict(m, X, yy, cv=cv); tn, fp, fn, tp = confusion_matrix(yy, p).ravel(); return [round(accuracy_score(yy, p) * 100, 1), int(tp), int(tp + fn), int(fp)]
Xd = d[['with_mm', 'surface_roughness_um', 'UT_dB', 'oven_temp_c']]; Xa = a[['air_temp_k', 'process_temp_k', 'rotational_speed_rpm', 'torque_nm', 'tool_wear_min', 'temp_diff']]
O['models'] = [['판정 · 로지스틱'] + rep(Xd, y, LogisticRegression(max_iter=1000)), ['판정 · 로지스틱(균형)'] + rep(Xd, y, LogisticRegression(max_iter=1000, class_weight='balanced')),
               ['판정 · 나무(균형)'] + rep(Xd, y, DecisionTreeClassifier(max_depth=3, class_weight='balanced', random_state=0)), ['AI4I · 나무'] + rep(Xa, a.machine_failure, DecisionTreeClassifier(max_depth=3, random_state=0))]
O['ut'] = d.groupby('nomal_abnormal').UT_dB.agg(['count', 'mean', 'std']).round(1).reset_index().values.tolist()
O['ut_hist'] = {k: np.histogram(d.loc[d.nomal_abnormal == k, 'UT_dB'], bins=np.arange(42, 82, 2))[0].tolist() for k in ['nomal', 'abnormal']}
O['pareto'] = a[['twf', 'hdf', 'osf', 'pwf', 'rnf']].sum().to_dict(); O['fail'] = int(a.machine_failure.sum())
open(os.path.join(R, 'build', 'data_w11.js'), 'w', encoding='utf-8').write('var D11=' + json.dumps(O, ensure_ascii=False, separators=(',', ':'), default=lambda o: o.item() if hasattr(o, 'item') else str(o)) + ';\n')
for k, v in O.items():
    if 'hist' not in k: print(k, v)

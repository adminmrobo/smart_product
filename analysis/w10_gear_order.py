"""10주차 · A편 기어 품질·수명 + B편 원가·납기 — lab-a / lab-b 노트북을 그대로 재현.
  python3 analysis/w10_gear_order.py → build/data_w10.js
"""
import json, os, warnings
warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, shap
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix, mean_absolute_error, r2_score, recall_score
from sklearn.inspection import permutation_importance
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H)
df = pd.read_csv(os.path.join(R, 'data', 'gear_inspection.csv'))
O = {'shape': list(df.shape), 'labels': df['label'].value_counts().to_dict(), 'na': {k: int(v) for k, v in df.isna().sum().items() if v}}
O['batch'] = df.groupby('heat_treat_batch')['life_krev'].agg(['mean', 'count']).round(1).reset_index().values.tolist()
O['batch_label'] = pd.crosstab(df.heat_treat_batch, df.label).reset_index().values.tolist()
O['batch_wear'] = df.groupby('heat_treat_batch')['tooth_wear'].mean().round(3).to_dict()
O['corr'] = {c: round(df[c].corr(df.life_krev), 3) for c in ['tooth_wear', 'surface_roughness', 'vibration', 'oil_temp', 'load_cycles']}
O['corr_pair'] = round(df[['tooth_wear', 'surface_roughness', 'vibration', 'oil_temp']].corr().values[np.triu_indices(4, 1)].min(), 2)
O['pts'] = df[['tooth_wear', 'life_krev', 'label', 'heat_treat_batch']].values.tolist()
d = df.copy()
d['batch_B'] = (d['heat_treat_batch'] == 'HT-B').astype(int); d['batch_C'] = (d['heat_treat_batch'] == 'HT-C').astype(int)
num = ['tooth_wear', 'surface_roughness', 'vibration', 'oil_temp', 'load_cycles', 'batch_B', 'batch_C']
d[num] = d[num].fillna(d[num].median())
X = d[num]; yl = d['label']; yf = d['life_krev']
X_tr, X_te, yl_tr, yl_te, yf_tr, yf_te = train_test_split(X, yl, yf, test_size=0.3, random_state=42, stratify=yl)
clf = RandomForestClassifier(n_estimators=300, random_state=42).fit(X_tr, yl_tr); p = clf.predict(X_te)
O['acc'] = round(float((p == yl_te).mean()), 3); O['n_test'] = len(X_te)
L = ['good', 'defect', 'uncertain']; O['cm'] = confusion_matrix(yl_te, p, labels=L).tolist()
O['recall'] = {k: round(float(recall_score(yl_te, p, labels=[k], average=None)[0]), 3) for k in L}
pr = clf.predict_proba(X_te); O['proba_low'] = int((pr.max(1) < 0.6).sum())
reg = RandomForestRegressor(n_estimators=300, random_state=42).fit(X_tr, yf_tr); lp = reg.predict(X_te)
O['r2'] = round(r2_score(yf_te, lp), 3); O['mae'] = round(mean_absolute_error(yf_te, lp), 1)
O['resid'] = [[round(float(a), 1), round(float(b - a), 1)] for a, b in zip(lp, yf_te.values)]
r = permutation_importance(reg, X_te, yf_te, n_repeats=10, random_state=42)
O['perm'] = pd.Series(r.importances_mean, index=num).sort_values(ascending=False).round(3).to_dict()
ex = shap.TreeExplainer(reg); sv = ex(X_te)
O['shap_imp'] = pd.Series(np.abs(sv.values).mean(0), index=num).sort_values(ascending=False).round(2).to_dict()
O['shap_base'] = round(float(np.ravel(sv.base_values)[0]), 1)
i0 = int(np.argmin(lp))  # 수명이 가장 짧게 예측된 기어
O['wf'] = {'pred': round(float(lp[i0]), 1), 'actual': float(yf_te.values[i0]), 'items': sorted([[c, round(float(v), 1), float(X_te.iloc[i0][c])] for c, v in zip(num, sv.values[i0])], key=lambda t: -abs(t[1]))}
# 누설 함정: life_krev 를 입력에 넣으면
Xl = X.copy(); Xl['life_krev'] = yf
c2 = RandomForestClassifier(n_estimators=300, random_state=42).fit(Xl.loc[X_tr.index], yl_tr)
O['leak_acc'] = round(float((c2.predict(Xl.loc[X_te.index]) == yl_te).mean()), 3)
# ── B편
s = pd.read_csv(os.path.join(R, 'data', 'order_scenarios.csv'))
DL, PEN, CAP, ML = 21, 400, 3000, 1.5
def totals(fm=1.0, dl=DL, pen=PEN):
    t = s.copy(); t['freight'] = t['freight'] * fm; t['arrival'] = t.make_days + t.ship_days
    t['late'] = (t.arrival - dl).clip(lower=0); t['penalty'] = (t.late * pen).clip(upper=CAP)
    t['total'] = t.mfg_cost + t.rework_ev + t.freight + t.penalty; t['ok'] = t.life_margin >= ML; return t
b = totals()
O['orders'] = b[['combo', 'grade', 'speed', 'shipping', 'make_days', 'ship_days', 'arrival', 'late', 'mfg_cost', 'rework_ev', 'freight', 'penalty', 'total', 'life_margin', 'ok']].values.tolist()
ok = b[b.ok].sort_values('total'); O['winner'] = ok.iloc[0].combo; O['runner'] = ok.iloc[1].combo; O['gap'] = int(ok.iloc[1].total - ok.iloc[0].total)
allw = b.sort_values('total'); O['nocon_winner'] = allw.iloc[0].combo + ' ' + str(int(allw.iloc[0].total))
O['sens'] = {k: totals(**kw)[lambda t: t.ok].sort_values('total')[['combo', 'total']].head(3).values.tolist() for k, kw in [('base', {}), ('fr13', {'fm': 1.3}), ('dl18', {'dl': 18})]}
O['breakeven'] = round((1500 - 300) / PEN, 1)
O['penalty_1pct'] = totals(pen=200)[lambda t: t.ok].sort_values('total')[['combo', 'total']].head(3).values.tolist()
open(os.path.join(R, 'build', 'data_w10.js'), 'w', encoding='utf-8').write('var D10=' + json.dumps(O, ensure_ascii=False, separators=(',', ':'), default=lambda o: o.item() if hasattr(o, 'item') else str(o)) + ';\n')
for k, v in O.items():
    if k not in ('pts', 'resid', 'orders'): print(k, v)
print(pd.DataFrame(O['orders'], columns=['c', 'g', 'sp', 'sh', 'mk', 'shd', 'arr', 'late', 'mfg', 'rw', 'fr', 'pen', 'tot', 'lm', 'ok']).to_string())

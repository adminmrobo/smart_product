"""9주차 · 시멘트 강도와 원가 — 6주차 실습 지침서(Colab) 셀 5~20 + 별지 OLS + LR·RF 비교를 그대로 재현.
  python3 analysis/w09_cement.py  → build/data_w09.js (위젯용 숫자) 와 화면 출력
"""
import json, os, time, warnings
warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, xgboost as xgb, shap, statsmodels.api as sm
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from scipy.optimize import differential_evolution, NonlinearConstraint
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H)
df = pd.read_csv(os.path.join(R, 'data', 'cement_batches.csv'))
O = {}
O['n'] = len(df); O['desc'] = df['strength_28d'].describe().round(2).to_dict()
y = df['strength_28d']
# 상관
cc = ['blaine', 'mill_kwh', 'slag', 'free_CaO', 'kiln_temp', 'CaO', 'SiO2', 'clinker', 'o2_pct']
O['corr_y'] = {c: round(df[c].corr(y), 3) for c in cc}
O['corr_blaine_mill'] = round(df.blaine.corr(df.mill_kwh), 3)
O['corr_temp_fcao'] = round(df.kiln_temp.corr(df.free_CaO), 3)
# OLS
def ols(cols):
    m = sm.OLS(y, sm.add_constant(df[cols])).fit()
    return {'r2': round(m.rsquared, 3), 'coef': {k: float(v) for k, v in m.params.items()}, 'p': {k: float(v) for k, v in m.pvalues.items()}}
O['ols1'] = ols(['blaine']); O['ols4'] = ols(['blaine', 'slag', 'free_CaO', 'kiln_temp'])
O['ols_ox'] = ols(['CaO', 'SiO2', 'Al2O3', 'Fe2O3', 'blaine', 'slag'])
O['ols_all'] = ols([c for c in df.columns if c not in ('batch_id', 'strength_28d')])
# 산점도 표본 (blaine-강도, 온도-강도) 300점
S = df.sample(300, random_state=1)
O['sc'] = S[['blaine', 'kiln_temp', 'free_CaO', 'strength_28d']].round(2).values.tolist()
# XGBoost (6주차 지침서 셀 5)
X = df.drop(columns=['batch_id', 'strength_28d'])
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
PARAMS = dict(n_estimators=400, max_depth=4, learning_rate=0.05, subsample=0.9, random_state=42)
model = xgb.XGBRegressor(**PARAMS).fit(X_tr, y_tr); pred = model.predict(X_te)
O['xgb'] = {'r2': round(r2_score(y_te, pred), 3), 'rmse': round(mean_squared_error(y_te, pred) ** .5, 2)}
sv = shap.TreeExplainer(model)(X_te)
O['base'] = round(float(sv.base_values[0]), 2)
O['addcheck'] = float(np.abs(sv.values.sum(1) + sv.base_values - pred).max())
O['wf'] = {'pred': round(float(pred[0]), 2), 'items': sorted([[c, round(float(v), 2), float(X_te.iloc[0][c])] for c, v in zip(X.columns, sv.values[0])], key=lambda t: -abs(t[1]))}
imp1 = pd.Series(np.abs(sv.values).mean(0), index=X.columns).sort_values(ascending=False)
O['imp1'] = imp1.round(3).to_dict()
# 비스웜 요약: 변수별 (값 사분위 색, shap) 표본 120점
bs = {}
for c in imp1.index[:8]:
    j = list(X.columns).index(c); v = X_te[c].values; s = sv.values[:, j]
    q = (pd.Series(v).rank(pct=True).values)
    idx = np.random.default_rng(0).choice(len(v), 140, replace=False)
    bs[c] = [[round(float(s[i]), 2), round(float(q[i]), 2)] for i in idx]
O['bee'] = bs
# 의존도 blaine
j = list(X.columns).index('blaine')
dep = sorted(zip(X_te['blaine'].values, sv.values[:, j]))
O['dep_blaine'] = [[int(a), round(float(b), 2)] for a, b in dep[::2]]
# 파생 변수
def add_features(d):
    d = d.copy()
    d['LSF'] = d.CaO / (2.8 * d.SiO2 + 1.18 * d.Al2O3 + 0.65 * d.Fe2O3)
    d['SM'] = d.SiO2 / (d.Al2O3 + d.Fe2O3)
    d['AM'] = d.Al2O3 / d.Fe2O3.clip(lower=0.5)
    d['C3S'] = 4.071 * d.CaO - 7.600 * d.SiO2 - 6.718 * d.Al2O3 - 1.430 * d.Fe2O3 - 2.852 * d.SO3
    d['C2S'] = 2.867 * d.SiO2 - 0.7544 * d.C3S
    return d
X2 = add_features(X).drop(columns=['CaO', 'SiO2'])
X2_tr, X2_te = X2.loc[X_tr.index], X2.loc[X_te.index]
model2 = xgb.XGBRegressor(**PARAMS).fit(X2_tr, y_tr); pred2 = model2.predict(X2_te)
RMSE = mean_squared_error(y_te, pred2) ** .5
O['xgb2'] = {'r2': round(r2_score(y_te, pred2), 3), 'rmse': round(RMSE, 2)}
sv2 = shap.TreeExplainer(model2)(X2_te)
imp2 = pd.Series(np.abs(sv2.values).mean(0), index=X2.columns).sort_values(ascending=False)
O['imp2'] = imp2.round(3).to_dict()
O['lsf_range'] = [round(float(add_features(X).LSF.min()), 3), round(float(add_features(X).LSF.max()), 3), round(float(add_features(X).LSF.mean()), 3)]
# 상호작용·교란
c3s = X2_te['C3S'].values; s_c3s = sv2[:, 'C3S'].values
O['inter'] = {}
for nm, mk in [('low', X2_te.slag <= 0.05), ('high', X2_te.slag >= 0.20)]:
    O['inter'][nm] = round(float(np.polyfit(c3s[mk], s_c3s[mk], 1)[0]), 2)
O['temp_corr'] = round(df.kiln_temp.corr(df.strength_28d), 2)
O['temp_shap_slope'] = round(float(np.polyfit(X_te.kiln_temp, sv[:, 'kiln_temp'].values, 1)[0] * 10), 2)
# LR vs RF (선택 실습: Colab 회귀 코드)
sc = StandardScaler().fit(X_tr)
lr = LinearRegression().fit(sc.transform(X_tr), y_tr); rf = RandomForestRegressor(n_estimators=100, random_state=42).fit(sc.transform(X_tr), y_tr)
def ev(m):
    a = m.predict(sc.transform(X_tr)); b = m.predict(sc.transform(X_te))
    return {'tr': round(r2_score(y_tr, a), 3), 'te': round(r2_score(y_te, b), 3), 'rmse': round(mean_squared_error(y_te, b) ** .5, 2), 'mae': round(mean_absolute_error(y_te, b), 2)}
O['lr'] = ev(lr); O['rf'] = ev(rf)
O['rf_imp'] = pd.Series(rf.feature_importances_, index=X.columns).sort_values(ascending=False).round(3).head(6).to_dict()
O['xgb_tr'] = round(r2_score(y_tr, model.predict(X_tr)), 3)
# 2부 최적화 (6주차 지침서 셀 15~20)
FEATS = list(X2.columns); BOOSTER = model2.get_booster()
base = df.tail(300).drop(columns=['batch_id', 'strength_28d']).mean(); base['flyash'] = 0.0
PRICE = dict(clinker=60000, slag=25000, limestone=8000, gypsum=30000); KWH = 150
unpack = lambda x: (x[0], x[1], x[2], 1 - x[0] - x[1] - x[2], x[3])
millk = lambda s, b: 40 + 0.012 * (b - 3600) + 30 * (s - 0.10)
def cost(x):
    c, s, l, g, b = unpack(x); return c * PRICE['clinker'] + s * PRICE['slag'] + l * PRICE['limestone'] + g * PRICE['gypsum'] + KWH * millk(s, b)
ROW0 = add_features(pd.DataFrame([base]))[FEATS].values[0].astype(float)
IDX = {k: FEATS.index(k) for k in ['clinker', 'slag', 'limestone', 'gypsum', 'blaine', 'mill_kwh']}
def make_row(c, s, l, g, b):
    r = ROW0.copy(); r[IDX['clinker']], r[IDX['slag']], r[IDX['limestone']], r[IDX['gypsum']], r[IDX['blaine']] = c, s, l, g, b
    r[IDX['mill_kwh']] = millk(s, b); return r.reshape(1, -1)
pstr = lambda x: float(BOOSTER.inplace_predict(make_row(*unpack(x)))[0])
so3 = lambda x: unpack(x)[0] * base['SO3'] + unpack(x)[3] * 44
O['check'] = [[cost(x), round(pstr(x), 1)] for x in ([0.80, 0.10, 0.05, 3600], [0.70, 0.20, 0.05, 3600])]
TARGET = 42.5; MARGIN = round(1.65 * RMSE, 1); O['margin'] = MARGIN; O['goal'] = TARGET + MARGIN
bounds = [(0.65, 0.95), (0.0, 0.25), (0.0, 0.05), (3200, 4200)]
cons = lambda t: [NonlinearConstraint(pstr, t, np.inf), NonlinearConstraint(lambda x: unpack(x)[3], 0.03, 0.06), NonlinearConstraint(so3, 0, 3.5)]
solve = lambda t: differential_evolution(cost, bounds, constraints=cons(t), seed=0, tol=1e-7, maxiter=200, popsize=15, polish=False)
t0 = time.time(); sc_rows = []
for ps in [25000, 45000, 60000]:
    PRICE['slag'] = ps; r = solve(TARGET + MARGIN); c, s, l, g, b = unpack(r.x)
    sc_rows.append([ps, round(c, 3), round(s, 3), round(l, 3), round(g, 3), int(round(b)), int(round(r.fun)), round(pstr(r.x), 1), round(so3(r.x), 2)])
O['scen'] = sc_rows; O['scen_sec'] = round(time.time() - t0, 1)
PRICE['slag'] = 25000; par = []
for t in range(43, 50): par.append([t, int(round(solve(t).fun))])
O['pareto'] = par; O['pareto_slope'] = int(round(np.diff([p[1] for p in par]).mean()))
# 강도 계산기용 격자: slag 0~0.25 (0.025 간격) × blaine 3200~4200 (100 간격), clinker = 0.95 - slag - 0.05 이하로 맞춤 (limestone 0.05·gypsum 0.05 고정 → clinker = 0.90 - slag)
G = []
for s in np.round(np.arange(0, 0.2501, 0.025), 3):
    row = []
    for b in range(3200, 4201, 100):
        x = [round(0.90 - s, 3), s, 0.05, b]; row.append([round(pstr(x), 2), int(round(cost(x)))])
    G.append(row)
O['grid'] = G
# 데이터 범위
O['range'] = {k: [float(df[k].min()), float(df[k].max())] for k in ['clinker', 'slag', 'limestone', 'gypsum', 'blaine']}
json.dump(O, open('/tmp/w09.json', 'w'), ensure_ascii=False)
open(os.path.join(R, 'build', 'data_w09.js'), 'w', encoding='utf-8').write('var D9=' + json.dumps(O, ensure_ascii=False, separators=(',', ':')) + ';\n')
for k in ['desc', 'corr_y', 'corr_blaine_mill', 'corr_temp_fcao', 'xgb', 'xgb2', 'base', 'addcheck', 'imp1', 'imp2', 'inter', 'temp_corr', 'temp_shap_slope', 'lr', 'rf', 'rf_imp', 'xgb_tr', 'check', 'margin', 'scen', 'scen_sec', 'pareto', 'pareto_slope', 'lsf_range', 'range']: print(k, O[k])
print('wf', O['wf']['pred'], O['wf']['items'][:6])
for k in ['ols1', 'ols4', 'ols_ox', 'ols_all']: print(k, O[k]['r2'], {a: (round(b, 4), round(O[k]['p'][a], 4)) for a, b in O[k]['coef'].items()})

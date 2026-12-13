"""8주차 · 중간고사 레포트(경기정밀) — 과제 안내 프롬프트 01~03을 데이터로 직접 계산.
  python3 analysis/w08_midterm.py → build/data_mid.js
"""
import json, os
import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H)
L = pd.read_csv(os.path.join(R, 'data', 'gyeonggi_line_log.csv'), encoding='utf-8-sig')
M = pd.read_csv(os.path.join(R, 'data', 'gyeonggi_monthly.csv'))
O = {'L_shape': list(L.shape), 'na': {k: int(v) for k, v in L.isna().sum().items()}, 'dup': int(L.duplicated().sum())}
NR = {'barrel_temp_c': (210, 220), 'mold_temp_c': (46, 50), 'injection_pressure_bar': (160, 170), 'cycle_time_sec': (27, 30), 'part_weight_g': (40.0, 42.0)}
num = list(NR)
for c in num: L[c] = pd.to_numeric(L[c], errors='coerce')
O['desc'] = {c: [round(float(L[c].min()), 2), round(float(L[c].median()), 2), round(float(L[c].max()), 2)] for c in num}
# 정상 범위 밖 (결측 제외), 그중 '크게' 벗어난 값(-999, 9999 등 또는 범위 폭의 5배 이상)
out = {}; extreme = {}
for c, (lo, hi) in NR.items():
    v = L[c].dropna(); o = v[(v < lo) | (v > hi)]; out[c] = int(len(o))
    w = hi - lo; e = v[(v < lo - 5 * w) | (v > hi + 5 * w)]; extreme[c] = sorted(set(e.round(2).tolist()))[:8]
    O.setdefault('extreme_n', {})[c] = int(len(e))
O['out'] = out; O['extreme'] = extreme
# 값 분포 엿보기: 압력 상위·하위
O['press_top'] = L['injection_pressure_bar'].dropna().sort_values().tail(8).tolist(); O['press_low'] = L['injection_pressure_bar'].dropna().sort_values().head(6).tolist()
O['defect'] = L['defect_type'].value_counts(dropna=False).to_dict()
O['machine'] = L['machine'].value_counts(dropna=False).to_dict(); O['shift'] = L['shift'].value_counts(dropna=False).to_dict()
# 정제: 중복 제거 → 압력의 '크게 벗어난 값' 제외 (결측은 평균 계산에서 자동 제외)
p = 'injection_pressure_bar'
before = L[p].mean()
D = L.drop_duplicates()
lo, hi = NR[p]; w = hi - lo
C1 = D[~((D[p] < lo - 5 * w) | (D[p] > hi + 5 * w))]
O['press_mean'] = {'before': round(float(before), 2), 'dedup': round(float(D[p].mean()), 2), 'clean': round(float(C1[p].mean()), 2), 'median_before': round(float(L[p].median()), 2), 'n_before': int(L[p].notna().sum()), 'n_clean': int(C1[p].notna().sum())}
# 단위 혼재 의심: 압력이 MPa(16~17) 또는 psi(2300~2500)로 적힌 것
O['press_units'] = {'mpa_like': int(((L[p] > 10) & (L[p] < 25)).sum()), 'psi_like': int(((L[p] > 2000) & (L[p] < 3000)).sum())}
O['weight_units'] = {'kg_like': int(((L['part_weight_g'] > 0) & (L['part_weight_g'] < 1)).sum())}
O['temp_units'] = {'F_like': int((L['barrel_temp_c'] > 380).sum())}
# ── 월별
M['year'] = M.month.str[:4]
yr = M.groupby('year').production_qty.sum()
O['annual'] = [[y, int(v)] for y, v in yr.items()]
O['yoy'] = [None] + [round((yr.iloc[i] / yr.iloc[i - 1] - 1) * 100, 1) for i in range(1, 3)]
O['monthly'] = M[['month', 'operating_days', 'production_qty', 'defect_rate_pct', 'new_worker_ratio_pct', 'avg_ambient_temp_c', 'coolant_temp_c', 'order_qty']].values.tolist()
M['mm'] = M.month.str[5:]
O['mon_mean'] = M.groupby('mm').production_qty.mean().round(0).astype(int).to_dict()
O['mon_days'] = M.groupby('mm').operating_days.mean().round(1).to_dict()
low = {}
for y in ['2023', '2024', '2025']:
    s = M[M.year == y].set_index('mm').production_qty; low[y] = s.nsmallest(3).index.tolist()
O['low3'] = low
M['per_day'] = M.production_qty / M.operating_days
O['perday_mean'] = M.groupby('mm').per_day.mean().round(0).astype(int).to_dict()
O['plan2026'] = M[M.month.isin(['2025-01', '2025-02', '2025-03'])][['month', 'production_qty', 'operating_days']].values.tolist()
O['jan_mar_3y'] = M[M.mm.isin(['01', '02', '03'])][['month', 'production_qty']].values.tolist()
r = M.defect_rate_pct.corr(M.new_worker_ratio_pct); O['r_def_new'] = round(float(r), 2)
O['r_matrix'] = {c: round(float(M.defect_rate_pct.corr(M[c])), 2) for c in ['new_worker_ratio_pct', 'avg_ambient_temp_c', 'coolant_temp_c', 'operating_days', 'production_qty', 'order_qty']}
O['r_new_temp'] = round(float(M.new_worker_ratio_pct.corr(M.avg_ambient_temp_c)), 2)
O['r_new_cool'] = round(float(M.new_worker_ratio_pct.corr(M.coolant_temp_c)), 2)
# 7·8월 제외 상관
nm = ~M.mm.isin(['07', '08']); O['r_wo_summer'] = round(float(M[nm].defect_rate_pct.corr(M[nm].new_worker_ratio_pct)), 2)
O['scatter'] = M[['new_worker_ratio_pct', 'defect_rate_pct', 'month']].values.tolist()
open(os.path.join(R, 'build', 'data_mid.js'), 'w', encoding='utf-8').write('var DM=' + json.dumps(O, ensure_ascii=False, separators=(',', ':'), default=lambda o: o.item() if hasattr(o, 'item') else str(o)) + ';\n')
for k, v in O.items():
    if k not in ('monthly', 'scatter'): print(k, v)

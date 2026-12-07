"""Stage 5 (2026-12-07): old experiments 1 (all) and 2a (metal), xi + 0.05, at cost shares 0, 0.5, 1 and 1.5 on the
baseline recalibrated after the price-index fix in E_pW. Same code as notes/stage0/run_costsweep_full.py (cost booked as
waste services), so the difference to notes/stage0/run_costsweep_full.csv is the effect of the fix alone."""
import os, sys, time, pickle
import numpy as np, pandas as pd
t_start = time.time()
def log(msg): print(f'[{time.time()-t_start:8.1f}s] {msg}', flush=True)
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..')); MAIN = os.path.abspath(os.path.join(PROJ, '..', '..'))
os.chdir(os.path.join(MAIN, 'py')); sys.path.insert(0, os.path.join(MAIN, 'py'))
from auxfuncs import *
import mCGE
os.chdir(os.path.join(PROJ, 'py')); sys.path.insert(0, os.path.join(PROJ, 'py'))
import report, experiments
os.chdir(PROJ)
YEAR, DXI = 2030, 0.05
CS = [0.0, 0.5, 1.0, 1.5]

M = mCGE.WasteManagementCGE.load(os.path.join(PROJ, 'data', 'vMain2019CGE'))
db0 = M.db.copy(); Rep = report.Standard(db0); d0 = Rep(db0, {}); d0['db'] = db0
t0 = 2019
pWext = db0('pWext').xs(t0, level='t'); log('baseline pWext (fee per tonne external waste) by (s,m): ' + str(pWext.round(3).to_dict()))
def priceRatio(db):
    n2mk = db('n2m2k2o').droplevel('o')
    p = adj.rc_pd(db('p'), n2mk.get_level_values('n')); q = adj.rc_pd(db('qD'), n2mk.get_level_values('n')).groupby(['t', 'n']).sum()
    pv = (p * q).dropna()
    pmk = adjMultiIndex.applyMult(pv, n2mk).groupby(['t', 'm', 'k']).sum() / adjMultiIndex.applyMult(q.reindex(pv.index), n2mk).groupby(['t', 'm', 'k']).sum()
    return (pmk.xs('R', level='k') / pmk.xs('V', level='k')).rename('pR_pV')
ratio = priceRatio(db0)
def rebound(dexp, dq): return ((dexp - dq) / dexp).dropna()

rows = []
for key, m in [('IRRall', None), ('IRRmetal', pd.Index(['Metal'], name='m'))]:
    for c in CS:
        di = experiments.runIRR(M, Rep, d0, m=m, Δ=DXI, c=c, costBase='full')
        dexp = di['Δexp_mass']; dQv = di['ΔQv'];  dexp_val = (dexp * ratio.reindex(dexp.index)).dropna()  # Δexp_mass: one-for-one; Rep's Δexp is already the value benchmark (report.py, Sept 2026)
        out = dict(exp=key, c=c, cost_metal=float(di['cost'].xs(('other', 'Metal'))),
                   dQvTot_pct=float(di['ΔQvTot_QvTot'].xs(YEAR)) * 100, dQrTot_pct=float(di['ΔQrTot_QrTot'].xs(YEAR)) * 100,
                   Rb_mass=float(rebound(dexp.groupby('t').sum(), dQv.groupby('t').sum()).xs(YEAR)),
                   Rb_value=float(rebound(dexp_val.groupby('t').sum(), dQv.groupby('t').sum()).xs(YEAR)),
                   realGDP_pct=float((di['RealGDP'] / d0['RealGDP'] - 1).xs(YEAR)) * 100,
                   dQvTot_pct_2050=float(di['ΔQvTot_QvTot'].xs(2050)) * 100)
        log(f"{key:9s} c={c:4.2f} intRcCost(other,Metal)={out['cost_metal']:.3f}: virgin {out['dQvTot_pct']:+.3f}% (2050 {out['dQvTot_pct_2050']:+.3f}%)  Rb_mass={out['Rb_mass']:.4f} Rb_value={out['Rb_value']:.4f} GDP={out['realGDP_pct']:+.4f}%")
        rows.append(out); pd.DataFrame(rows).to_csv(os.path.join(HERE, 'exp1_after_fix.csv'), index=False)
    t = pd.DataFrame(rows); t = t[t.exp == key]
    y = t.dQvTot_pct.values; x = t.c.values
    cross = [x[i] + (0 - y[i]) * (x[i+1] - x[i]) / (y[i+1] - y[i]) for i in range(len(x) - 1) if y[i] * y[i+1] < 0]
    log(f'{key}: c* (virgin change = 0) = ' + (f'{cross[0]:.3f}' if cross else 'not in range'))
log('DONE')

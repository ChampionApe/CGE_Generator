"""Stage 3, R2-6: the calibrated counterpart of Proposition 2's elasticity as a sufficient statistic.

Sweeps the elasticity of substitution in (i) the KELM nest (material-service aggregate vs capital,
energy and labour: sigma_z) and (ii) KELM and RxE jointly (also materials vs services: sigma_zym),
recalibrating the model at each value, and runs experiment 1 (xi + 0.05) at cost shares c in CS.
Reports the 2030 rebound rate, the virgin-use change and the sign-switching cost share c*(sigma).
GAMS46 + PYTHONUTF8=1. Output: elasticity_sweep.csv."""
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
SIG = [0.1, 0.2, 0.35, 0.5, 0.64, 0.8, 0.9, 1.2, 1.5]   # 0.95 on KELM hangs in GAMS model generation; values > 1 last
CS = [0.0, 0.5, 1.0, 1.5]
NESTS = {'KELM': ['KELM'], 'both': ['KELM', 'RxE']}

def priceRatio(db):
    n2mk = db('n2m2k2o').droplevel('o')
    p = adj.rc_pd(db('p'), n2mk.get_level_values('n')); q = adj.rc_pd(db('qD'), n2mk.get_level_values('n')).groupby(['t', 'n']).sum()
    pv = (p * q).dropna()
    pmk = adjMultiIndex.applyMult(pv, n2mk).groupby(['t', 'm', 'k']).sum() / adjMultiIndex.applyMult(q.reindex(pv.index), n2mk).groupby(['t', 'm', 'k']).sum()
    return (pmk.xs('R', level='k') / pmk.xs('V', level='k')).rename('pR_pV')
def rebound(dexp, dq): return ((dexp - dq) / dexp).dropna()

CSV = os.path.join(HERE, 'elasticity_sweep.csv')
rows = pd.read_csv(CSV).to_dict('records') if os.path.exists(CSV) else []          # resume: keep completed points
done = {(r['nest'], r['sigma']) for r in rows if sum(1 for q in rows if q['nest'] == r['nest'] and q['sigma'] == r['sigma']) == len(CS)}
rows = [r for r in rows if (r['nest'], r['sigma']) in done]
log(f'resuming; completed points: {sorted(done)}')
for nest, nodesN in NESTS.items():
    for σ in SIG:
        if (nest, σ) in done: continue
        try:
          M = mCGE.WasteManagementCGE.load(os.path.join(PROJ, 'data', 'vMain2019CGE'))
          m = M.get('map', m='P').union(M.get('map', m='W'))
          nodes = m[m.get_level_values('n').isin(nodesN)].droplevel('nn').unique()
          M.db.aom(pd.Series(σ, index=nodes, name='sigma'), priority='second'); M.db.mergeInternal()
          t0 = time.time(); base = M.solve(state='C'); tc = time.time() - t0
          [M.db.__setitem__(k, base[k]) for k in M.db.getTypes(['var'])]
          Rep = report.Standard(base); d0 = Rep(base, {}); d0['db'] = base; ratio = priceRatio(base)
          log(f'{nest} sigma={σ}: calibrated in {tc:.1f}s ({len(nodes)} nodes)')
          for c in CS:
              di = experiments.runIRR(M, Rep, d0, Δ=DXI, c=c)
              dexp, dQv = di['Δexp_mass'], di['ΔQv'];  dexp_val = (dexp * ratio.reindex(dexp.index)).dropna()  # Δexp_mass: one-for-one; Rep's Δexp is already the value benchmark (report.py, Sept 2026)
              rows.append(dict(nest=nest, sigma=σ, c=c,
                               dQvTot_pct=float(di['ΔQvTot_QvTot'].xs(YEAR)) * 100, dQrTot_pct=float(di['ΔQrTot_QrTot'].xs(YEAR)) * 100,
                               Rb_mass=float(rebound(dexp.groupby('t').sum(), dQv.groupby('t').sum()).xs(YEAR)),
                               Rb_value=float(rebound(dexp_val.groupby('t').sum(), dQv.groupby('t').sum()).xs(YEAR)),
                               realGDP_pct=float((di['RealGDP'] / d0['RealGDP'] - 1).xs(YEAR)) * 100,
                               L_pct=float((di['db']('qS').xs(('HH', 'L'), level=('s', 'n')) / base('qS').xs(('HH', 'L'), level=('s', 'n')) - 1).xs(YEAR)) * 100))
              log(f"   c={c}: virgin {rows[-1]['dQvTot_pct']:+.3f}%  Rb={rows[-1]['Rb_mass']:.3f}  GDP {rows[-1]['realGDP_pct']:+.4f}%  L {rows[-1]['L_pct']:+.4f}%")
          pd.DataFrame(rows).to_csv(os.path.join(HERE, 'elasticity_sweep.csv'), index=False)
        except Exception as e:
            log(f'{nest} sigma={σ}: FAILED ({type(e).__name__}); skipped'); continue

t = pd.DataFrame(rows)
out = []
for (nest, σ), g in t.groupby(['nest', 'sigma']):
    g = g.sort_values('c'); x, y = g.c.values, g.dQvTot_pct.values
    cross = [x[i] + (0 - y[i]) * (x[i+1] - x[i]) / (y[i+1] - y[i]) for i in range(len(x) - 1) if y[i] * y[i+1] <= 0 and y[i] != y[i+1]]
    if not cross and y[-1] > 0:      # extrapolate linearly from the last two points
        cross = [x[-2] + (0 - y[-2]) * (x[-1] - x[-2]) / (y[-1] - y[-2])]
    out.append(dict(nest=nest, sigma=σ, c_star=cross[0] if cross else np.nan, Rb0=float(g[g.c == 0].Rb_mass.iloc[0]), dQv0=float(g[g.c == 0].dQvTot_pct.iloc[0])))
cs = pd.DataFrame(out); cs.to_csv(os.path.join(HERE, 'elasticity_cstar.csv'), index=False)
pd.set_option('display.width', 200); print(cs.round(3).to_string(index=False))
log('DONE')

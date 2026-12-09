"""Stage 5 (2026-12-09): is the positive welfare change of the two taxes a terms-of-trade effect?
Export demand is Armington with elasticity 6, so a tax that restricts exports raises their price. The model is
recalibrated with export demand elasticities of 12 and 20, and the two taxes (at the rates of section 5), the metal
experiment and the subsidy on recycled inputs are rerun, every solve with a status check.
-> notes/stage5/welfare_tot.csv     PYTHONUTF8=1 python notes/stage5/welfare_tot.py"""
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
os.chdir(PROJ); sys.path.insert(0, HERE)
import solvecheck
YEAR, T0 = 2030, 2019
with open(os.path.join(PROJ, 'results', 'vMain_shocks_matched'), 'rb') as f: RATES = pickle.load(f)['rates']
rows = []
for σx in (6.0, 12.0, 20.0):
    M = mCGE.WasteManagementCGE.load(os.path.join(PROJ, 'data', 'vMain2019CGE'))
    dExport = M.db('dExport'); nodes = M.db('sigma').index.intersection(dExport) if isinstance(dExport, pd.MultiIndex) else dExport
    log(f"export nodes with sigma: {len(nodes)}, baseline value {adj.rc_pd(M.db('sigma'), nodes).mean():.3f}; setting sigma={σx}")
    M.db.aom(pd.Series(σx, index = nodes, name = 'sigma'), priority = 'second'); M.db.mergeInternal()
    base = M.solve(state = 'C')
    if not solvecheck.ok(M): log(f'recalibration at {σx} FAILED: {solvecheck.status(M)}'); continue
    [M.db.__setitem__(k, base[k]) for k in M.db.getTypes(['var'])]
    Rep = report.Standard(base); d0 = Rep(base, {}); d0['db'] = base
    θ = float(base('crra').iloc[0]); V0 = float(base('vU').xs((T0, 'HH'))); pCqC = float(base('pD').xs((YEAR, 'HH', 'C')))*float(base('qC').xs((YEAR, 'HH')))
    for key, fn, kw in (('3', experiments.runTaxVirgin, dict(Δ = RATES['taxVirgin'])), ('4', experiments.runTaxWasteGen, dict(Δ = RATES['taxWasteGen'])),
                        ('1a', experiments.runIRR, dict(m = pd.Index(['Metal'], name = 'm'), Δ = .05, on = 'product')), ('6', experiments.runSubsidyRecycledInputs, dict(Δ = .05))):
        try:
            di = solvecheck.checked(M, fn, M, Rep, d0, **kw)
            lam = (float(di['db']('vU').xs((T0, 'HH')))/V0)**(1/(1-θ))
            rows.append(dict(sigma_export = σx, exp = key, ok = True, EV_pct = 100*(lam-1), EV_bn = (lam-1)*pCqC, realY_pct = 100*float((di['RealGDP']/d0['RealGDP']-1).xs(YEAR)),
                             dQv_pct = 100*float(di['ΔQvTot_QvTot'].xs(YEAR)), dQv_kt = 100*float((di['QvTot']-d0['QvTot']).xs(YEAR)), dQr_pct = 100*float(di['ΔQrTot_QrTot'].xs(YEAR)),
                             Rb = float(di['RbvTot'].xs(YEAR))))
            log(f"sigma_x={σx} {key}: EV {rows[-1]['EV_pct']:+.4f}% ({rows[-1]['EV_bn']:+.3f} bn) output {rows[-1]['realY_pct']:+.4f}% virgin {rows[-1]['dQv_pct']:+.3f}% ({rows[-1]['dQv_kt']:+.1f} kt) Rb {rows[-1]['Rb']:.3f}")
        except Exception as err:
            rows.append(dict(sigma_export = σx, exp = key, ok = False)); log(f'sigma_x={σx} {key}: FAILED {type(err).__name__}: {str(err)[:150]}')
        pd.DataFrame(rows).to_csv(os.path.join(HERE, 'welfare_tot.csv'), index = False)
log('DONE')

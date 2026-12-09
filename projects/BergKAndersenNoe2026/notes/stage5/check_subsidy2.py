"""Stage 5 (2026-12-09): the subsidy on recycled inputs in steps from the previous solution, with status checks.
PYTHONUTF8=1 python notes/stage5/check_subsidy2.py [version]"""
import os, sys, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..')); MAIN = os.path.abspath(os.path.join(PROJ, '..', '..'))
os.chdir(os.path.join(MAIN, 'py')); sys.path.insert(0, os.path.join(MAIN, 'py'))
from auxfuncs import *
import mCGE
os.chdir(os.path.join(PROJ, 'py')); sys.path.insert(0, os.path.join(PROJ, 'py'))
import report, experiments
os.chdir(PROJ); sys.path.insert(0, HERE)
import solvecheck
v = sys.argv[1] if len(sys.argv) > 1 else 'vMain'
M = mCGE.WasteManagementCGE.load(os.path.join(PROJ, 'data', f'{v}2019CGE'))
db0 = M.db.copy(); Rep = report.Standard(db0); d0 = Rep(db0, {}); d0['db'] = db0
V0 = float(db0('vU').xs((2019, 'HH'))); prev = None; rows = []
for x in (.02, .04, .05, .06, .07, .08, .09, .10, .125, .15, .20, .25):
    t = time.time()
    if prev is not None: experiments._warmStart(M, prev)
    di = experiments.runSubsidyRecycledInputs(M, Rep, d0, Δ = x); st = solvecheck.status(M)
    good = solvecheck.ok(M)
    if good: prev = di['db']
    V1 = float(di['db']('vU').xs((2019, 'HH')))
    dQr = (100*di['ΔQr'].xs(2030, level = 't')/d0['Qr'].xs(2030, level = 't')).round(2).to_dict()
    rows.append(dict(version = v, rate = x, ok = good, dQv_pct = 100*float(di['ΔQvTot_QvTot'].xs(2030)), dQr_pct = 100*float(di['ΔQrTot_QrTot'].xs(2030)), realY_pct = 100*float((di['RealGDP']/d0['RealGDP']-1).xs(2030)), **{f'Qr_{k}': x_ for k, x_ in dQr.items()}))
    print(f"{v} subsidy {x}: status {st} ok={good} virgin {rows[-1]['dQv_pct']:+.4f}% recycled {rows[-1]['dQr_pct']:+.4f}% output {rows[-1]['realY_pct']:+.4f}% vU {V1/V0-1:+.2e} {dQr} ({time.time()-t:.0f}s)", flush = True)
    pd.DataFrame(rows).to_csv(os.path.join(HERE, f'check_subsidy_{v}.csv'), index = False)
    if not good: break

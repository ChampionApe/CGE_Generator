"""Check of the scale-effect explanation: experiments 1a-c with the improvement at break-even (c = 1) and, for plastic,
at the cost share that takes away only the avoided treatment cost. -> plastic_rebound_cost.csv
  PYTHONUTF8=1 conda run -n GAMS46 python notes/stage6/plastic_rebound_cost.py"""
import os, sys, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..')); MAIN = os.path.abspath(os.path.join(PROJ, '..', '..'))
os.chdir(os.path.join(MAIN, 'py')); sys.path.insert(0, os.path.join(MAIN, 'py'))
from auxfuncs import *
import mCGE
os.chdir(os.path.join(PROJ, 'py')); sys.path.insert(0, os.path.join(PROJ, 'py'))
import report, experiments
os.chdir(PROJ); sys.path.insert(0, os.path.join(PROJ, 'notes', 'stage5'))
import solvecheck
YEAR, KT = 2030, 100
M = mCGE.WasteManagementCGE.load(os.path.join(PROJ, 'data', 'vMain2019CGE'))
db0 = M.db.copy(); Rep = report.Standard(db0); d0 = Rep(db0, {}); d0['db'] = db0
rows = []
for m, cs in (('Plastic', (0.0, 0.25, 0.5, 0.62, 1.0)), ('Paper', (0.0, 1.0)), ('Metal', (0.0, 1.0))):
    for c in cs:
        di = solvecheck.checked(M, experiments.runIRR, M, Rep, d0, m = pd.Index([m], name = 'm'), Δ = .05, on = 'product', c = c)
        rows.append(dict(m = m, c = c, dQv_kt = KT*float((di['QvTot']-d0['QvTot']).xs(YEAR)), dQvOwn_kt = KT*float((di['Qv']-d0['Qv']).xs((YEAR, m))),
                         dQrOwn_kt = KT*float((di['Qr']-d0['Qr']).xs((YEAR, m))), Rb = float(di['RbvTot'].xs(YEAR)), Rb_mass = float(di['RbvTot_alt'].xs(YEAR))))
        print(rows[-1], flush = True)
pd.DataFrame(rows).to_csv(os.path.join(HERE, 'plastic_rebound_cost.csv'), index = False)

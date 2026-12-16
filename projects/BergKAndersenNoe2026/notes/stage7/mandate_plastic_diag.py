"""Stage 7: what happens in the plastic mandate (main version)? Prints the treatment firm's plastic block at each target."""
import os, sys, pickle
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..')); MAIN = os.path.abspath(os.path.join(PROJ, '..', '..'))
os.chdir(os.path.join(MAIN, 'py')); sys.path.insert(0, os.path.join(MAIN, 'py'))
from auxfuncs import *
import mCGE
os.chdir(os.path.join(PROJ, 'py')); sys.path.insert(0, os.path.join(PROJ, 'py'))
import report, experiments
os.chdir(PROJ); sys.path.insert(0, os.path.join(PROJ, 'notes', 'stage5'))
import solvecheck
Y = 2030; m = 'Plastic'; idx = pd.Index([m], name = 'm')
M = mCGE.WasteManagementCGE.load(os.path.join(PROJ, 'data', 'vMain2019CGE'))
db0 = M.db.copy(); Rep = report.Standard(db0); d0 = Rep(db0, {}); d0['db'] = db0
def show(db, lab):
    out = {'label': lab}
    for k in db.symbols:
        if k.startswith('WTD_') and db[k].type in ('var', 'par'):
            try:
                x = db(k); x = x[x.index.get_level_values('m') == m]
                if 't' in x.index.names: x = x[x.index.get_level_values('t') == Y]
                if len(x) == 1: out[k] = float(x.iloc[0])
            except Exception: pass
    for k in ('p', 'tauS', 'qS', 'qD', 'pD'):
        x = db(k); x = x[x.index.get_level_values('t') == Y]
        n = x.index.get_level_values('n')
        x = x[n.str.startswith('Plastic')]
        for i, v in x.items():
            if abs(v) > 1e-9: out[f"{k}{[j for j in i if j != Y]}"] = float(v)
    return out
rows = [show(db0, 'base')]; init = None
for x in (.95, .97, .98, .99):
    di = experiments._runRCMandate(M, Rep, d0, targetRate = x, m = idx, instrument = 'subsidy', init = init)
    assert solvecheck.ok(M), solvecheck.status(M)
    init = di['db']; rows.append(show(di['db'], x))
df = pd.DataFrame(rows).set_index('label').T
df.to_csv(os.path.join(HERE, 'mandate_plastic_diag.csv'))
pd.set_option('display.width', 250, 'display.max_rows', 500)
print(df[(df.sub(df['base'], axis = 0).abs().max(axis = 1) > 1e-6) | df.index.str.startswith('WTD_')].round(4).to_string())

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
pd.set_option('display.width', 250, 'display.max_rows', 500)
init = None
for x in (.95, .97, .99):
    di = experiments._runRCMandate(M, Rep, d0, targetRate = x, m = idx, instrument = 'subsidy', init = init)
    assert solvecheck.ok(M), solvecheck.status(M)
    init = di['db']
    print('target', x); print(di['instr'][di['instr'].index.get_level_values('t') == Y].to_string())
    t = di['db']('tauS'); t0_ = db0('tauS').reindex(t.index); ch = (t-t0_)[(t-t0_).abs() > 1e-9]
    print('changed tauS:'); print(ch[ch.index.get_level_values('t') == Y].to_string())
    for k in ('qS', 'qD', 'p', 'pD'):
        z = di['db'](k); z = z[(z.index.get_level_values('t') == Y) & z.index.get_level_values('n').isin(['Plastic_W', 'Plastic_R', 'Plastic_W_F'])]
        z0 = db0(k).reindex(z.index)
        print(k); print(pd.concat([z0.rename('base'), z.rename('new')], axis = 1)[(z-z0).abs() > 1e-4].round(4).to_string())
print('nr2m_D:', list(M.db('nr2m_D')))

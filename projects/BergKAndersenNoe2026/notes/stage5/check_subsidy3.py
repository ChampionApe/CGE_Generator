"""Stage 5 (2026-12-09): effective price of recycled inputs relative to the market price in the baseline, by sector.
PYTHONUTF8=1 python notes/stage5/check_subsidy3.py [version ...]"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..')); MAIN = os.path.abspath(os.path.join(PROJ, '..', '..'))
os.chdir(os.path.join(MAIN, 'py')); sys.path.insert(0, os.path.join(MAIN, 'py'))
from auxfuncs import *
import mCGE
os.chdir(os.path.join(PROJ, 'py')); sys.path.insert(0, os.path.join(PROJ, 'py'))
import report
os.chdir(PROJ)
pd.set_option('display.width', 250)
for v in sys.argv[1:] or ['vMain']:
    M = mCGE.WasteManagementCGE.load(os.path.join(PROJ, 'data', f'{v}2019CGE')); db = M.db; Rep = report.Standard(db)
    pD = adj.rc_pd(db('pD'), Rep.rm).xs(2030, level = 't'); p = db('p').xs(2030, level = 't'); tau = adj.rc_pd(db('tauD'), Rep.rm).xs(2030, level = 't')
    pW = db('pW').xs(2030, level = 't'); qD = adj.rc_pd(db('qD'), Rep.rm).xs(2030, level = 't')
    df = pd.DataFrame({'pD': pD, 'tauD': tau.reindex(pD.index), 'pW': pW.reindex(pD.index), 'qD': qD.reindex(pD.index)})
    df['p'] = p.reindex(df.index.get_level_values('n')).values
    df['pD/p'] = df.pD/df.p; df['pW/p'] = df.pW/df.p
    print(v); print(df[df.qD > 1e-6].sort_values('pD/p').head(14).round(4).to_string())

"""Where materials are used and where internally recycled scrap arises, by sector and material group. Baseline vMain, 2030, no solve.
-> sector_shares.csv   PYTHONUTF8=1 conda run -n GAMS46 python notes/stage6/sector_shares.py"""
import os, sys, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..')); MAIN = os.path.abspath(os.path.join(PROJ, '..', '..'))
os.chdir(os.path.join(MAIN, 'py')); sys.path.insert(0, os.path.join(MAIN, 'py'))
from auxfuncs import *
import mCGE
os.chdir(PROJ)
YEAR, KT = 2030, 100
pd.set_option('display.width', 250); pd.set_option('display.float_format', lambda v: f'{v:8.1f}')
M = mCGE.WasteManagementCGE.load(os.path.join(PROJ, 'data', 'vMain2019CGE')); db = M.db
mp = db('n2m2k2o').to_frame(index = False).set_index('n'); dom = db('s').difference(db('s_f'))
q = adj.rc_pd(db('qD').xs(YEAR, level = 't'), dom).reset_index(); q = q[q.n.isin(mp.index)].join(mp, on = 'n')
use = KT * q.groupby(['s','m','k'])[q.columns[2]].sum().unstack('k').fillna(0)
ex = pd.read_csv(os.path.join(HERE, 'plastic_rebound_bySector.csv')).rename(columns = {'Unnamed: 0': 'm'}).set_index(['s','m'])['extraRecycled_kt']
t = use.join(ex.rename('extraScrap'), how = 'outer').fillna(0)
sh = 100 * t / t.groupby('m').transform('sum')
out = t.join(sh.add_suffix('_share'))
out.to_csv(os.path.join(HERE, 'sector_shares.csv'))
for m in ('Metal', 'Plastic', 'Paper'):
    print(m); print(out.xs(m, level = 'm').to_string())

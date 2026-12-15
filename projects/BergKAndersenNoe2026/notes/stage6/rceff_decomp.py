"""Experiment 2 (recycling technology of solid waste management, alpha_l + 0.1 for all materials) by material group:
why the effect comes mainly through plastic. vMain, 2030. -> rceff_decomp.csv, rceff_decomp_sector.csv
  PYTHONUTF8=1 conda run -n GAMS46 python notes/stage6/rceff_decomp.py"""
import os, sys, pandas as pd, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..')); MAIN = os.path.abspath(os.path.join(PROJ, '..', '..'))
os.chdir(os.path.join(MAIN, 'py')); sys.path.insert(0, os.path.join(MAIN, 'py'))
from auxfuncs import *
import mCGE
os.chdir(os.path.join(PROJ, 'py')); sys.path.insert(0, os.path.join(PROJ, 'py'))
import report, experiments
os.chdir(PROJ); sys.path.insert(0, os.path.join(PROJ, 'notes', 'stage5'))
import solvecheck
YEAR, KT = 2030, 100
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 400); pd.set_option('display.float_format', lambda v: f'{v:9.4f}')
M = mCGE.WasteManagementCGE.load(os.path.join(PROJ, 'data', 'vMain2019CGE'))
db0 = M.db.copy(); Rep = report.Standard(db0); d0 = Rep(db0, {}); d0['db'] = db0
di = solvecheck.checked(M, experiments.runRCEff, M, Rep, d0)
db1 = di['db']
g = lambda k, d = db0: d(k).xs(YEAR, level = 't')
mp = db0('n2m2k2o').to_frame(index = False).set_index('n'); dom = db0('s').difference(db0('s_f'))
def useBy(db):
    q = adj.rc_pd(db('qD').xs(YEAR, level = 't'), dom).reset_index(); q = q[q.n.isin(mp.index)].join(mp, on = 'n')
    return KT * q.groupby(['s','m','k','o'])[q.columns[2]].sum()
u0, u1 = useBy(db0), useBy(db1); du = u1 - u0
swm = lambda d: (KT * g('qS', d).xs('Waste', level = 's')).rename(lambda n: n.replace('_R', '')).reindex(g('WTD_r').index)
supInt = lambda d: KT * g('qS', d).reset_index().pipe(lambda q: q[(q.s != 'Waste') & q.n.str.endswith('_R')]).assign(m = lambda q: q.n.str.replace('_R', '')).groupby('m')[g('qS').name if g('qS').name else 0].sum()
pR = lambda d: g('p', d).reindex([f'{m}_R' for m in g('WTD_r').index]).rename(lambda n: n.replace('_R', ''))
t = pd.DataFrame({'W0': KT * g('WTD_W'), 'alphal0': g('WTD_alphal'), 'alphau': g('WTD_alphau'), 'beta': g('WTD_beta'),
                  'r0': g('WTD_r'), 'r1': g('WTD_r', db1), 'a0': g('WTD_a'), 'a1': g('WTD_a', db1), 'W1': KT * g('WTD_W', db1),
                  'swm0': swm(db0), 'swm1': swm(db1),
                  'exp_mass': KT * di['Δexp_mass'].xs(YEAR), 'exp_value': KT * di['Δexp_value'].xs(YEAR), 'pR_pV': Rep.pRatio.xs(YEAR),
                  'Qv0': u0.xs('V', level = 'k').groupby('m').sum(), 'Qr0': u0.xs('R', level = 'k').groupby('m').sum(),
                  'dQv': du.xs('V', level = 'k').groupby('m').sum(), 'dQr': du.xs('R', level = 'k').groupby('m').sum(),
                  'dQr_dom': du.xs(('R','D'), level = ('k','o')).groupby('m').sum(), 'dQr_imp': du.xs(('R','F'), level = ('k','o')).groupby('m').sum(),
                  'dpR_pct': 100 * (pR(db1) / pR(db0) - 1)})
t['dswm'] = t.swm1 - t.swm0; t['dswm_pct'] = 100 * t.dswm / t.swm0; t['da_pct'] = 100 * (t.a1 / t.a0 - 1)
t['share_home'] = t.dQr_dom / t.dswm; t['dQv_pct'] = 100 * t.dQv / t.Qv0; t['dQr_pct'] = 100 * t.dQr / t.Qr0
t['Rb_own'] = 1 - t.dQv / t.exp_value; t['Rb_own_mass'] = 1 - t.dQv / t.exp_mass
t['share_of_exp_value'] = t.exp_value / t.exp_value.sum(); t['share_of_exp_mass'] = t.exp_mass / t.exp_mass.sum()
t['share_of_dQr'] = t.dQr / t.dQr.sum()
print(t.T.to_string())
print('totals: exp_mass %.3f exp_value %.3f dQv %.3f dQr %.3f Rb %.4f Rb_mass %.4f' % (t.exp_mass.sum(), t.exp_value.sum(), t.dQv.sum(), t.dQr.sum(), float(di['RbvTot'].xs(YEAR)), float(di['RbvTot_alt'].xs(YEAR))))
t.to_csv(os.path.join(HERE, 'rceff_decomp.csv'))
y = (di['RealGDPi'] / d0['RealGDPi'] - 1).xs(YEAR) * 100
s = pd.DataFrame({'output_pct': y}).join(du.groupby(['s','m','k']).sum().unstack(['m','k']).fillna(0).pipe(lambda z: z.set_axis([f'd{k}_{m}' for m, k in z.columns], axis = 1)), how = 'outer').fillna(0)
print(s.loc[:, (s.abs() > 5e-4).any()].to_string()); s.to_csv(os.path.join(HERE, 'rceff_decomp_sector.csv'))
pS = lambda d: g('pS', d).xs('Waste', level = 's')
print('price of SWM outputs, % change'); print((100 * (pS(db1) / pS(db0) - 1)).to_string())

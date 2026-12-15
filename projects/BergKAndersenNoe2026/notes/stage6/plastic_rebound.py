"""Why is the rebound rate of improved internal recycling of plastic (experiment 1b) 3.65 when metal is 1.10 and paper 0.94?
Runs experiments 1a-c in vMain and decomposes the change in virgin material use by material group and by sector.

  PYTHONUTF8=1 conda run -n GAMS46 python notes/stage6/plastic_rebound.py   -> plastic_rebound_*.csv
GAMS46; do not run while another GAMS job is live."""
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
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 400); pd.set_option('display.float_format', lambda v: f'{v:10.4f}')
M = mCGE.WasteManagementCGE.load(os.path.join(PROJ, 'data', 'vMain2019CGE'))
db0 = M.db.copy(); Rep = report.Standard(db0); d0 = Rep(db0, {}); d0['db'] = db0
mp = db0('n2m2k2o').to_frame(index = False).set_index('n')
dom = db0('s').difference(db0('s_f'))
def useBy(db): # use by (s, m, k) in kt
    q = adj.rc_pd(db('qD').xs(YEAR, level = 't'), dom).reset_index(); q = q[q.n.isin(mp.index)].join(mp, on = 'n')
    return KT * q.groupby(['s','m','k'])[q.columns[2]].sum()
u0 = useBy(db0)
byM, byS, summ = {}, {}, {}
for m in ('Metal', 'Plastic', 'Paper'):
    di = solvecheck.checked(M, experiments.runIRR, M, Rep, d0, m = pd.Index([m], name = 'm'), Δ = .05, on = 'product', c = 0.0)
    du = (useBy(di['db']) - u0)
    t = pd.DataFrame({'exp_mass': KT * di['Δexp_mass'].xs(YEAR), 'exp_value': KT * di['Δexp_value'].xs(YEAR), 'pR_pV': Rep.pRatio.xs(YEAR),
                      'dQv': du.xs('V', level = 'k').groupby('m').sum(), 'dQr': du.xs('R', level = 'k').groupby('m').sum()}).fillna(0)
    t['dQv_pct'] = 100 * t.dQv / u0.xs('V', level = 'k').groupby('m').sum()
    byM[m] = t
    # the shock by sector: additional tonnes recycled internally at baseline waste, and the change in sector output
    b = db0; dkxi = ((di['shock'] - b('intRcEff').reindex(di['shock'].index)) * b('uWS_int') * b('qWS')).dropna().xs(YEAR, level = 't').groupby('s').sum() * KT
    y = (di['RealGDPi'] / d0['RealGDPi'] - 1).xs(YEAR) * 100
    s = pd.DataFrame({'extraRecycled_kt': dkxi, 'output_pct': y}).fillna(0)
    s = s.join(du.xs('V', level = 'k').unstack('m').fillna(0).add_prefix('dQv_'), how = 'outer').fillna(0)
    byS[m] = s
    summ[m] = dict(exp_mass = t.exp_mass.sum(), exp_value = t.exp_value.sum(), dQv_total = t.dQv.sum(), dQv_own = t.dQv[m], dQv_other = t.dQv.sum() - t.dQv[m],
                   dQr_own = t.dQr[m], Rb = float(di['RbvTot'].xs(YEAR)), Rb_mass = float(di['RbvTot_alt'].xs(YEAR)),
                   Rb_ownMaterial = 1 - t.dQv[m] / t.exp_value[m], Rb_ownMaterial_mass = 1 - t.dQv[m] / t.exp_mass[m],
                   realY_pct = 100 * float((di['RealGDP'] / d0['RealGDP'] - 1).xs(YEAR)))
    # prices: recycled and virgin material (domestic good), external treatment cost, and the private gain per extra tonne
    b = db0; g = lambda k, d = None: (d or b)(k).xs(YEAR, level = 't')
    pR0, pR1 = float(g('p')[f'{m}_R']), float(g('p', di['db'])[f'{m}_R'])
    pVn = f'{m}_V_F' if m == 'Paper' else f'{m}_V'
    pV0 = float(g('p')[pVn]); pVF0 = float(g('p')[f'{m}_V_F'])
    pW = g('pWext').xs(m, level = 'm'); w = dkxi[dkxi > 0]
    pWavg = float((pW.reindex(w.index) * w).sum() / w.sum())
    val = lambda d: (d('qS') * d('p')).dropna().xs(YEAR, level = 't').groupby('s').sum()
    Y0 = val(b); pS = lambda d: d('pS').xs(YEAR, level = 't')
    gain = (w / KT * (pR0 + pW.reindex(w.index))) # value of the gain at baseline prices, by sector
    top = w.idxmax()
    us0 = u0.xs(m, level = 'm').unstack('k').fillna(0); us1 = (u0 + du).xs(m, level = 'm').unstack('k').fillna(0)
    summ[m].update(pR = pR0, pV_dom = pV0, pV_F = pVF0, pWext_avg = pWavg, gain_per_t_rel_pVF = (pR0 + pWavg) / pVF0, dpR_pct = 100 * (pR1 / pR0 - 1),
                   share_used_home = t.dQr[m] / -t.exp_mass[m], dQv_per_extra_t = t.dQv.sum() / -t.exp_mass.sum(), dQvOwn_per_extra_t = t.dQv[m] / -t.exp_mass[m],
                   top_sector = top, top_share_of_shock = w[top] / w.sum(), top_share_of_virgin_use = us0.V[top] / us0.V.sum(), top_share_of_recycled_use = us0.R[top] / us0.R.sum(),
                   shock_weighted_virgin_share = float((w / w.sum() * (us0.V / us0.V.sum()).reindex(w.index)).sum()),
                   top_gain_pct_of_output = 100 * gain[top] / Y0[top], top_output_pct = y[top],
                   top_dV_pct = 100 * (us1.V[top] / us0.V[top] - 1), top_dR_pct = 100 * (us1.R[top] / us0.R[top] - 1) if us0.R[top] > 0 else np.nan,
                   top_dVR_tonnes_pct = 100 * ((us1.V[top] + us1.R[top]) / (us0.V[top] + us0.R[top]) - 1),
                   top_R_share_tonnes = us0.R[top] / (us0.V[top] + us0.R[top]))
    print(f'----- {m}: use of {m} by sector, baseline and change (kt)'); print(us0.join((us1 - us0).add_prefix('d')).to_string())
    print(f'\n===== {m}: by material group (kt)'); print(t.to_string())
    print(f'----- {m}: by sector'); print(s.to_string())
S = pd.DataFrame(summ); print('\n===== summary'); print(S.to_string())
S.to_csv(os.path.join(HERE, 'plastic_rebound_summary.csv'))
pd.concat(byM).to_csv(os.path.join(HERE, 'plastic_rebound_byMaterial.csv')); pd.concat(byS).to_csv(os.path.join(HERE, 'plastic_rebound_bySector.csv'))

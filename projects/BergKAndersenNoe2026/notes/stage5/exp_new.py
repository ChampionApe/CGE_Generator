"""Stage 5 (2026-12-07): new experiments on the main calibration.
 A. Recovered share of generated waste, κξ, + 5 points, one material at a time (metal, plastic, paper), costless.
 B. Metal with cost shares c = 0.5, 1, 1.5 deducted from the firm's own result.
 C. Recycling mandate for textile: target for the treatment firm's recycling rate stepped up from the baseline rate,
    met by an endogenous subsidy or by a shadow value (cost passes into the fee). Warm starts from the previous target.
Output: notes/stage5/exp_new_irr.csv, exp_new_mandate.csv."""
import os, sys, time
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
YEAR, D = 2030, 0.05
PARTS = sys.argv[1:] or ['A', 'B', 'C']
M = mCGE.WasteManagementCGE.load(os.path.join(PROJ, 'data', 'vMain2019CGE'))
db0 = M.db.copy(); Rep = report.Standard(db0); d0 = Rep(db0, {}); d0['db'] = db0
def rebound(dexp, dq): return ((dexp - dq) / dexp).dropna()
mI = lambda x: pd.Index([x], name = 'm')
kxi0 = (db0('uWS_int') * db0('intRcEff')).xs(YEAR, level = 't')
log('baseline κξ by (s,m):\n' + kxi0.unstack('m').round(3).to_string())

rows = []
def irr(key, m, c):
    di = experiments.runIRR(M, Rep, d0, m = mI(m), Δ = D, c = c, on = 'product')
    dexp = di['Δexp'].groupby('t').sum(); dQv = di['ΔQv'].groupby('t').sum()
    dQv_m = di['ΔQv'].xs(m, level = 'm') if 'm' in di['ΔQv'].index.names else None
    out = dict(exp = key, m = m, c = c, dexp_kt = float(dexp.xs(YEAR))*100, dQv_kt = float(dQv.xs(YEAR))*100,
               dQv_m_kt = float(dQv_m.xs(YEAR))*100 if dQv_m is not None else np.nan,
               dQvTot_pct = float(di['ΔQvTot_QvTot'].xs(YEAR))*100, Rb = float(rebound(dexp, dQv).xs(YEAR)),
               grossOutput_pct = float((di['RealGDP']/d0['RealGDP']-1).xs(YEAR))*100, n_xi_above_1 = len(di['ξ>1']))
    log(f"{key:10s} c={c:3.1f}: expected {out['dexp_kt']:+.1f} kt, virgin {out['dQv_kt']:+.2f} kt ({out['dQvTot_pct']:+.3f}% of all virgin), rebound {out['Rb']:.3f}, gross output {out['grossOutput_pct']:+.4f}%, ξ>1 in {out['n_xi_above_1']} cells")
    rows.append(out); pd.DataFrame(rows).to_csv(os.path.join(HERE, 'exp_new_irr.csv'), index = False)
if 'A' in PARTS:
    for m in ('Metal', 'Plastic', 'Paper'): irr('IRR'+m, m, 0.0)
if 'B' in PARTS:
    for c in (0.5, 1.0, 1.5): irr('IRRMetal', 'Metal', c)

if 'C' in PARTS:
    mT = mI('Textile'); r0 = float(db0('WTD_r').xs((YEAR, 'Textile'))); log(f'baseline textile recycling rate out of recyclable waste: {r0:.4f}')
    targets = sorted(set([round(r0 + 0.01, 3)] + [x for x in (0.31, 0.35, 0.40, 0.45, 0.50) if x > r0 + 0.01]))
    mrows = []
    for instr in ('subsidy', 'shadow'):
        init = None
        for tg in targets:
            try:
                di = experiments.runRCMandate(M, Rep, d0, targetRate = tg, m = mT, instrument = instr, init = init)
            except Exception as e:
                log(f'mandate {instr} target {tg}: FAILED ({type(e).__name__}: {str(e)[:150]})'); break
            init = di['db']
            pW = float(di['db']('p').xs((YEAR, 'Textile_W'))); pW0 = float(db0('p').xs((YEAR, 'Textile_W')))
            out = dict(instrument = instr, target = tg, r = float(di['r'].xs((YEAR, 'Textile'))), instr = float(di['instr'].xs(YEAR, level = 't').iloc[0]),
                       fee = pW, fee0 = pW0, dQvTot_pct = float(di['ΔQvTot_QvTot'].xs(YEAR))*100, dQrTot_pct = float(di['ΔQrTot_QrTot'].xs(YEAR))*100,
                       dQv_textile_kt = float(di['ΔQv'].xs((YEAR, 'Textile')))*100, grossOutput_pct = float((di['RealGDP']/d0['RealGDP']-1).xs(YEAR))*100)
            log(f"mandate {instr:7s} target {tg:.3f}: r={out['r']:.4f}, instrument={out['instr']:+.4f}, fee {pW0:.4f} -> {pW:.4f}, virgin textile {out['dQv_textile_kt']:+.3f} kt, all virgin {out['dQvTot_pct']:+.4f}%, gross output {out['grossOutput_pct']:+.4f}%")
            mrows.append(out); pd.DataFrame(mrows).to_csv(os.path.join(HERE, 'exp_new_mandate.csv'), index = False)
log('DONE')

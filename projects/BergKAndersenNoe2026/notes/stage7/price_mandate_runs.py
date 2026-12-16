"""Stage 7 (2026-12-16): two robustness checks.

  price    the recycled-to-virgin price ratio for metal 50 % lower and 50 % higher than in the main version (0.60):
           variants vRbstP_L and vRbstP_H (P1_Data/P2_CGE, Q1_Data/Q2_CGE; the value of recycled metal flows is scaled,
           the tonnes are kept). All experiments at the intensities of section 5, plus experiment 1a at break-even
           cost (c = 1). vMain is run alongside for comparison.               -> price_runs.csv, price_baseline.csv
  mandate  recycling mandate for plastic in the main version: the treatment firm's recycling rate out of recyclable
           plastic waste is raised from its baseline level in steps, with the subsidy as instrument.
                                                                               -> mandate_plastic.csv

  PYTHONUTF8=1 python notes/stage7/price_mandate_runs.py [price mandate]
GAMS46; do not run while another GAMS job is live. Every solve is checked for solver status."""
import os, sys, time, pickle
import numpy as np, pandas as pd
t_start = time.time()
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..')); MAIN = os.path.abspath(os.path.join(PROJ, '..', '..'))
LOG = os.path.join(HERE, 'logs', 'price_mandate_runs.log'); os.makedirs(os.path.dirname(LOG), exist_ok = True)
def log(msg):
    s = f'[{time.time()-t_start:8.1f}s] {msg}'; print(s, flush = True)
    with open(LOG, 'a', encoding = 'utf-8') as f: f.write(s + '\n')
os.chdir(os.path.join(MAIN, 'py')); sys.path.insert(0, os.path.join(MAIN, 'py'))
from auxfuncs import *
import mCGE
os.chdir(os.path.join(PROJ, 'py')); sys.path.insert(0, os.path.join(PROJ, 'py'))
import report, experiments
os.chdir(PROJ); sys.path.insert(0, os.path.join(PROJ, 'notes', 'stage5'))
import solvecheck

YEAR, SUBSIDY = 2030, 0.05
TASKS = sys.argv[1:] or ['price', 'mandate']
with open(os.path.join(PROJ, 'results', 'vMain_shocks_matched'), 'rb') as f:
    RATES = pickle.load(f)['rates']
idx = lambda m: pd.Index([m], name = 'm')

def load(v, t0 = 2019):
    M = mCGE.WasteManagementCGE.load(os.path.join(PROJ, 'data', f'{v}{t0}CGE'))
    db0 = M.db.copy(); Rep = report.Standard(db0); d0 = Rep(db0, {}); d0['db'] = db0
    return M, Rep, d0

def summ(di, d0):
    out = dict(dQv_pct = 100*float(di['ΔQvTot_QvTot'].xs(YEAR)), dQr_pct = 100*float(di['ΔQrTot_QrTot'].xs(YEAR)),
               dQv_kt = 100*float((di['QvTot']-d0['QvTot']).xs(YEAR)), dQr_kt = 100*float((di['QrTot']-d0['QrTot']).xs(YEAR)),
               realY_pct = 100*float((di['RealGDP']/d0['RealGDP']-1).xs(YEAR)))
    for k, name in (('Δexp_value', 'exp_kt'), ('Δexp_mass', 'expMass_kt')):
        try: out[name] = 100*float(di[k].groupby('t').sum().xs(YEAR))
        except Exception: out[name] = np.nan
    for k, name in (('RbvTot', 'Rb'), ('RbvTot_alt', 'RbMass')):
        try: out[name] = float(di[k].xs(YEAR))
        except Exception: out[name] = np.nan
    return out

def mandate(M, Rep, d0, m, targets):
    """ Targets in increasing order, each from the previous solution; returns the list of solutions that solved. """
    init, out = None, []
    for x in targets:
        di = experiments._runRCMandate(M, Rep, d0, targetRate = x, m = idx(m), instrument = 'subsidy', init = init)
        if not solvecheck.ok(M): raise solvecheck.NotSolved(f'mandate {m} at {x}: {solvecheck.status(M)}')
        init = di['db']; out.append((x, di))
    return out

def subsidyStepped(M, Rep, d0, target, steps):
    try:
        prev = None
        for x in list(steps)+[target]:
            if prev is not None:
                experiments._warmStart(M, prev); M.db.aom(d0['db']('tauD'), name = 'tauD', priority = 'second'); M.db.mergeInternal()
            di = solvecheck.checked(M, experiments.runSubsidyRecycledInputs, M, Rep, d0, Δ = x); prev = di['db']
        return di
    finally:
        experiments._warmStart(M, d0['db']); M.db.mergeInternal()

# ------------------------------------------------------------------------------------------------------------
if 'price' in TASKS:
    OUT = os.path.join(HERE, 'price_runs.csv'); rows, base = [], []
    for v in ('vMain', 'vRbstP_L', 'vRbstP_H'):
        try:
            M, Rep, d0 = load(v)
        except Exception as err:
            log(f'{v}: load FAILED ({type(err).__name__}: {str(err)[:200]})'); continue
        b = d0['db']; r0 = float(adj.rc_pd(b('WTD_r'), idx('Textile')).xs(YEAR, level = 't').iloc[0])
        pr = Rep.pRatio.xs(YEAR, level = 't')
        base.append(dict(version = v, **{f'pRatio_{m}': float(pr.xs(m)) for m in pr.index}, Qv_kt = 100*float(d0['QvTot'].xs(YEAR)), Qr_kt = 100*float(d0['QrTot'].xs(YEAR)),
                         QvMetal_kt = 100*float(d0['Qv'].xs((YEAR, 'Metal'))), QrMetal_kt = 100*float(d0['Qr'].xs((YEAR, 'Metal'))),
                         **{f'r_{m}': float(x) for m, x in b('WTD_r').xs(YEAR, level = 't').items()},
                         **{f'beta_{m}': float(x) for m, x in (b('WTD_beta').xs(YEAR, level = 't') if 't' in b('WTD_beta').index.names else b('WTD_beta')).items()}))
        pd.DataFrame(base).to_csv(os.path.join(HERE, 'price_baseline.csv'), index = False)
        log(f"{v}: baseline price ratio metal {base[-1]['pRatio_Metal']:.3f}, virgin use {base[-1]['Qv_kt']:.1f} kt")
        C = lambda fn, **kw: solvecheck.checked(M, fn, M, Rep, d0, **kw)
        EXPS = {'1a': lambda: C(experiments.runIRR, m = idx('Metal'), Δ = .05, on = 'product'),
                '1a_c1': lambda: C(experiments.runIRR, m = idx('Metal'), Δ = .05, on = 'product', c = 1.0),
                '1b': lambda: C(experiments.runIRR, m = idx('Plastic'), Δ = .05, on = 'product'),
                '1c': lambda: C(experiments.runIRR, m = idx('Paper'), Δ = .05, on = 'product'),
                '2': lambda: C(experiments.runRCEff, Δα = .1),
                '3': lambda: C(experiments.runTaxVirgin, Δ = RATES['taxVirgin']),
                '4': lambda: C(experiments.runTaxWasteGen, Δ = RATES['taxWasteGen']),
                '5': lambda: mandate(M, Rep, d0, 'Textile', [r for r in (.31, .35, .40, .45) if r0 < r < .5]+[.5])[-1][1],
                '6': lambda: C(experiments.runSubsidyRecycledInputs, Δ = SUBSIDY)}
        for e, f in EXPS.items():
            row = dict(version = v, exp = e, ok = True, note = '')
            try:
                try:
                    di = f()
                except solvecheck.NotSolved:
                    if e != '6': raise
                    row['note'] = 'stepped'; di = subsidyStepped(M, Rep, d0, SUBSIDY, (.02, .035, .045))
                row.update(summ(di, d0))
                for m in ('Metal',):
                    row[f'dQv{m}_kt'] = 100*float(di['ΔQv'].xs((YEAR, m))); row[f'dQr{m}_kt'] = 100*float(di['ΔQr'].xs((YEAR, m)))
                    try: row[f'Rb{m}'] = float(di['Rbv'].xs((YEAR, m)))
                    except Exception: row[f'Rb{m}'] = np.nan
                if e == '5': row['instr'] = float(di['instr'].xs(YEAR, level = 't').iloc[0])
            except Exception as err:
                row['ok'] = False; row['note'] = f'{type(err).__name__}: {str(err)[:160]}'
                experiments._warmStart(M, d0['db']); M.db.mergeInternal()
            rows.append(row)
            log(f"{v} | {e}: ok={row['ok']} virgin {row.get('dQv_pct', np.nan):+.4f}% recycled {row.get('dQr_pct', np.nan):+.3f}% Rb {row.get('Rb', np.nan):.3f} {row['note']}")
            pd.DataFrame(rows).to_csv(OUT, index = False)

# ------------------------------------------------------------------------------------------------------------
if 'mandate' in TASKS:
    OUT = os.path.join(HERE, 'mandate_plastic.csv'); rows = []
    M, Rep, d0 = load('vMain'); b = d0['db']
    def par(db, k, m):
        """ Value of symbol k for material m (in YEAR where the symbol has a time index); nan if it is not there. """
        try:
            x = db(k); x = x[x.index.get_level_values('m') == m]
            if 't' in x.index.names: x = x[x.index.get_level_values('t') == YEAR]
            return float(x.iloc[0])
        except Exception:
            return np.nan
    g = par
    supply = lambda db, m: 100*float(adjMultiIndex.applyMult(db('qS').xs('Waste', level = 's'), M.db('nr2m_D')).droplevel('n').dropna().xs((YEAR, m))) # recycled material from the treatment firm, kt
    for m, targets in (('Plastic', (.95, .96, .97, .98, .99, .995)), ('Textile', (.31, .35, .40, .45, .50))):
        r0 = g(b, 'WTD_r', m)
        log(f"{m}: baseline rate {r0:.4f}, " + ', '.join(f"{k} {par(b, 'WTD_'+k, m):.4f}" for k in ('alphal', 'alphau', 'beta', 'zetaE')) + f", supply from treatment {supply(b, m):.2f} kt")
        init = None
        for x in [t for t in targets if t > r0]:
            row = dict(m = m, target = x, r0 = r0, ok = True, note = '')
            try:
                di = experiments._runRCMandate(M, Rep, d0, targetRate = x, m = idx(m), instrument = 'subsidy', init = init)
                if not solvecheck.ok(M): raise solvecheck.NotSolved(f'{solvecheck.status(M)}')
                init = di['db']
                row.update(summ(di, d0)); row['exp_kt'] = np.nan; row['expMass_kt'] = np.nan; row['Rb'] = np.nan; row['RbMass'] = np.nan
                wIm = lambda db: 100*float(db('qD').xs((YEAR, 'F', f'{m}_W'))) # foreign demand for the domestic treatment service: imported waste, kt
                row.update(r = g(di['db'], 'WTD_r', m), instr = float(di['instr'].xs((YEAR, 'Waste'), level = ('t', 's')).iloc[0]),
                           intake0_kt = 100*g(b, 'WTD_W', m), dIntake_kt = 100*(g(di['db'], 'WTD_W', m)-g(b, 'WTD_W', m)), wasteImports0_kt = wIm(b), dWasteImports_kt = wIm(di['db'])-wIm(b),
                           fee_pct = 100*(float(di['db']('p').xs((YEAR, f'{m}_W')))/float(b('p').xs((YEAR, f'{m}_W')))-1),
                           supply0_kt = supply(b, m), dSupply_kt = supply(di['db'], m)-supply(b, m),
                           dQrOwn_kt = 100*float(di['ΔQr'].xs((YEAR, m))), dQvOwn_kt = 100*float(di['ΔQv'].xs((YEAR, m))),
                           dQrOwn_pct = 100*float(di['ΔQr_Qr'].xs((YEAR, m))), dQvOwn_pct = 100*float(di['ΔQv_Qv'].xs((YEAR, m))))
            except Exception as err:
                row['ok'] = False; row['note'] = f'{type(err).__name__}: {str(err)[:160]}'
                experiments._warmStart(M, d0['db']); M.db.mergeInternal()
            rows.append(row); pd.DataFrame(rows).to_csv(OUT, index = False)
            log(f"mandate {m} target {x}: ok={row['ok']} subsidy {row.get('instr', np.nan):+.3f} supply {row.get('dSupply_kt', np.nan):+.3f} kt, own recycled use {row.get('dQrOwn_kt', np.nan):+.3f} kt, "
                f"own virgin {row.get('dQvOwn_kt', np.nan):+.3f} kt, all virgin {row.get('dQv_pct', np.nan):+.4f}% {row['note']}")
            if not row['ok']: break
log('DONE ' + ' '.join(TASKS))

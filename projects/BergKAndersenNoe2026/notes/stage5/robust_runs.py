"""Stage 5 (2026-12-09): all experiments in the main version and in every robustness version, at the intensities of
section 5, each solve checked for solver status (Model.solve returns a database also when GAMS stops without a solution).

  taxes at the rates that lower virgin material use by 1 % in the main version (results/vMain_shocks_matched['rates']),
  recycling mandate for textile at 50 % (with subsidy, approached in steps), subsidy on recycled inputs at SUBSIDY.

  -> notes/stage5/robust_runs.csv  (one row per table, scenario and experiment; 'ok' is the status check)
  -> results/vMain_shocks_checked  (main version solutions without databases, for the figures)

  PYTHONUTF8=1 python notes/stage5/robust_runs.py [main sigma data markup]
GAMS46; do not run while another GAMS job is live."""
import os, sys, time, pickle
import numpy as np, pandas as pd
t_start = time.time()
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..')); MAIN = os.path.abspath(os.path.join(PROJ, '..', '..'))
LOG = os.path.join(HERE, 'logs', 'robust_runs.log'); os.makedirs(os.path.dirname(LOG), exist_ok = True)
def log(msg):
    s = f'[{time.time()-t_start:8.1f}s] {msg}'; print(s, flush = True)
    with open(LOG, 'a', encoding = 'utf-8') as f: f.write(s + '\n')
os.chdir(os.path.join(MAIN, 'py')); sys.path.insert(0, os.path.join(MAIN, 'py'))
from auxfuncs import *
import mCGE
os.chdir(os.path.join(PROJ, 'py')); sys.path.insert(0, os.path.join(PROJ, 'py'))
import report, experiments
os.chdir(PROJ); sys.path.insert(0, HERE)
import solvecheck

YEAR, SUBSIDY = 2030, 0.05
TASKS = sys.argv[1:] or ['main', 'sigma', 'data', 'markup']
OUT = os.path.join(HERE, 'robust_runs.csv')
with open(os.path.join(PROJ, 'results', 'vMain_shocks_matched'), 'rb') as f:
    RATES = pickle.load(f)['rates']
idx = lambda m: pd.Index([m], name = 'm')
ROWS = pd.read_csv(OUT).to_dict('records') if os.path.exists(OUT) else []

def summ(di, d0, t0):
    b = d0['db']; θ = float(b('crra').iloc[0])
    lam = (float(di['db']('vU').xs((t0, 'HH')))/float(b('vU').xs((t0, 'HH'))))**(1/(1-θ))
    out = dict(dQv_pct = 100*float(di['ΔQvTot_QvTot'].xs(YEAR)), dQr_pct = 100*float(di['ΔQrTot_QrTot'].xs(YEAR)),
               dQv_kt = 100*float((di['QvTot']-d0['QvTot']).xs(YEAR)), realY_pct = 100*float((di['RealGDP']/d0['RealGDP']-1).xs(YEAR)),
               EV_pct = 100*(lam-1), EV_bn = (lam-1)*float(b('pD').xs((YEAR, 'HH', 'C')))*float(b('qC').xs((YEAR, 'HH'))))
    for k, name in (('Δexp_value', 'exp_kt'), ('Δexp_mass', 'expMass_kt')):
        try: out[name] = 100*float(di[k].groupby('t').sum().xs(YEAR))
        except Exception: out[name] = np.nan
    try: out['Rb'] = float(di['RbvTot'].xs(YEAR))
    except Exception: out['Rb'] = np.nan
    return out

def subsidyStepped(M, Rep, d0, target, steps):
    """ The subsidy on recycled inputs through lower rates, each from the previous solution. The shock is defined on the
        tax rate in the database, so the baseline rate is put back after the starting values are set. """
    try:
        prev = None
        for x in list(steps)+[target]:
            if prev is not None:
                experiments._warmStart(M, prev); M.db.aom(d0['db']('tauD'), name = 'tauD', priority = 'second'); M.db.mergeInternal()
            di = solvecheck.checked(M, experiments.runSubsidyRecycledInputs, M, Rep, d0, Δ = x); prev = di['db']
        return di
    finally:
        experiments._warmStart(M, d0['db']); M.db.mergeInternal()

def mandate(M, Rep, d0, target = .50):
    init, di = None, None
    r0 = float(adj.rc_pd(d0['db']('WTD_r'), idx('Textile')).xs(YEAR, level = 't').iloc[0])
    for x in [r for r in (.31, .35, .40, .45) if r0 < r < target]+[target]:
        di = experiments._runRCMandate(M, Rep, d0, targetRate = x, m = idx('Textile'), instrument = 'subsidy', init = init)
        if not solvecheck.ok(M): raise solvecheck.NotSolved(f'mandate at {x}: {solvecheck.status(M)}')
        init = di['db']
    di['r0'] = r0
    return di

def runAll(M, Rep, d0, table, scenario, keep = None):
    t0 = int(M.db('t0')[0])
    C = lambda fn, **kw: solvecheck.checked(M, fn, M, Rep, d0, **kw)
    EXPS = {'1a': lambda: C(experiments.runIRR, m = idx('Metal'), Δ = .05, on = 'product'),
            '1b': lambda: C(experiments.runIRR, m = idx('Plastic'), Δ = .05, on = 'product'),
            '1c': lambda: C(experiments.runIRR, m = idx('Paper'), Δ = .05, on = 'product'),
            '2': lambda: C(experiments.runRCEff, Δα = .1),
            '3': lambda: C(experiments.runTaxVirgin, Δ = RATES['taxVirgin']),
            '4': lambda: C(experiments.runTaxWasteGen, Δ = RATES['taxWasteGen']),
            '5': lambda: mandate(M, Rep, d0),
            '6': lambda: C(experiments.runSubsidyRecycledInputs, Δ = SUBSIDY)}
    global ROWS
    ROWS = [r for r in ROWS if not (r['table'] == table and str(r['scenario']) == str(scenario))]
    for e, f in EXPS.items():
        row = dict(table = table, scenario = scenario, exp = e, ok = True, note = '')
        try:
            try:
                di = f()
            except solvecheck.NotSolved as err:
                if e != '6': raise
                row['note'] = 'stepped'; di = subsidyStepped(M, Rep, d0, SUBSIDY, (.02, .035, .045))
            row.update(summ(di, d0, t0))
            if e == '5':
                row['instr'] = float(di['instr'].xs(YEAR, level = 't').iloc[0]); row['r0'] = di['r0']
            if keep is not None: keep[e] = {k: x for k, x in di.items() if k != 'db'}
        except Exception as err:
            row['ok'] = False; row['note'] = f'{type(err).__name__}: {str(err)[:160]}'
            experiments._warmStart(M, d0['db']); M.db.mergeInternal()
        ROWS.append(row)
        log(f"{table} | {scenario} | {e}: ok={row['ok']} virgin {row.get('dQv_pct', np.nan):+.4f}% recycled {row.get('dQr_pct', np.nan):+.3f}% Rb {row.get('Rb', np.nan):.3f} {row['note']}")
        pd.DataFrame(ROWS).to_csv(OUT, index = False)

def load(v, t0 = 2019):
    M = mCGE.WasteManagementCGE.load(os.path.join(PROJ, 'data', f'{v}{t0}CGE'))
    db0 = M.db.copy(); Rep = report.Standard(db0); d0 = Rep(db0, {}); d0['db'] = db0
    return M, Rep, d0

def setVars(M, db):
    [M.db.__setitem__(k, db[k]) for k in M.db.getTypes(['var']) if k in db.symbols]

# ------------------------------------------------------------------------------------------------------------
if 'main' in TASKS:
    M, Rep, d0 = load('vMain'); keep = {}
    runAll(M, Rep, d0, 'main', 'Base', keep = keep)
    keep['Baseline'] = {k: x for k, x in d0.items() if k != 'db'}
    with open(os.path.join(PROJ, 'results', 'vMain_shocks_checked'), 'wb') as f:
        pickle.dump(keep, f)

# ------------------------------------------------------------------------------------------------------------
if 'sigma' in TASKS:
    M, Rep0, d00 = load('vMain'); db0 = d00['db']
    mp = M.get('map', m = 'P').union(M.get('map', m = 'W'))
    nodes = lambda names: mp[mp.get_level_values('n').isin(names)].droplevel('nn').unique()
    CHECKS = (('ZMm', nodes('RxE_'+M.db('m')), (2, 4)), ('ZM', nodes(['ZO']), (1e-4, 0.5)), ('ZMo', nodes('RxE_'+M.db('nm_D')), (2, 5)),
              ('ZMY', nodes(['RxE']), (.35, .95)), ('Z', nodes(['KELM']), (.35, .9)))
    for table, nd, values in CHECKS:
        log(f"{table}: base sigma {adj.rc_pd(db0('sigma'), nd).mean():.4f}")
        for σ in values:
            try:
                setVars(M, db0); M.db.aom(db0('sigma'), name = 'sigma', priority = 'second')
                M.db.aom(pd.Series(σ, index = nd, name = 'sigma'), priority = 'second'); M.db.mergeInternal()
                base = M.solve(state = 'C')
                if not solvecheck.ok(M): raise solvecheck.NotSolved(f'recalibration: {solvecheck.status(M)}')
                setVars(M, base)
                Rep = report.Standard(base); d0 = Rep(base, {}); d0['db'] = base
                runAll(M, Rep, d0, table, σ)
            except Exception as err:
                log(f'{table} sigma={σ}: FAILED ({type(err).__name__}: {str(err)[:200]})')

# ------------------------------------------------------------------------------------------------------------
if 'data' in TASKS:
    for table, scenario, v, t0 in (('WGI', 'Uniform', 'vRbstB', 2019), ('RT', '0.5', 'vRbstC_L', 2019), ('RT', '1.5', 'vRbstC_H', 2019),
                                   ('baseyear', 'Base year 2020', 'vRbstT', 2020), ('wasteservice', 'Tied', 'vTiedExt', 2019)):
        try:
            M, Rep, d0 = load(v, t0); runAll(M, Rep, d0, table, scenario)
        except Exception as err:
            log(f'{table} {v}: FAILED ({type(err).__name__}: {str(err)[:200]})')

# ------------------------------------------------------------------------------------------------------------
if 'markup' in TASKS:
    M, Rep0, d00 = load('vMain'); db0 = d00['db']; markup0 = db0('markup').copy()
    for κ in (0.1, 0.5, 1.0):
        try:
            setVars(M, db0); M.db.aom(((1-κ)*markup0).rename('markup'), priority = 'second'); M.db.mergeInternal()
            base = M.solve(state = 'B')
            if not solvecheck.ok(M): raise solvecheck.NotSolved(f'markup baseline: {solvecheck.status(M)}')
            assert np.allclose(base('markup'), (1-κ)*markup0)
            setVars(M, base)
            Rep = report.Standard(base); d0 = Rep(base, {}); d0['db'] = base
            for k, x in (('realY', 100*float((d0['RealGDP']/d00['RealGDP']-1).xs(YEAR))), ('Qv', 100*float((d0['QvTot']/d00['QvTot']-1).xs(YEAR))),
                         ('Qr', 100*float((d0['QrTot']/d00['QrTot']-1).xs(YEAR))), ('share', 100*float((d0['CircularRateTot']-d00['CircularRateTot']).xs(YEAR)))):
                log(f'markup cut {κ}: baseline {k} {x:+.3f}')
            runAll(M, Rep, d0, 'markup', κ)
        except Exception as err:
            log(f'markup {κ}: FAILED ({type(err).__name__}: {str(err)[:200]})')
log('DONE ' + ' '.join(TASKS))

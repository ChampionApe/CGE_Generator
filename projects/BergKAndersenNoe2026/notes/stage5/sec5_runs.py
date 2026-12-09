"""Stage 5 (2026-12-08): runs behind the rewritten section 5 (PLAN_section5_rewrite.md).

  cost     metal experiment on a finer grid of cost shares, vMain and vTiedExt            -> sec5_cost.csv
  policy   virgin tax and waste tax at the rates that lower virgin material use by 1 % in 2030 (vMain), the same rates
           in vTiedExt and vRbstB, and the instruments that do not reach the target        -> sec5_policy.csv,
           results/vMain_shocks_matched (solutions without databases, for the figures)
  psi      metal experiment with an upward-sloping supply of virgin materials (vMain)      -> sec5_psi.csv
  sigma    metal experiment after recalibration with other upper elasticities (vMain)      -> sec5_sigma.csv

  PYTHONUTF8=1 python notes/stage5/sec5_runs.py [cost policy psi sigma]
GAMS46; do not run while another GAMS job is live."""
import os, sys, time, pickle
import numpy as np, pandas as pd
t_start = time.time()
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..')); MAIN = os.path.abspath(os.path.join(PROJ, '..', '..'))
LOG = os.path.join(HERE, 'logs', 'sec5_runs.log'); os.makedirs(os.path.dirname(LOG), exist_ok = True)
def log(msg):
    s = f'[{time.time()-t_start:8.1f}s] {msg}'; print(s, flush = True)
    with open(LOG, 'a', encoding = 'utf-8') as f: f.write(s + '\n')
os.chdir(os.path.join(MAIN, 'py')); sys.path.insert(0, os.path.join(MAIN, 'py'))
from auxfuncs import *
import mCGE
os.chdir(os.path.join(PROJ, 'py')); sys.path.insert(0, os.path.join(PROJ, 'py'))
import report, experiments
os.chdir(PROJ)

YEAR, T0 = 2030, 2019
mMetal, mTextile = pd.Index(['Metal'], name = 'm'), pd.Index(['Textile'], name = 'm')
TASKS = sys.argv[1:] or ['cost', 'policy', 'psi', 'sigma']
csv = lambda name: os.path.join(HERE, f'sec5_{name}.csv')

def load(v, t0 = T0):
    M = mCGE.WasteManagementCGE.load(os.path.join(PROJ, 'data', f'{v}{t0}CGE'))
    db0 = M.db.copy(); Rep = report.Standard(db0); d0 = Rep(db0, {}); d0['db'] = db0
    return M, Rep, d0

def summ(di, d0):
    out = dict(dQv_pct = 100*float(di['ΔQvTot_QvTot'].xs(YEAR)), dQr_pct = 100*float(di['ΔQrTot_QrTot'].xs(YEAR)),
               dQv_kt = 100*float((di['QvTot']-d0['QvTot']).xs(YEAR)), realY_pct = 100*float((di['RealGDP']/d0['RealGDP']-1).xs(YEAR)))
    try:
        out['Rb'] = float(di['RbvTot'].xs(YEAR))
    except Exception:
        out['Rb'] = np.nan
    try: # consumption-equivalent welfare change, as in notes/stage2/welfare_EV.py
        b = d0['db']; θ = float(b('crra').iloc[0])
        out['EV_pct'] = 100*((float(di['db']('vU').xs((T0, 'HH')))/float(b('vU').xs((T0, 'HH'))))**(1/(1-θ))-1)
    except Exception:
        out['EV_pct'] = np.nan
    return out

metal = lambda M, Rep, d0, c = 0.0: experiments.runIRR(M, Rep, d0, m = mMetal, Δ = .05, on = 'product', c = c)

# ------------------------------------------------------------------------------------------------------------
if 'cost' in TASKS:
    rows = []
    for v in ('vMain', 'vTiedExt'):
        M, Rep, d0 = load(v)
        for c in (0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5):
            rows.append(dict(version = v, c = c, **summ(metal(M, Rep, d0, c), d0)))
            log(f"cost {v} c={c}: virgin {rows[-1]['dQv_pct']:+.3f}% Rb={rows[-1]['Rb']:.3f}")
            pd.DataFrame(rows).to_csv(csv('cost'), index = False)

if 'costB' in TASKS: # the same grid with uniform waste intensities, the lowest rebound rate among the checks
    rows = []
    M, Rep, d0 = load('vRbstB')
    for c in (0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5):
        rows.append(dict(version = 'vRbstB', c = c, **summ(metal(M, Rep, d0, c), d0)))
        log(f"cost vRbstB c={c}: virgin {rows[-1]['dQv_pct']:+.3f}% Rb={rows[-1]['Rb']:.3f}")
        pd.DataFrame(rows).to_csv(csv('costB'), index = False)

# ------------------------------------------------------------------------------------------------------------
if 'policy' in TASKS:
    TARGET, TOL, MAXIT = -1.0, 1e-4, 12
    M, Rep, d0 = load('vMain')
    RUN = {'taxVirgin': lambda M, Rep, d0, x: experiments.runTaxVirgin(M, Rep, d0, Δ = x),
           'taxWasteGen': lambda M, Rep, d0, x: experiments.runTaxWasteGen(M, Rep, d0, Δ = x)}
    def solveFor(key, x0, x1):
        """ Secant search on the tax rate for the matched reduction in virgin material use. """
        xs, ys = [x0, x1], []
        for x in xs:
            di = RUN[key](M, Rep, d0, x); ys.append(summ(di, d0)['dQv_pct'])
        for it in range(MAXIT):
            if abs(ys[-1]-TARGET) < TOL: break
            x = xs[-1]+(TARGET-ys[-1])*(xs[-1]-xs[-2])/(ys[-1]-ys[-2])
            di = RUN[key](M, Rep, d0, x); xs.append(x); ys.append(summ(di, d0)['dQv_pct'])
            log(f'  {key} at {x:.5f}: virgin {ys[-1]:+.5f} %')
        else:
            raise RuntimeError(f'{key}: no convergence')
        return xs[-1], di
    rows, keep, rates = [], {}, {}
    for key, x0, x1 in (('taxVirgin', .01, .012), ('taxWasteGen', .03, .04)):
        rates[key], di = solveFor(key, x0, x1)
        rows.append(dict(version = 'vMain', exp = key, intensity = rates[key], **summ(di, d0)))
        keep[key] = {k: x for k, x in di.items() if k != 'db'}
        log(f"policy vMain {key}: rate {rates[key]:.5f}, recycled {rows[-1]['dQr_pct']:+.3f}%, output {rows[-1]['realY_pct']:+.4f}%")
    def others(v, M, Rep, d0):
        """ Instruments that do not lower virgin material use: mandate (both forms) and the subsidy on recycled inputs. """
        for instr in ('subsidy', 'shadow'):
            init, di = None, None
            for target in (.31, .35, .40, .45, .50):
                di = experiments.runRCMandate(M, Rep, d0, targetRate = target, m = mTextile, instrument = instr, init = init); init = di['db']
            rows.append(dict(version = v, exp = f'RCmandate_{instr}', intensity = float(di['instr'].xs(YEAR, level = 't').iloc[0]), **summ(di, d0)))
            log(f"policy {v} mandate {instr}: virgin {rows[-1]['dQv_pct']:+.4f}%")
        for x in (.10, .25):
            di = experiments.runSubsidyRecycledInputs(M, Rep, d0, Δ = x)
            rows.append(dict(version = v, exp = 'subsidyRecycledInputs', intensity = x, **summ(di, d0)))
            log(f"policy {v} subsidy {x}: virgin {rows[-1]['dQv_pct']:+.4f}%")
    others('vMain', M, Rep, d0)
    pd.DataFrame(rows).to_csv(csv('policy'), index = False)
    with open(os.path.join(PROJ, 'results', 'vMain_shocks_matched'), 'wb') as f:
        pickle.dump(dict(rates = rates, **keep), f)
    for v in ('vTiedExt', 'vRbstB'): # same rates in the two versions that move the policy results
        try:
            M, Rep, d0 = load(v)
            for key in RUN:
                di = RUN[key](M, Rep, d0, rates[key])
                rows.append(dict(version = v, exp = key, intensity = rates[key], **summ(di, d0)))
                log(f"policy {v} {key}: virgin {rows[-1]['dQv_pct']:+.3f}%, recycled {rows[-1]['dQr_pct']:+.3f}%")
            others(v, M, Rep, d0)
        except Exception as e:
            log(f'policy {v}: FAILED ({type(e).__name__}: {str(e)[:200]})')
        pd.DataFrame(rows).to_csv(csv('policy'), index = False)

# ------------------------------------------------------------------------------------------------------------
if 'psi' in TASKS:
    TOL, MAXIT, DAMP = 1e-5, 60, 0.6
    M, Rep, d0 = load('vMain'); db0 = d0['db']
    n2m = db0('n2m2k2o')
    vF = n2m[(n2m.get_level_values('k') == 'V') & (n2m.get_level_values('o') == 'F')].droplevel(['k', 'o'])
    p0 = adj.rc_pd(db0('p'), vF.get_level_values('n')); Xbase = d0['Qv']
    def priceFromQuantity(X, psi):
        ratio = (X/Xbase).dropna()**psi; parts = []
        for n, m in vF:
            pn = adj.rc_pd(p0, pd.Index([n], name = 'n'))
            parts.append(pn*pd.Series(ratio.xs(m, level = 'm').reindex(pn.index.get_level_values('t')).values, index = pn.index))
        return pd.concat(parts).rename('p').reindex(p0.index)
    def setPrices(p): M.db.aom(p, priority = 'second'); M.db.mergeInternal()
    rows = []
    for psi in (0.0, 0.5, 1.0, 2.0):
        for c in (0.0, 1.0):
            p = p0.copy()
            try:
                for it in range(MAXIT):
                    setPrices(p); di = metal(M, Rep, d0, c)
                    pStar = priceFromQuantity(di['Qv'], psi); gap = float((np.log(pStar)-np.log(p)).abs().max())
                    if gap < TOL: break
                    p = np.exp((1-DAMP)*np.log(p)+DAMP*np.log(pStar)).rename('p')
                else:
                    raise RuntimeError(f'no convergence (gap {gap:.2e})')
                rows.append(dict(psi = psi, c = c, **summ(di, d0)))
                log(f"psi={psi} c={c}: virgin {rows[-1]['dQv_pct']:+.3f}% Rb={rows[-1]['Rb']:.3f} ({it+1} iterations)")
            except Exception as e:
                log(f'psi={psi} c={c}: FAILED ({type(e).__name__}: {str(e)[:200]})')
            finally:
                setPrices(p0)
            pd.DataFrame(rows).to_csv(csv('psi'), index = False)

# ------------------------------------------------------------------------------------------------------------
if 'sigma' in TASKS:
    # KELM: material-service aggregate against capital, energy and labour (sigma_z); RxE: materials against services (sigma_zym)
    rows = []
    for nest, σs in (('RxE', (0.35, 0.95)), ('KELM', (0.35, 0.9)), ('both', (0.1, 1.5))):
        for σ in σs:
            try:
                M = mCGE.WasteManagementCGE.load(os.path.join(PROJ, 'data', 'vMain2019CGE'))
                mp = M.get('map', m = 'P').union(M.get('map', m = 'W'))
                nodes = mp[mp.get_level_values('n').isin(['KELM', 'RxE'] if nest == 'both' else [nest])].droplevel('nn').unique()
                M.db.aom(pd.Series(σ, index = nodes, name = 'sigma'), priority = 'second'); M.db.mergeInternal()
                base = M.solve(state = 'C')
                [M.db.__setitem__(k, base[k]) for k in M.db.getTypes(['var'])]
                Rep = report.Standard(base); d0 = Rep(base, {}); d0['db'] = base
                for c in (0.0, 0.5, 1.0, 1.5):
                    rows.append(dict(nest = nest, sigma = σ, c = c, **summ(metal(M, Rep, d0, c), d0)))
                    log(f"sigma {nest}={σ} c={c}: virgin {rows[-1]['dQv_pct']:+.3f}% Rb={rows[-1]['Rb']:.3f}")
                pd.DataFrame(rows).to_csv(csv('sigma'), index = False)
            except Exception as e:
                log(f'sigma {nest}={σ}: FAILED ({type(e).__name__}: {str(e)[:200]})')
log('DONE ' + ' '.join(TASKS))

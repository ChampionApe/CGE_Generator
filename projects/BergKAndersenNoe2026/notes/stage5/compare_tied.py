"""Stage 5 (2026-12-08): comparison of the four variants for the general waste service.
Reads results/{v}_shocks for vMain, vTiedGen, vTiedExt, vTiedOth and writes, beside this file,
  compare_tied_effects.csv   experiments, 2030
  compare_tied_checks.csv    baseline checks by sector, 2030 (base year for payments)
and prints both. Run with the GAMS46 python from the project folder:
  PYTHONUTF8=1 python notes/stage5/compare_tied.py"""
import os, sys, pickle, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.abspath(os.path.join(PROJ, '..', '..', 'py'))); os.chdir(sys.path[0])
from auxfuncs import *
os.chdir(PROJ)
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30); pd.set_option('display.max_rows', 200)
versions = {'vMain': 'Service input', 'vTiedGen': 'Per tonne generated', 'vTiedExt': 'Per tonne sent out', 'vTiedOth': 'Per unit other materials'}
versions = {k: l for k, l in versions.items() if os.path.exists(os.path.join('results', f'{k}_shocks'))}
sh = {k: pickle.load(open(os.path.join('results', f'{k}_shocks'), 'rb')) for k in versions}
T = 2030

def breakEven(x):
    """ cost share at which the rebound rate is one, linear between the runs on either side (nan if not bracketed) """
    c, r = np.array(x.index, dtype = float), x.values
    for i in range(len(c)-1):
        if (r[i]-1) * (r[i+1]-1) <= 0 and r[i] != r[i+1]:
            return c[i] + (r[i]-1) * (c[i+1]-c[i]) / (r[i]-r[i+1])
    return np.nan

def effects(s):
    d0 = s['Baseline']; out = {}
    qv = lambda k: 100*s[k]['ΔQvTot_QvTot'].xs(T)
    qr = lambda k: 100*s[k]['ΔQrTot_QrTot'].xs(T)
    rb = lambda k: s[k]['RbvTot'].xs(T)
    y  = lambda k: 100*(s[k]['RealGDP']/d0['RealGDP']-1).xs(T)
    out[('Baseline', 'Virgin use (kt)')] = 100*d0['QvTot'].xs(T) # model unit: 100 kt
    out[('Baseline', 'Circular rate (%)')] = 100*d0['CircularRateTot'].xs(T)
    for k, l in (('IRRmetal', '1a Metal'), ('IRRplastic', '1b Plastic'), ('IRRpaper', '1c Paper')):
        out[(l, 'Expected (kt)')] = 100*s[k]['Δexp'].xs(T, level = 't').sum()
        out[(l, 'Virgin use (%)')] = qv(k); out[(l, 'Rebound rate')] = rb(k); out[(l, 'Real gross output (%)')] = y(k)
    cs = pd.Series({0.0: rb('IRRmetal')} | {c: rb(f'IRRmetal_c{c}') for c in (0.5, 1.0, 1.5)})
    for c in (0.5, 1.0, 1.5):
        out[('1a Metal, costly', f'Rebound rate, c = {c}')] = cs[c]
        out[('1a Metal, costly', f'Virgin use (%), c = {c}')] = qv(f'IRRmetal_c{c}')
    out[('1a Metal, costly', 'Break-even cost share')] = breakEven(cs)
    out[('2 Recycling efficiency', 'Virgin use (%)')] = qv('RCEff'); out[('2 Recycling efficiency', 'Rebound rate')] = rb('RCEff')
    for k, l in (('taxVirgin', '3 Virgin tax'), ('taxWasteGen', '4 Waste tax'), ('subsidyRecycledInputs', '6 Subsidy, recycled inputs')):
        out[(l, 'Virgin use (%)')] = qv(k); out[(l, 'Recycled use (%)')] = qr(k); out[(l, 'Real gross output (%)')] = y(k)
    for k, l, u, f in (('RCmandate', 'subsidy', 'Subsidy rate (% of recycled price)', -100), ('RCmandateShadow', 'shadow', 'Shadow value (DKK/kg)', 10)): # model price unit: 10 DKK/kg
        out[('5 Mandate, ' + l, u)] = f*s[k]['instr'].xs(T, level = 't').iloc[0]
        out[('5 Mandate, ' + l, 'Virgin use (%)')] = qv(k)
    return pd.Series(out)

def checks(s):
    """ By sector: marginal cost of external treatment of metal, payments to the waste industry, and the cost of the
        tied general service relative to what it is tied to. """
    db = s['Baseline']['db']; out = {}
    pWext = db('pWext').xs(T, level = 't').xs('Metal', level = 'm')
    out['pWext metal (DKK/kg)'] = 10*pWext # model price unit: 10 DKK/kg
    qW = adj.rc_pd(db('qD'), pd.Index(['Waste'], name = 'n')).droplevel('n')
    out['General service, base year (bn DKK)'] = adj.rc_pd(qW, db('dWTy').droplevel('n').unique()).xs(db('t0')[0], level = 't') if len(db('dWTy')) else pd.Series(dtype = float)
    out['Payments to Waste incl. fees (bn DKK)'] = (adj.rc_pd(db('qD'), db('nw_D').union(pd.Index(['Waste'], name = 'n'))) * db('p')).dropna().groupby(['t','s']).sum().xs(T, level = 't')
    if len(db('dWTy')):
        pTy = (db('uWTy') * adj.rc_pd(db('pD'), db('dWTy'))).dropna().xs(T, level = 't').droplevel('n') # cost of the service per unit of its base
        oth = 'dWTyOth' in db.symbols and len(db('dWTyOth')) > 0
        out['Tied service per unit of base'] = pTy if oth else 10*pTy # DKK per DKK of other materials, or DKK/kg of tracked waste
        pR = adj.rc_pd(db('p'), db('nr2m_D').get_level_values('n')).xs(T, level = 't') # recycled material prices
        out['... relative to recycled metal price'] = pTy / pR.filter(like = 'Metal').iloc[0] if not oth else pd.Series(dtype = float)
    return pd.DataFrame(out)

eff = pd.concat({l: effects(sh[k]) for k, l in versions.items()}, axis = 1)
eff.to_csv(os.path.join(HERE, 'compare_tied_effects.csv'), encoding = 'utf-8-sig')
print(eff.round(3).to_string())
chk = pd.concat({l: checks(sh[k]) for k, l in versions.items()}, axis = 0)
chk.to_csv(os.path.join(HERE, 'compare_tied_checks.csv'), encoding = 'utf-8-sig')
print(chk.round(3).to_string())

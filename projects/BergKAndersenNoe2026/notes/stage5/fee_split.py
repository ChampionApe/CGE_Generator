"""Stage 5: per sector, payments to waste management that are tied to tonnes of tracked waste (fees and tied remainder)
and payments that are ordinary service inputs, plus the external cost per tonne of metal. Reads data/vMain2019CGE_db."""
import os, sys, pickle, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..')); MAIN = os.path.abspath(os.path.join(PROJ, '..', '..'))
os.chdir(os.path.join(MAIN, 'py')); sys.path.insert(0, os.path.join(MAIN, 'py'))
from auxfuncs import *
pd.set_option('display.width', 250)
with open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PROJ, 'data', 'vMain2019CGE_db'), 'rb') as f: db = pickle.load(f)
t = 2019
pD = db('pD').xs(t, level='t'); qD = db('qD').xs(t, level='t'); p = db('p').xs(t, level='t')
uD = db('uWS_D').xs(t, level='t'); qWS = db('qWS').xs(t, level='t'); kxi = (db('uWS_int')*db('intRcEff')).xs(t, level='t')
uTD = db('uWTD') if 'uWTD' in db.symbols else pd.Series(dtype=float); uTF = db('uWTF') if 'uWTF' in db.symbols else pd.Series(dtype=float)
n2mD = {m:n for n,m in db('n2m_D')}; n2mF = {m:n for n,m in db('n2m_F')}
rows = []
for (s, m), W in qWS.items():
    k = kxi.get((s,m), 0); k = 0 if pd.isna(k) else k; ext = W*(1-k); u = uD[(s,m)]
    fD = uTD.get((s,m), 1); fF = uTF.get((s,m), 1); fF = 0 if pd.isna(fF) else fF
    rows.append(dict(s=s, extD=ext*u*100, extF=ext*(1-u)*100, feeD=ext*u*fD*p[n2mD[m]], feeF=ext*(1-u)*fF*p[n2mF[m]]))
g = pd.DataFrame(rows).groupby('s').sum()
val = lambda s, n: qD.get((s,n), 0)*p[n]
g['tiedD'] = pd.Series({s: val(s,n) for (s,n) in db('dWTy')}); g['tiedF'] = pd.Series({s: val(s,n) for (s,n) in db('dWTyF')}); g = g.fillna(0)
g['nestD'] = [val(s,'Waste') - g.tiedD[s] for s in g.index]; g['nestF'] = [val(s,'Waste_F') - g.tiedF[s] for s in g.index]
g['tied share'] = (g.feeD+g.feeF+g.tiedD+g.tiedF)/(g.feeD+g.feeF+g.tiedD+g.tiedF+g.nestD+g.nestF)
g['dom DKK/kg'] = (g.feeD+g.tiedD)/g.extD*1000; g['for DKK/kg'] = (g.feeF+g.tiedF)/g.extF*1000
g.loc['TOTAL'] = g.sum(); T = g.loc['TOTAL']
g.loc['TOTAL','tied share'] = (T.feeD+T.feeF+T.tiedD+T.tiedF)/(T.feeD+T.feeF+T.tiedD+T.tiedF+T.nestD+T.nestF)
g.loc['TOTAL','dom DKK/kg'] = (T.feeD+T.tiedD)/T.extD*1000; g.loc['TOTAL','for DKK/kg'] = (T.feeF+T.tiedF)/T.extF*1000
print('2019 (kt, bn DKK)'); print(g.round(3).to_string())
print('fees DKK/kg, domestic:', {m: round(p[n]*10, 3) for m, n in n2mD.items()}, ' foreign:', {m: round(p[n]*10, 3) for m, n in n2mF.items()})
pW = db('pWext'); 
for y in (2019, 2030): print(y, 'pWext DKK/kg'); print((pW.xs(y, level='t')*10).unstack('m').round(2).to_string())
if len(uTD): print('service intensity at home'); print(uTD.unstack('m').round(3).to_string())
print('dWTy:', list(db('dWTy')), ' dWTyF:', list(db('dWTyF')))

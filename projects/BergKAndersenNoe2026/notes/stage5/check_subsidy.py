"""Stage 5 (2026-12-09): is the vMain solution for the subsidy on recycled inputs a proper solve?
Runs the subsidy at several rates, reports the GAMS model status from the newest listing file, the change in
lifetime utility and in material use. PYTHONUTF8=1 python notes/stage5/check_subsidy.py [version]"""
import os, sys, glob, re, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..')); MAIN = os.path.abspath(os.path.join(PROJ, '..', '..'))
os.chdir(os.path.join(MAIN, 'py')); sys.path.insert(0, os.path.join(MAIN, 'py'))
from auxfuncs import *
import mCGE
os.chdir(os.path.join(PROJ, 'py')); sys.path.insert(0, os.path.join(PROJ, 'py'))
import report, experiments
os.chdir(PROJ)
v = sys.argv[1] if len(sys.argv) > 1 else 'vMain'
M = mCGE.WasteManagementCGE.load(os.path.join(PROJ, 'data', f'{v}2019CGE'))
db0 = M.db.copy(); Rep = report.Standard(db0); d0 = Rep(db0, {}); d0['db'] = db0
def status():
    wd = M.ws.working_directory
    lst = max(glob.glob(os.path.join(wd, '*.lst')), key = os.path.getmtime)
    txt = open(lst, errors = 'ignore').read()
    return os.path.basename(lst), re.findall(r'\*\*\*\* (?:SOLVER|MODEL) STATUS\s+.*', txt)[-2:], re.findall(r'INFEASIBLE.*|Locally.*|\*\* .*', txt)[-3:]
V0 = float(db0('vU').xs((2019, 'HH')))
for x in (.02, .05, .10, .25):
    t = time.time()
    di = experiments.runSubsidyRecycledInputs(M, Rep, d0, Δ = x)
    V1 = float(di['db']('vU').xs((2019, 'HH')))
    print(f"{v} subsidy {x}: virgin {100*float(di['ΔQvTot_QvTot'].xs(2030)):+.4f}%  recycled {100*float(di['ΔQrTot_QrTot'].xs(2030)):+.4f}%  vU ratio-1 {V1/V0-1:+.3e}  ({time.time()-t:.0f}s)", flush = True)
    print('   ', status(), flush = True)
    dQr = (100*di['ΔQr'].xs(2030, level = 't')/d0['Qr'].xs(2030, level = 't')).round(2) if 'ΔQr' in di and 'Qr' in d0 else None
    print('    recycled by material (%):', None if dQr is None else dQr.to_dict(), flush = True)

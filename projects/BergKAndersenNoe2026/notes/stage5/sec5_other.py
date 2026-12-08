"""Stage 5 (2026-12-08): 2030 effects of the standard experiments in the robustness versions that exist as result files
-> sec5_other.csv (one row per version). PYTHONUTF8=1 python notes/stage5/sec5_other.py"""
import os, sys, pickle, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.abspath(os.path.join(PROJ, '..', '..', 'py'))); sys.path.insert(0, os.path.join(PROJ, 'py')); os.chdir(PROJ)
T, out = 2030, {}
for v in ('vMain', 'vTiedExt', 'vRbstB', 'vRbstT', 'vRbstMarkup100'):
    s = pickle.load(open(os.path.join('results', f'{v}_shocks'), 'rb')); d = {'Rb': s['IRRmetal']['RbvTot'].xs(T), 'metal_dQv': 100*s['IRRmetal']['ΔQvTot_QvTot'].xs(T)}
    for k in ('taxVirgin', 'taxWasteGen', 'subsidyRecycledInputs'):
        d[f'{k}_dQv'], d[f'{k}_dQr'] = 100*s[k]['ΔQvTot_QvTot'].xs(T), 100*s[k]['ΔQrTot_QrTot'].xs(T)
    out[v] = d
pd.DataFrame(out).T.to_csv(os.path.join(HERE, 'sec5_other.csv')); print(pd.DataFrame(out).T.round(3).to_string())

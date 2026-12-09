import pandas as pd, pickle, os, sys
PROJ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); MAIN = os.path.abspath(os.path.join(PROJ, '..', '..'))
os.chdir(os.path.join(MAIN, 'py')); sys.path.insert(0, os.path.join(MAIN, 'py')); import mCGE
sys.path.insert(0, os.path.join(PROJ, 'py')); os.chdir(PROJ)
pd.set_option('display.width', 250)
df = pd.read_csv('notes/stage5/robust_runs.csv'); print(df[df.table == 'main'].drop(columns = ['table', 'scenario', 'note']).round(4).to_string())
S = pickle.load(open('results/vMain_shocks_checked', 'rb'))
for e in ('5', '6'):
    d = S[e]; print(e); print((100*pd.DataFrame({'V': d['ΔQv_Qv'].xs(2030, level='t'), 'R': d['ΔQr_Qr'].xs(2030, level='t'), 'T': d['ΔQt_Qt'].xs(2030, level='t')})).round(3).to_string())
O = pickle.load(open('results/vMain_shocks', 'rb'))
for k, e in (('IRRmetal', '1a'), ('RCEff', '2'), ('RCmandate', '5')):
    print(k, 'stored vs checked:', float(O[k]['ΔQvTot_QvTot'].xs(2030)), float(S[e]['ΔQvTot_QvTot'].xs(2030)))

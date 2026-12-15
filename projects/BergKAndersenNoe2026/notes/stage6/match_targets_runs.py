"""All experiments in the check variant vRbstM (marginal recycling yields matched to their targets), with the routine of
notes/stage5/robust_runs.py -> notes/stage6/match_targets_runs.csv. Does not touch robust_runs.csv.
  PYTHONUTF8=1 python notes/stage6/match_targets_runs.py      (GAMS46; not while another GAMS job is live)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'stage5'))
sys.argv = [sys.argv[0], 'none']
import robust_runs as rr
rr.OUT = os.path.join(HERE, 'match_targets_runs.csv'); rr.ROWS = []
M, Rep, d0 = rr.load('vRbstM')
x = lambda k: d0['db'](k).xs(2019, level = 't')
print(rr.pd.DataFrame({k: x(k) for k in ('WTD_beta', 'WTD_alphal', 'WTD_alphau', 'WTD_zetaE', 'WTD_r', 'WTD_a')}).round(4).to_string(), flush = True)
rr.runAll(M, Rep, d0, 'RTmatch', 'Matched')
rr.log('DONE match_targets')

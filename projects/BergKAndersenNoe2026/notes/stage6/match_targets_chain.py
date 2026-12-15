"""Chain for the check variant vRbstM: M1_Data -> M2_CGE -> match_targets_runs.py. Log: notes/stage6/logs/match_targets_chain.log"""
import os, sys, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
PY = sys.executable; JUP = os.path.join(os.path.dirname(PY), 'Scripts', 'jupyter.exe')
LOGD = os.path.join(HERE, 'logs'); EXE = os.path.join(HERE, 'executed'); os.makedirs(LOGD, exist_ok = True); os.makedirs(EXE, exist_ok = True)
LOG = os.path.join(LOGD, 'match_targets_chain.log'); ENV = dict(os.environ, PYTHONUTF8 = '1'); t0 = time.time()
def log(msg):
    with open(LOG, 'a', encoding = 'utf-8') as f: f.write(f'[{time.time()-t0:8.1f}s] {msg}\n')
def run(name, cmd):
    log(f'START {name}')
    with open(os.path.join(LOGD, f'{name}.log'), 'w', encoding = 'utf-8') as f:
        r = subprocess.run(cmd, cwd = PROJ, env = ENV, stdout = f, stderr = subprocess.STDOUT)
    log(f'END   {name} exit={r.returncode}')
    if r.returncode != 0: log('FAILED'); sys.exit(1)
open(LOG, 'w').close()
for n in ('M1_Data', 'M2_CGE'):
    run(n, [JUP, 'nbconvert', '--to', 'notebook', '--execute', f'{n}.ipynb', '--ExecutePreprocessor.kernel_name=gams46',
            '--ExecutePreprocessor.timeout=7200', '--output', os.path.join(EXE, f'{n}.ipynb')])
run('match_targets_runs', [PY, os.path.join(HERE, 'match_targets_runs.py')])
log('DONE')

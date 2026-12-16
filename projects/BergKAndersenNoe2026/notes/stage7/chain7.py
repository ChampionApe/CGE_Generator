"""Stage 7 chain (2026-12-16): the plastic mandate in the main version, then the two metal price ratio variants
(data, model, runs). GAMS jobs share CGE_Generator/work_folder, so everything runs sequentially.
  PYTHONUTF8=1 python notes/stage7/chain7.py [first step name]      (GAMS46)
Log: notes/stage7/logs/chain7.log (ends with DONE or FAILED). A failed step does not stop the later ones unless they need it."""
import os, sys, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
PY = sys.executable; JUP = os.path.join(os.path.dirname(PY), 'Scripts', 'jupyter.exe')
LOGS = os.path.join(HERE, 'logs'); os.makedirs(LOGS, exist_ok = True)
LOG = os.path.join(LOGS, 'chain7.log'); ENV = dict(os.environ, PYTHONUTF8 = '1'); t0 = time.time()
def log(msg):
    with open(LOG, 'a', encoding = 'utf-8') as f: f.write(f'[{time.time()-t0:8.1f}s] {msg}\n')
def run(name, cmd, timeout = 4*3600):
    log(f'START {name}')
    with open(os.path.join(LOGS, f'chain7_{name}.log'), 'w', encoding = 'utf-8') as f:
        try:
            code = subprocess.run(cmd, cwd = PROJ, env = ENV, stdout = f, stderr = subprocess.STDOUT, timeout = timeout).returncode
        except subprocess.TimeoutExpired:
            code = 'timeout'
    log(f'END   {name} exit={code}')
    return code
def nb(name): # executed copy goes to notes/stage7/executed, the source notebook is left as it is
    return (name, [JUP, 'nbconvert', '--to', 'notebook', '--execute', f'{name}.ipynb', '--ExecutePreprocessor.kernel_name=gams46',
                   '--ExecutePreprocessor.timeout=14400', '--output-dir', os.path.join(HERE, 'executed')])
RUNS = os.path.join(HERE, 'price_mandate_runs.py')
STEPS = [('mandate', [PY, RUNS, 'mandate']), nb('P1_Data'), nb('P2_CGE'), nb('Q1_Data'), nb('Q2_CGE'), ('price', [PY, RUNS, 'price'])]

if __name__ == '__main__':
    names = [s[0] for s in STEPS]
    start = names.index(sys.argv[1]) if len(sys.argv) > 1 else 0
    if start == 0: open(LOG, 'w').close()
    failed = [name for name, cmd in STEPS[start:] if run(name, cmd) != 0]
    log('DONE' if not failed else 'FAILED ' + ' '.join(failed))

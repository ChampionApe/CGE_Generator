"""Stage 5 (2026-12-07): recalibrate the models after the price-index fix in E_pW (py/WasteFiles/gamsWaste.py:
recovered scrap valued at the recycled material price p[t,nn], not at the price of the waste-generating input).
The data notebooks are unaffected. Executes the model notebooks in place, sequentially (shared GAMS work folder).
Run with the GAMS46 python:  PYTHONUTF8=1 python notes/stage5/recalib.py [notebook ...]
Log: notes/stage5/logs/recalib.log (ends with DONE or FAILED)."""
import os, sys, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
PY = sys.executable; JUP = os.path.join(os.path.dirname(PY), 'Scripts', 'jupyter.exe')
LOGS = os.path.join(HERE, 'logs'); os.makedirs(LOGS, exist_ok = True)
LOG = os.path.join(LOGS, 'recalib.log'); ENV = dict(os.environ, PYTHONUTF8 = '1'); t0 = time.time()
def log(msg):
	with open(LOG, 'a', encoding = 'utf-8') as f: f.write(f'[{time.time()-t0:8.1f}s] {msg}\n')
names = sys.argv[1:] or ['2_CGE', 'A2_CGE', 'AL2_CGE', 'B2_CGE', 'C2_CGE', 'CL2_CGE', 'T2_CGE']
for name in names:
	log(f'START {name}')
	cmd = [JUP, 'nbconvert', '--to', 'notebook', '--execute', f'{name}.ipynb', '--ExecutePreprocessor.kernel_name=gams46', '--ExecutePreprocessor.timeout=14400', '--inplace']
	with open(os.path.join(LOGS, f'{name}.log'), 'w', encoding = 'utf-8') as f:
		code = subprocess.run(cmd, cwd = PROJ, env = ENV, stdout = f, stderr = subprocess.STDOUT).returncode
	log(f'END   {name} exit={code}')
	if code != 0: log('FAILED'); sys.exit(1)
log('DONE')

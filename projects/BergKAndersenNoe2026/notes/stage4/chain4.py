"""Stage 4 chain (2026-11-12): rebuild everything on the new IO data release (IO2019v26_WCGE_GRS, see
projects/IOdata/UPDATING_DATA.md) and with beta = 1 in B1_Data (notes/beta_check/README.md).

  1. data:        1_Data, A1_Data (A_H), AL1_Data (A_L), B1_Data, C1_Data (C_H), CL1_Data (C_L)  -> data/v*2019_db
  2. models:      2_CGE, A2_CGE, AL2_CGE, B2_CGE, C2_CGE, CL2_CGE                                   -> data/v*2019CGE(_db)
  3. experiments: 3_Shocks, A3_shocks, B3_shocks, C3_shocks                                        -> results/v*_shocks
  4. figures and robustness: 4_Plots, 5_Robust (executed copy in notes/stage3/executed, read by
     update_robust_tables.py), 5b_RobustMarkup
  5. notes computations (csv): cost sweep, elasticity sweep, welfare, ToT check, matched intensity, virgin supply
  6. outputs written into the paper folder: plot_stage2, py/paper_figures.py, make_benchmark_appendix.py,
     update_robust_tables.py (the other numbers in the text are updated by hand from the csv diffs)

Data and model notebooks are executed in place (they are tracked with outputs); the others are saved under
notes/stage4/executed. GAMS jobs share CGE_Generator/work_folder, so everything runs sequentially.
Run with the GAMS46 python:  PYTHONUTF8=1 python notes/stage4/chain4.py [first step name]
Log: notes/stage4/logs/chain4.log (ends with DONE or FAILED)."""
import os, sys, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
PY = sys.executable; JUP = os.path.join(os.path.dirname(PY), 'Scripts', 'jupyter.exe')
LOGS = os.path.join(HERE, 'logs'); EXE = os.path.join(HERE, 'executed'); EXE3 = os.path.join(PROJ, 'notes', 'stage3', 'executed')
for p in (LOGS, EXE, EXE3): os.makedirs(p, exist_ok = True)
LOG = os.path.join(LOGS, 'chain4.log'); ENV = dict(os.environ, PYTHONUTF8 = '1'); t0 = time.time()
def log(msg):
	with open(LOG, 'a', encoding = 'utf-8') as f: f.write(f'[{time.time()-t0:8.1f}s] {msg}\n')
def run(name, cmd, timeout = 4*3600):
	log(f'START {name}')
	with open(os.path.join(LOGS, f'{name}.log'), 'w', encoding = 'utf-8') as f:
		try:
			r = subprocess.run(cmd, cwd = PROJ, env = ENV, stdout = f, stderr = subprocess.STDOUT, timeout = timeout)
			code = r.returncode
		except subprocess.TimeoutExpired:
			code = 'timeout'
	log(f'END   {name} exit={code}')
	if code != 0: log('FAILED'); sys.exit(1)
def nb(name, inplace = False, out = None):
	cmd = [JUP, 'nbconvert', '--to', 'notebook', '--execute', f'{name}.ipynb', '--ExecutePreprocessor.kernel_name=gams46', '--ExecutePreprocessor.timeout=14400']
	cmd += ['--inplace'] if inplace else ['--output', out or os.path.join(EXE, f'{name}.ipynb')]
	return (name, cmd)
def py(path):
	return (os.path.splitext(os.path.basename(path))[0], [PY, os.path.join(PROJ, path)])

STEPS = [nb('1_Data', True), nb('A1_Data', True), nb('AL1_Data', True), nb('B1_Data', True), nb('C1_Data', True), nb('CL1_Data', True),
		 nb('2_CGE', True), nb('A2_CGE', True), nb('AL2_CGE', True), nb('B2_CGE', True), nb('C2_CGE', True), nb('CL2_CGE', True),
		 nb('3_Shocks', True), nb('A3_shocks', True), nb('B3_shocks', True), nb('C3_shocks', True),
		 nb('4_Plots', True), nb('5_Robust', out = os.path.join(EXE3, '5_Robust.ipynb')), nb('5b_RobustMarkup', True),
		 py('notes/stage0/run_costsweep_full.py'), py('notes/stage2/elasticity_sweep.py'), py('notes/stage2/welfare_EV.py'),
		 py('notes/stage2/welfare_ToT_check.py'), py('notes/stage3/matched_intensity.py'), py('notes/stage3/virgin_supply.py'),
		 py('notes/stage2/plot_stage2.py'), py('py/paper_figures.py'), py('notes/stage3/make_benchmark_appendix.py'),
		 py('notes/stage3/update_robust_tables.py')]

if __name__ == '__main__':
	names = [s[0] for s in STEPS]
	start = names.index(sys.argv[1]) if len(sys.argv) > 1 else 0
	if start == 0: open(LOG, 'w').close()
	for name, cmd in STEPS[start:]:
		run(name, cmd)
	log('DONE')

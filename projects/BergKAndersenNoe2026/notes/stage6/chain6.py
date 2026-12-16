"""Stage 6 chain (2026-12-15): rebuild everything that feeds the paper after the main version switched to matched marginal
recycling yields (weight on the beta target 1e-4 for metal, paper and rubber; 1_Data, B1_Data, C1_Data).

  1. data and models, in place: main, vRbstB, vRbstC_H, vRbstC_L, vRbstT (2020), vTiedExt
  2. experiments as result files: 3_Shocks, B3, T3, X3, 5b_RobustMarkup (read by sec5_other.py)
  3. runs behind section 5 and the appendices (csv), generated tables and figures

Not rebuilt, since the paper no longer uses them: vRbstA_L/H, vTiedGen, vTiedOth.
GAMS jobs share CGE_Generator/work_folder, so everything runs sequentially.
  PYTHONUTF8=1 python notes/stage6/chain6.py [first step name]      (GAMS46)
Log: notes/stage6/logs/chain6.log (ends with DONE or FAILED)."""
import os, sys, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
PY = sys.executable; JUP = os.path.join(os.path.dirname(PY), 'Scripts', 'jupyter.exe')
BASEPY = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(PY))), 'python.exe') # robust_tables.py needs python 3.12
LOGS = os.path.join(HERE, 'logs'); os.makedirs(LOGS, exist_ok = True)
LOG = os.path.join(LOGS, 'chain6.log'); ENV = dict(os.environ, PYTHONUTF8 = '1'); t0 = time.time()
def log(msg):
    with open(LOG, 'a', encoding = 'utf-8') as f: f.write(f'[{time.time()-t0:8.1f}s] {msg}\n')
def run(name, cmd, timeout = 4*3600):
    log(f'START {name}')
    with open(os.path.join(LOGS, f'chain6_{name}.log'), 'w', encoding = 'utf-8') as f:
        try:
            code = subprocess.run(cmd, cwd = PROJ, env = ENV, stdout = f, stderr = subprocess.STDOUT, timeout = timeout).returncode
        except subprocess.TimeoutExpired:
            code = 'timeout'
    log(f'END   {name} exit={code}')
    if code != 0: log('FAILED'); sys.exit(1)
def nb(name):
    return (name, [JUP, 'nbconvert', '--to', 'notebook', '--execute', f'{name}.ipynb', '--ExecutePreprocessor.kernel_name=gams46',
                   '--ExecutePreprocessor.timeout=14400', '--inplace'])
def py(path, *args, name = None):
    return (name or os.path.splitext(os.path.basename(path))[0], [PY, os.path.join(PROJ, path), *args])

STEPS = [nb(n) for n in ('1_Data', 'B1_Data', 'C1_Data', 'CL1_Data', 'T1_Data', 'X1_Data',
                         '2_CGE', 'B2_CGE', 'C2_CGE', 'CL2_CGE', 'T2_CGE', 'X2_CGE',
                         '3_Shocks', 'B3_shocks', 'T3_shocks', 'X3_shocks', '5b_RobustMarkup')] + [
         py('notes/stage5/sec5_runs.py', 'policy', name = 'sec5_policy'), py('notes/stage5/sec5_runs.py', 'cost', 'costB', 'psi', 'sigma'),
         py('notes/stage5/sec5_other.py'), py('notes/stage5/robust_runs.py'), ('robust_tables', [BASEPY, os.path.join(PROJ, 'notes/stage5/robust_tables.py')]),
         py('notes/stage5/welfare_tot.py'), py('notes/stage6/baseline_materials.py'), py('notes/stage6/plastic_rebound.py'),
         py('notes/stage6/sector_shares.py'), py('notes/stage6/plastic_rebound_cost.py'), py('notes/stage6/rceff_decomp.py'),
         py('notes/stage6/sec51_support.py'), py('py/paper_figures.py', 'results', 'robust')]

if __name__ == '__main__':
    names = [s[0] for s in STEPS]
    start = names.index(sys.argv[1]) if len(sys.argv) > 1 else 0
    if start == 0: open(LOG, 'w').close()
    for name, cmd in STEPS[start:]:
        run(name, cmd)
    log('DONE')

"""Stage 5 (2026-12-09): solver status after a solve. Model.solve returns a database also when GAMS stops without a
solution, so every run that feeds the paper is checked with these helpers."""
import os, glob, re

def status(M):
    """ (solver status, model status, number of infeasible rows) from the newest listing file of the workspace. """
    lst = max(glob.glob(os.path.join(M.ws.working_directory, '*.lst')), key = os.path.getmtime)
    txt = open(lst, errors = 'ignore').read()
    s = re.findall(r'\*\*\*\* SOLVER STATUS\s+(\d+)', txt); m = re.findall(r'\*\*\*\* MODEL STATUS\s+(\d+)', txt)
    inf = re.findall(r'REPORT SUMMARY :\s+(\d+) INFEASIBLE', txt)
    return (int(s[-1]) if s else None, int(m[-1]) if m else None, int(inf[-1]) if inf else None)

def ok(M):
    s, m, inf = status(M)
    return s == 1 and m in (1, 2, 15, 16, 17) and not inf

class NotSolved(RuntimeError): pass

def checked(M, fn, *args, **kwargs):
    """ Run an experiment function and raise if GAMS did not return a solution. """
    di = fn(*args, **kwargs)
    if not ok(M):
        raise NotSolved(f'{getattr(fn, "__name__", fn)}: solver/model status {status(M)}')
    return di

def stepped(M, fn, Rep, d0, key, target, steps, warm, **kwargs):
    """ Reach the intensity `target` of experiment fn (keyword `key`) through intermediate intensities, each started
        from the previous solution. warm(M, db) sets starting values. Baseline starting values are restored. """
    try:
        di = None
        for x in list(steps) + [target]:
            if di is not None: warm(M, di['db'])
            di = checked(M, fn, M, Rep, d0, **{key: x}, **kwargs)
        return di
    finally:
        warm(M, d0['db'])

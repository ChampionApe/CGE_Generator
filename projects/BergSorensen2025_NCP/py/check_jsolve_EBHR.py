""" Check whether the homotopy solve (jSolve) is square for the EB_HR regulation. Starts from the stored EB_HR solution so
    a square model converges immediately. Private GAMS folder. Usage (GAMS46 env, cwd = CGE_Generator/py): python check_jsolve_EBHR.py """
import os, sys, time, traceback
sys.path.insert(0, os.getcwd())
from auxfuncs import *
from pyDatabases.gpyDB import GpyDB
import mCGE, mOther, mEmissions
d = r"C:/Users/sxj477/Documents/GitHub/CGE_Generator/projects/BergSorensen2025_NCP"
work = r"C:/Users/sxj477/Documents/GitHub/CGE_Generator/work_folder/check_jsolve"; os.makedirs(work, exist_ok=True)
M = mCGE.NCP_CGE.load(os.path.join(d, "results", "GRH2M0_CDCGE"))
M.db = GpyDB(M._loadDbFrom, ws=work)
for m in M.m.values(): m.db = M.db
ws = M.ws
solHR = GpyDB(os.path.join(d, "results", "GRH2M0_CDCGE_EB_HR"))
[M.db.__setitem__(k, solHR[k]) for k in M.db.getTypes(["var"]) if k in solHR.symbols]
M.opt = False
M.welModule.__class__ = mOther.HouseholdWelfareUhat
M.updateRegulation("EB_HR")
M.db.mergeInternal()
t = time.time()
try:
    sol = M.jSolve(2, state="B")
    print(f"jSolve(2) for EB_HR: OK in {time.time()-t:.0f}s; tau 2019/2030/2050 = {[round(float(sol('tauCO2agg').loc[y]),4) for y in (2019,2030,2050)]}")
except Exception as e:
    print(f"jSolve(2) for EB_HR FAILED after {time.time()-t:.0f}s: {e.__class__.__name__}: {e}")
    lst = os.path.join(work, M.job.name + ".lst") if hasattr(M, "job") else None
    if lst and os.path.exists(lst):
        for line in open(lst, encoding="utf8", errors="ignore"):
            if line.startswith("****"): print("   ", line.strip()[:160])

""" Equivalent-variation welfare report consistent with the Uhat objective.
    EV_s = P^u0 * (Uhat0_s - Uhat_s); wealth-equivalent W_s = P^u0 * Uhat0_s; relative loss = 1 - Uhat_s/Uhat0_s.
    Usage (GAMS46 env, cwd = CGE_Generator/py): python report_EV.py <modelName> [<EB_OPT suffix, e.g. Uhat>]
    Writes results/EV_<modelName>[_<suffix>].csv """
import os, sys, time
sys.path.insert(0, os.getcwd())
from auxfuncs import *
from pyDatabases.gpyDB import GpyDB
import mCGE, mOther, mEmissions
import pandas as pd, numpy as np
pd.set_option("display.width", 220)

d = r"C:/Users/sxj477/Documents/GitHub/CGE_Generator/projects/BergSorensen2025_NCP"
name = sys.argv[1]
suffix = sys.argv[2] if len(sys.argv) > 2 else None
t0 = 2019
optKey = "EB_OPT" if suffix is None else f"EB_OPT_{suffix}"
if suffix is not None and not os.path.exists(os.path.join(d, "results", f"{name}_{optKey}")):
    optKey = "EB_OPT"; print(f"note: {name}_EB_OPT_{suffix} not found, using {name}_EB_OPT (exported with the new objective by the notebook)")
noOpt = not os.path.exists(os.path.join(d, "results", f"{name}_{optKey}"))
if noOpt: print(f"*** no converged optimal scenario for {name}: reporting the simple rules only")
states = ["Baseline", "LRP", "EB_HR"] + ([] if noOpt else [optKey])
labels = {"LRP": "Linear reduction", "EB_HR": "Hotelling (CB)", optKey: "Optimal (CB)"}

M = mCGE.NCP_CGE.load(os.path.join(d, "results", name))
workdir = r"C:/Users/sxj477/Documents/GitHub/CGE_Generator/work_folder/report"  # private GAMS folder: never collide with running solves
os.makedirs(workdir, exist_ok=True)
M.db = GpyDB(M._loadDbFrom, ws=workdir)
for m in M.m.values():
    m.db = M.db
ws = M.ws
sols = {k: GpyDB(os.path.join(d, "results", f"{name}_{k}")) for k in states}
hh = list(M.db("s_HH"))
scale = M.db._scale
M1990 = M.db("M1990"); g = M.db("g_LR")

# Intertemporal price index P^u at baseline (GAMS recursion from ReportCV.Ramsey_Inc, applied to every household group)
def emptySolve(**kwargs): return ""
M.solveStatement = emptySolve
CV = mOther.ReportCV(M, states=["Baseline"], base="Baseline")
[M.db.__setitem__(k, sols["Baseline"][k]) for k in M.db.getTypes(["var"]) if k in sols["Baseline"].symbols]
M.db.mergeInternal()
cp = ws.add_checkpoint()
M.solve(state="B", runJobOpt={"checkpoint": cp})
R = M.solve(text="".join(CV.Ramsey(s, "Baseline", True) for s in hh), addJobOpt={"checkpoint": cp})
Pu0 = R("pV").xs((t0, "Baseline"), level=("t", "state"))[hh]
assert np.allclose(Pu0.values, Pu0.values[0], rtol=1e-8), f"P^u differs across groups: {Pu0.to_dict()}"
Pu0 = float(Pu0.iloc[0])

def Uhat(sol):
    vU = sol("vU").xs(t0, level="t")[hh]; eps = sol("crra")[hh]
    return ((1 - eps) * vU) ** (1 / (1 - eps))
U0 = Uhat(sols["Baseline"])
W0 = Pu0 * U0                       # wealth-equivalents, model units
def reductions2050(sol):
    q = sol("qCO2agg") * (1 + g) ** (sol("qCO2agg").index - t0)
    return q.loc[:2050].sum()
red0 = reductions2050(sols["Baseline"])

rows = []
for k in states[1:]:
    U = Uhat(sols[k]); EV = Pu0 * (U0 - U)
    red = (red0 - reductions2050(sols[k])) * M1990         # cumulative reductions 2019-2050, physical units as in Main_4A
    row = {"policy": labels[k]}
    for s in hh: row[f"EV_{s}_pct"] = 100 * (1 - U[s] / U0[s])
    row["EV_avg_pct"] = 100 * (1 - U.sum() / U0.sum())
    row["EV_sum_model_units"] = EV.sum()
    row["EUR_per_ton"] = 1000 * EV.sum() / red / 7.46
    row["Welfare_objective_Uhat"] = U.sum()
    row["Welfare_objective_U"] = sols[k]("vU").xs(t0, level="t")[hh].sum()
    rows.append(row)
df = pd.DataFrame(rows).set_index("policy")
df.loc["Baseline", "Welfare_objective_Uhat"] = U0.sum()
df.loc["Baseline", "Welfare_objective_U"] = sols["Baseline"]("vU").xs(t0, level="t")[hh].sum()
if noOpt:
    df.loc["Optimal (CB)"] = float("nan")
wOpt = df.loc["Optimal (CB)", "Welfare_objective_Uhat"]; wBest = df.loc[["Linear reduction", "Hotelling (CB)"], "Welfare_objective_Uhat"].max()
if (not noOpt) and wOpt < wBest - 1e-9:
    print(f"*** SANITY CHECK FAILED for {name}: the 'optimal' scenario has a lower objective ({wOpt:.6f}) than the best simple rule ({wBest:.6f}); the NLP did not converge to an optimum. Re-solve before using these results.")
print(f"model {name} | P^u0 = {Pu0:.6f} | wealth-equivalents (model units): {W0.round(2).to_dict()}")
print(df.to_string(float_format=lambda x: f"{x:.6f}"))
out = os.path.join(d, "results", f"EV_{name}{'' if suffix is None else '_'+suffix}.csv")
df.to_csv(out); print("written", out)

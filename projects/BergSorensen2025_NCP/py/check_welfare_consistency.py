""" Consistency checks on stored solutions: intertemporal price index across household groups,
    reported CV vs Uhat-based EV. Run in the GAMS46 env from CGE_Generator/py as cwd. """
import os, sys, time
sys.path.insert(0, os.getcwd())
from auxfuncs import *
from pyDatabases.gpyDB import GpyDB
import mCGE, mOther, mEmissions
import pandas as pd, numpy as np
pd.set_option("display.width", 220); pd.set_option("display.float_format", lambda x: f"{x:.6f}")

d = r"C:/Users/sxj477/Documents/GitHub/CGE_Generator/projects/BergSorensen2025_NCP"
name = sys.argv[1] if len(sys.argv) > 1 else "GRH2M0_CDCGE"
t0 = 2019
states = ["Baseline", "LRP", "EB_HR", "EB_OPT"]

M = mCGE.NCP_CGE.load(os.path.join(d, "results", name))
ws = M.ws
sols = {k: GpyDB(os.path.join(d, "results", f"{name}_{k}")) for k in states}
hh = list(M.db("s_HH"))
twoGroups = "H2M" in hh

def emptySolve(**kwargs): return ""
M.solveStatement = emptySolve

def runReport(CV, textFun):
    out = {}
    cp = ws.add_checkpoint()
    CVsyms = ("state", "yInc", "HInc", "WInc", "ZInc", "TInc", "vAInc", "pV", "CV_pV", "CV_vA", "CV_HInc", "CV")
    for state in CV.states:
        [M.db.__setitem__(k, sols[state][k]) for k in M.db.getTypes(["var"]) if k in sols[state].symbols]
        if state != CV.base:
            CV.declared, CV.init = False, False
            [M.db.aom(out[CV.base](sym), name=sym, priority="second") for sym in CVsyms if sym in out[CV.base].symbols]
        M.db.mergeInternal()
        M.solve(state="B", runJobOpt={"checkpoint": cp})
        out[state] = M.solve(text=textFun(CV, state), addJobOpt={"checkpoint": cp})
    return out

t = time.time()
# 1. As in Main_4A (Table 2): Ramsey CV for smoothers, static CV for H2M
CV1 = mOther.ReportCV(M, states=states.copy(), base="Baseline")
f1 = (lambda CV, s: CV.Ramsey("Ramsey", s, True) + CV.StaticNCES("H2M", s, True)) if twoGroups else (lambda CV, s: CV.Ramsey("HH", s, True))
R1 = runReport(CV1, f1)
# 2. Intertemporal price index for both groups (Ramsey_Inc recursion applied to H2M as well)
CV2 = mOther.ReportCV(M, states=states.copy(), base="Baseline")
f2 = (lambda CV, s: CV.Ramsey("Ramsey", s, True) + CV.Ramsey("H2M", s, True)) if twoGroups else (lambda CV, s: CV.Ramsey("HH", s, True))
R2 = runReport(CV2, f2)
print(f"reports done in {time.time()-t:.0f}s")

# Collect
rows = []
for k in states:
    vU = sols[k]("vU").xs(t0, level="t")[hh]
    eps = sols[k]("crra")[hh]
    Uhat = ((1 - eps) * vU) ** (1 / (1 - eps))
    pV1 = R1[k]("pV").xs((t0, k), level=("t", "state"))[hh]
    pV2 = R2[k]("pV").xs((t0, k), level=("t", "state"))[hh]
    W = R1[k]("HInc").xs((t0, k), level=("t", "state")).add(R1[k]("vAInc").xs((t0, k), level=("t", "state")), fill_value=0)[hh]
    CV = R1[k]("CV").xs((t0, k), level=("t", "state"))[hh] if k != "Baseline" else pd.Series(0.0, index=hh)
    for s in hh:
        rows.append(dict(state=k, s=s, vU=vU[s], Uhat=Uhat[s], pV_table2=pV1[s], pV_intertemporal=pV2[s], wealth=W[s], pV_x_Uhat=pV2[s] * Uhat[s], CV=CV[s]))
df = pd.DataFrame(rows).set_index(["state", "s"])
print("\n=== Levels at t0 ===")
print(df)
base = df.xs("Baseline", level="state")
print("\n=== Baseline: wealth vs pV*Uhat (should coincide for the smoother) ===")
print(pd.DataFrame({"wealth": base["wealth"], "pV*Uhat": base["pV_x_Uhat"], "ratio": base["wealth"] / base["pV_x_Uhat"]}))
print("\n=== Losses in % of baseline wealth-equivalent ===")
out = []
for k in states[1:]:
    x = df.xs(k, level="state")
    for s in hh:
        out.append(dict(state=k, s=s,
                        CV_table2_pct=100 * x.loc[s, "CV"] / base.loc[s, "wealth"],
                        EV_Uhat_pct=100 * (1 - x.loc[s, "Uhat"] / base.loc[s, "Uhat"]),
                        CV_Uhat_pct=100 * (x.loc[s, "pV_intertemporal"] / base.loc[s, "pV_intertemporal"]) * (1 - x.loc[s, "Uhat"] / base.loc[s, "Uhat"]),
                        pVratio=x.loc[s, "pV_intertemporal"] / base.loc[s, "pV_intertemporal"]))
o = pd.DataFrame(out).set_index(["state", "s"])
print(o)
# population-weighted aggregates
print("\n=== Aggregates (sum over groups / sum of baseline wealth-equivalents) ===")
agg = []
for k in states[1:]:
    x = df.xs(k, level="state")
    agg.append(dict(state=k,
                    table2_avg=100 * x["CV"].sum() / base["wealth"].sum(),
                    EV_Uhat_avg=100 * (1 - x["Uhat"].sum() / base["Uhat"].sum()),
                    EV_Uhat_avg_pVweighted=100 * (1 - (base["pV_intertemporal"] * x["Uhat"]).sum() / (base["pV_intertemporal"] * base["Uhat"]).sum())))
print(pd.DataFrame(agg).set_index("state"))

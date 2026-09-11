""" Re-solve the optimal-policy scenario (EB_OPT) for a stored model instance with a chosen welfare objective.
    Usage (GAMS46 env, cwd = CGE_Generator/py):
        python resolve_EB_OPT.py <modelName> <objective> [<outSuffix>] [<workdir>]
    objective: 'U'    -> original: sum_s vU (HouseholdWelfare)
               'Uhat' -> consumption-equivalent: sum_s ((1-crra)*vU)**(1/(1-crra)) (HouseholdWelfareUhat)
    Solution exported to results/<modelName>_EB_OPT_<outSuffix> (default suffix = objective).
    Mirrors Main_3_Shocks cells 45-51: warm start from the stored EB_HR solution. """
import os, sys, time
sys.path.insert(0, os.getcwd())
from auxfuncs import *
from pyDatabases.gpyDB import GpyDB
import mCGE, mOther, mEmissions

d = r"C:/Users/sxj477/Documents/GitHub/CGE_Generator/projects/BergSorensen2025_NCP"
name = sys.argv[1]
objective = sys.argv[2] if len(sys.argv) > 2 else "Uhat"
suffix = sys.argv[3] if len(sys.argv) > 3 else objective
cls = {"U": mOther.HouseholdWelfare, "Uhat": mOther.HouseholdWelfareUhat}[objective]

T0 = time.time()
def log(msg): print(f"[{time.time()-T0:7.0f}s] {msg}", flush=True)

M = mCGE.NCP_CGE.load(os.path.join(d, "results", name))
workdir = sys.argv[4] if len(sys.argv) > 4 else None
if workdir:  # private GAMS working directory so several solves can run in parallel
    os.makedirs(workdir, exist_ok=True)
    M.db = GpyDB(M._loadDbFrom, ws=workdir)
    for m in M.m.values():
        m.db = M.db
ws = M.ws
log(f"loaded {name}; regulation={M.regulation}, opt={M.opt}, welfare class={type(M.welModule).__name__}")

# Warm start from stored EB_HR solution (Hotelling rule with carbon budget):
warmState = sys.argv[7] if len(sys.argv) > 7 else "EB_HR"   # stored scenario used as warm start for the EB_HR solve / NLP (EB_HR or LRP)
solHR = GpyDB(os.path.join(d, "results", f"{name}_{warmState}"))
log(f"warm start from stored scenario {warmState}")
[M.db.__setitem__(k, solHR[k]) for k in M.db.getTypes(["var"]) if k in solHR.symbols]
M.db.mergeInternal()
M.opt = False
M.welModule.__class__ = cls  # must precede the checkpoint: the objective equation is compiled into it
M.updateRegulation(warmState)   # the checkpoint solve uses the regulation of the warm-start scenario (square); the NLP model is defined from the same blocks
log(f"welfare class set to {type(M.welModule).__name__}; objective text: {M.welModule.equationText.strip().splitlines()[1].strip()}")
cp = ws.add_checkpoint()
M.solve(runJobOpt={"checkpoint": cp})
log(f"{warmState} warm-start solve done (CNS)")

# Switch regulation, solve NLP (objective class was swapped before the warm-start checkpoint):
M.updateRegulation("EB_OPT")

# Optional: warm start from a given tax path (5th argument '<model>_<state>', e.g. GRH2M0_CDCGE_EB_OPT_Uhat) by a
# homotopy on the tax path with taxes fixed (square CNS solves), so that the NLP starts from a feasible point near it.
startPath = sys.argv[5] if len(sys.argv) > 5 else None
if startPath in ("", "none", "None"): startPath = None   # placeholder from the PowerShell wrapper (an empty argument would be dropped)
startMode = sys.argv[6] if len(sys.argv) > 6 else "homotopy"   # "homotopy": square solves along the path; "init": only initialise the NLP tax levels at the path
initText = ""
if startPath and startMode == "init":
    src = GpyDB(os.path.join(d, "results", startPath))("tauCO2agg")
    tNB = list(M.db("t_SYT_NB"))
    tau1 = src.reindex(tNB).fillna(method="ffill")
    initText = "\n".join(f"tauCO2agg.l['{int(t)}'] = {float(v):.10f};" for t, v in tau1.items())
    log(f"NLP tax levels initialised at the path of {startPath} (CONOPT restores feasibility)")
elif startPath:
    src = GpyDB(os.path.join(d, "results", startPath))("tauCO2agg")
    tNB = list(M.db("t_SYT_NB"))
    tau0 = M.db("tauCO2agg").reindex(tNB)
    tau1 = src.reindex(tNB).fillna(method="ffill")
    nSteps = 10
    for k in range(1, nSteps + 1):
        path = tau0 + (tau1 - tau0) * k / nSteps
        fx = "\n".join(f"tauCO2agg.fx['{int(t)}'] = {float(v):.10f};" for t, v in path.items())
        # NB: no .lo/.up statements here: they would release variables that are fixed in the EB_HR state (e.g. pKEOP for
        # each technology) and make the square system non-square. Bounds are set only in the NLP text below.
        modelDef = M.compiler(M.defineModel(), has_read_file=True) if k == 1 else ""   # the model statement is saved in the checkpoint after step 1; redefining it is a compile error
        stepText = f"""
{modelDef}
{fx}
solve {M.modelName(state='B')} using CNS;
"""
        M.solve(text=stepText, addJobOpt={"checkpoint": cp}, runJobOpt={"checkpoint": cp})
        log(f"tax-path homotopy step {k}/{nSteps} done (tau 2019 = {float(path.iloc[0]):.3f})")
    # release the taxes again for the NLP (bounds re-imposed in the NLP text below)
    log(f"warm start from tax path of {startPath} complete")
log(f"objective switched to {cls.__name__}; solve statement: {M.solveStatement(state='B').strip()}")
# Optional 8th argument 'lo,up' (e.g. '0.5,2'): confine the taxes of the control years to a band around the warm-start path
# (helps CONOPT stay in the region where the equilibrium equations are well behaved; a valid optimum has no bound binding).
bandText = ""
if len(sys.argv) > 8 and sys.argv[8] not in ("", "none"):
    fLo, fUp = (float(x) for x in sys.argv[8].split(","))
    base = M.db("tauCO2agg").reindex(list(M.db("t_SYT_NB")))
    bandText = "\n".join(f"tauCO2agg.lo['{int(t)}'] = {max(1.0, fLo*float(v)):.10f}; tauCO2agg.up['{int(t)}'] = {fUp*float(v):.10f};" for t, v in base.items())
    log(f"tax band [{fLo}, {fUp}] x warm-start path imposed on the control years")
text = f"""
{"" if (startPath and startMode == "homotopy") else M.compiler(M.defineModel(), has_read_file=True)}
tauCO2agg.lo[t]$(t_SYT_NB[t]) = 1; # lower bound >0 for numerical stability.
{initText}
tauCO2agg.up[t]$(t_SYT_NB[t]) = inf;
{bandText}
pKEOP.lo[t,tech]$(dTech[t,tech]) = 0.001; # lower bound on prices
pD.lo[t,s,n]$(P_dur[s,n]) = 0.0001; # lower bound and stuff
{M.solveStatement()}
"""
sol = M.solve(text=text, addJobOpt={"checkpoint": cp})
log("EB_OPT NLP solve done")
try:
    lst = os.path.join(ws.working_directory, M.job.name + ".lst")
    for line in open(lst, encoding="utf8", errors="ignore"):
        if any(k in line for k in ("SOLVER STATUS", "MODEL STATUS", "RESOURCE USAGE", "ITERATION COUNT", "OBJECTIVE VALUE")):
            log(line.strip())
except Exception as e:
    log(f"could not read lst: {e}")
if bandText:
    tauS = sol("tauCO2agg").reindex(list(M.db("t_SYT_NB"))); baseS = M.db("tauCO2agg").reindex(list(M.db("t_SYT_NB")))
    lo = (fLo*baseS).clip(lower=1.0); up = fUp*baseS
    nb = int(((tauS <= lo*1.001) | (tauS >= up*0.999)).sum())
    log(f"band check: {nb} of {len(tauS)} control-year taxes at a band bound (0 means the band does not bind)")
sol.export(name=f"{name}_EB_OPT_{suffix}", repo=os.path.join(d, "results"))
log(f"exported results/{name}_EB_OPT_{suffix}")
# Report objective and lifetime utilities at t0
t0 = 2019
vU = sol("vU").xs(t0, level="t")
crra = sol("crra")
Uhat = ((1 - crra) * vU) ** (1 / (1 - crra))
log(f"Welfare = {float(sol('Welfare')):.8f}")
log(f"vU(t0)  = {vU.round(8).to_dict()}")
log(f"Uhat(t0)= {Uhat.round(6).to_dict()}  sum = {Uhat.sum():.6f}")
log(f"tauCO2agg first 8 years: {sol('tauCO2agg').loc[t0:t0+7].round(5).to_dict()}")

""" Prepare notebooks for the paper revision (September 2026):
    (a) switch all calibration/shock notebooks to the consumption-equivalent welfare objective (HouseholdWelfareUhat);
    (b) create the new sensitivity chains SENS5 (interest rate 4.5%), SENS6 (adjustment costs doubled),
        SENS7 (net zero 2060) and SENS8 (Danish legislated path: -70% vs 1990 in 2030, net zero 2050, single budget).
    Idempotent: re-running does not duplicate cells. Run from the project folder. """
import json, copy, os, re, sys
import nbformat
d = r"C:/Users/sxj477/Documents/GitHub/CGE_Generator/projects/BergSorensen2025_NCP"
os.chdir(d)

def load(nb): return json.load(open(nb, encoding="utf8"))
def save(nb, obj):
    nbformat.validate(nbformat.from_dict(obj))
    json.dump(obj, open(nb, "w", encoding="utf8"), indent=1, ensure_ascii=False); print("wrote", nb)
def md(text): return {"cell_type": "markdown", "metadata": {}, "source": [text]}
def code(text): return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [text]}
def src(c): return "".join(c["source"])
def find(cells, pattern, cell_type="code"):
    hits = [i for i, c in enumerate(cells) if c["cell_type"] == cell_type and re.search(pattern, src(c))]
    assert len(hits) == 1, f"pattern {pattern!r} found {len(hits)} times"
    return hits[0]
def edit(cells, i, old, new):
    s = src(cells[i]); assert old in s, f"{old!r} not in cell {i}"; cells[i]["source"] = [s.replace(old, new)]

WEL_TAG = "HouseholdWelfareUhat"
WEL_MD = ("*Welfare objective (paper revision, September 2026): the optimal policy maximizes the population-weighted sum of "
          "consumption-equivalent lifetime utilities, $W=\\sum_s \\hat U_s$ with $\\hat U_s=[(1-\\epsilon)U_s]^{1/(1-\\epsilon)}$, "
          "implemented by the `HouseholdWelfareUhat` class. This replaces the sum of CRRA lifetime utilities used in earlier versions; "
          "see section 3.2 of the paper. Re-attaching the module here makes the shocks notebooks independent of which class the stored "
          "calibrated instance was pickled with.*")
WEL_CODE = "M.stdWelfare('W', cl = 'HouseholdWelfareUhat', active = False) # consumption-equivalent objective; the NLP solver is activated later through regulation 'EB_OPT'"

# (a) calibration notebooks: switch the class in the existing stdWelfare call
for nb in ["Main_2_CGE.ipynb", "SENS1_2_CGE.ipynb", "SENS2_2_CGE.ipynb", "SENS4_2_CGE.ipynb"]:
    o = load(nb); cells = o["cells"]
    i = find(cells, r"M\.stdWelfare\('W'")
    if WEL_TAG not in src(cells[i]):
        edit(cells, i, "M.stdWelfare('W', active = False)", "M.stdWelfare('W', cl = 'HouseholdWelfareUhat', active = False)")
        cells.insert(i, md(WEL_MD))
        save(nb, o)
    else: print(nb, "already switched")

# (a) shocks notebooks: re-attach the module right after the model instance is loaded
def add_welfare_cell(cells):
    if any(WEL_TAG in src(c) for c in cells if c["cell_type"] == "code"): return False
    i = find(cells, r"M = mCGE\.NCP_CGE\.load\(")
    cells.insert(i + 1, md(WEL_MD)); cells.insert(i + 2, code(WEL_CODE)); return True
for nb in ["Main_3_Shocks.ipynb", "SENS1_3_Shocks.ipynb", "SENS2_3_Shocks.ipynb", "SENS3_3_Shocks.ipynb", "SENS4_3_Shocks.ipynb"]:
    o = load(nb)
    if add_welfare_cell(o["cells"]): save(nb, o)
    else: print(nb, "already has welfare cell")

# (b) new chains -------------------------------------------------------------------------------------------------
def data_notebook(tag, description, extra=None):
    """ From SENS1_1_Data: new name, reuse the main technology databases (they do not depend on r or adjustment costs),
        run the main model-data notebook, optional extra cells inserted before it. """
    o = load("SENS1_1_Data.ipynb"); cells = o["cells"]
    i = find(cells, r"repeats", "markdown"); cells[i] = md(description)
    i = find(cells, r"^name = 'GRH2M0_SENS1'")
    edit(cells, i, "name = 'GRH2M0_SENS1'", f"name = 'GRH2M0_{tag}'")
    edit(cells, i, "createAbateData = True", "createAbateData = False")
    i = find(cells, r"%run SENS1_1A_ModelData\.ipynb")
    cells[i] = code("%run Main_1A_ModelData.ipynb")
    if extra:
        for c in reversed(extra): cells.insert(i, c)
    for db in ("CCS", "ELEC", "Transport"):
        j = find(cells, rf"SENS1_{db}_db")
        cells[j]["source"] = [src(cells[j]).replace(f"SENS1_{db}_db", f"{db}_db")]
    save(f"{tag}_1_Data.ipynb", o)

def cge_notebook(tag, description, mutate=None):
    o = load("Main_2_CGE.ipynb"); cells = o["cells"]
    i = find(cells, r"v = 'GRH2M0_CD'")
    edit(cells, i, "v = 'GRH2M0_CD'", f"v = 'GRH2M0_{tag}'")
    cells.insert(i, md(description))
    # drop the 'B. Zero profits' block (only used by SENS3, which loads the main instance's _ZP solution)
    b = find(cells, r"### B\. Zero profits", "markdown"); c = find(cells, r"### C\. Eliminate marginal taxes", "markdown")
    del cells[b:c]
    cells.insert(b, md("*(The zero-profit version of the main notebook is not created here; it is only used by sensitivity 3.)*"))
    if mutate: mutate(cells)
    save(f"{tag}_2_CGE.ipynb", o)

def shocks_notebook(tag, description, v=None, targets=None, rename=False, budgetHomotopy=False):
    o = load("Main_3_Shocks.ipynb"); cells = o["cells"]
    i = find(cells, r"M = mCGE\.NCP_CGE\.load\(")
    if v: edit(cells, i, "v = 'GRH2M0_CD'", f"v = 'GRH2M0_{v}'")
    cells.insert(i, md(description))
    if targets:
        # private GAMS working folder (so this notebook can run alongside another chain) and no clean-up of the shared folder
        cells[0]["source"] = [src(cells[0]).replace("clean_up = True", "clean_up = False")]
        # the description was inserted at i, so the load cell is now at i+1 and the welfare cells at i+2/i+3; go right after the load cell
        cells.insert(i + 2, md("*Private GAMS working folder for this notebook, so that it can run in parallel with other notebooks that use the shared work folder:*"))
        cells.insert(i + 3, code(f"work = os.path.join(d['work'], 'sens_{tag}')\nos.makedirs(work, exist_ok = True)\n"
                                 "M.db = GpyDB(M._loadDbFrom, ws = work)\nfor m in M.m.values(): m.db = M.db\n"
                                 "ws = M.ws\ncp = ws.add_checkpoint() # GamsCheckpoint\ndb0 = M.db.copy(); sols = {'Baseline': db0}"))
        j = find(cells, r"targets1 = pd\.Series\(\[0\], index = pd\.Index\(\[2050\]")
        cells[j] = code(targets)
        # Skip the SYT_EXO / SYT_HR stepping stones (for a 2060 target the frozen-tax path is too abrupt a start and the
        # homotopy fails); keep the target module, and warm-start the linear reduction path from the main model's stored
        # 2050 linear-path solution instead of the SYT_HR solution.
        a = find(cells, r"^## 1\. Implement SYT regulation", "markdown") if any(re.search(r"^## 1\. Implement SYT regulation", src(c)) for c in cells if c["cell_type"] == "markdown") else find(cells, r"## 1\. Implement SYT regulation", "markdown")
        b = find(cells, r"## 2\. Linear reduction path", "markdown")
        del cells[a:b]
        cells.insert(a, md("## 1. Emission target module\n*The single-year-target scenarios (SYT_EXO, SYT_HR) of the main notebook are only warm starts for the linear reduction path. "
                           "With a different target path they are not needed and, for a 2060 target, the frozen-tax scenario does not solve, so we only attach the "
                           "target module here and warm-start the linear reduction path from the main model's stored linear-path solution below.*"))
        cells.insert(a + 1, code("M.db['tauCO2agg0'] = M.db('tauCO2agg').copy()\nM.stdEmissionTargets('MT') # add module with targets\n"
                                 "warmLRP = GpyDB(os.path.join(d['results'], 'GRH2M0_CDCGE_LRP')) # main model's linear-path solution (net zero 2050), used as starting point"))
        k = find(cells, r"^state = 'LRP'") if any(re.search(r"^state = 'LRP'", src(c)) for c in cells if c["cell_type"] == "code") else find(cells, r"state = 'LRP'")
        edit(cells, k, "[M.db.__setitem__(k, sols['SYT_HR'][k]) for k in M.db.getTypes(['var']) if k in sols['SYT_HR'].symbols]; # use solution database",
                       "[M.db.__setitem__(k, warmLRP[k]) for k in M.db.getTypes(['var']) if k in warmLRP.symbols and k not in targetSymbols1]; # warm start from the main model's linear-path solution; the target-path symbols are stored as variables and must NOT be copied")
        km = find(cells, r"Update regulation, turn off welfare optimizing module, go back to SYT solution", "markdown")
        cells[km] = md("Update regulation, turn off welfare optimizing module, warm-start from the main model's linear reduction path (net zero 2050) and solve:")
        # EB_HR: a plain solve from the new linear path stalls (40+ min without convergence for the 2060 target), and the
        # homotopy solve (jSolve) is not square for the EB regulations. Keep the plain solve but warm-start it from the main
        # model's stored Hotelling-with-budget solution, which already has the Hotelling shape.
        kh = find(cells, r"^state = 'EB_HR'") if any(re.search(r"^state = 'EB_HR'", src(c)) for c in cells if c["cell_type"] == "code") else find(cells, r"state = 'EB_HR'\nM\.updateRegulation")
        if budgetHomotopy:
            # same end year as the main analysis: move the budget gradually from the main model's value to the new one
            # (the plain solve from the 2050 Hotelling solution took ~5 hours for the 2060 target; each step here is a small change)
            cells[kh] = code("state = 'EB_HR'\nM.updateRegulation(state)\nM.opt = False # disable numerical optimizer\n"
                             "warmHR = GpyDB(os.path.join(d['results'], 'GRH2M0_CDCGE_EB_HR')) # main model's Hotelling-with-budget solution (net zero 2050) as starting point\n"
                             "[M.db.__setitem__(k, warmHR[k]) for k in M.db.getTypes(['var']) if k in warmHR.symbols and k not in targetSymbols1]; # do not copy the target-path symbols\n"
                             "budgetNew = M.db('qCO2_EB').copy(); budget0 = warmHR('qCO2_EB').reindex(budgetNew.index)\n"
                             "nSteps = 10\n"
                             "for k in range(1, nSteps+1):\n"
                             "    M.db['qCO2_EB'].vals = budget0 + (budgetNew-budget0)*k/nSteps\n"
                             "    M.db.mergeInternal()\n"
                             "    sols[state] = M.solve(runJobOpt = {'checkpoint': cp}) # plain solve at each step (the homotopy solve is not square for the EB regulations)\n"
                             "    [M.db.__setitem__(kk, sols[state][kk]) for kk in M.db.getTypes(['var']) if kk in sols[state].symbols and kk not in targetSymbols1];\n"
                             "    print(f'budget homotopy step {k}/{nSteps}: budget = {float(M.db(\"qCO2_EB\").iloc[0]):.4f}', flush = True)\n"
                             "M.db['qCO2_EB'].vals = budgetNew # exact target budget (last step already used it)")
        else:
            cells[kh] = code("state = 'EB_HR'\nM.updateRegulation(state)\nM.opt = False # disable numerical optimizer\n"
                             "warmHR = GpyDB(os.path.join(d['results'], 'GRH2M0_CDCGE_EB_HR')) # main model's Hotelling-with-budget solution (net zero 2050) as starting point\n"
                             "[M.db.__setitem__(k, warmHR[k]) for k in M.db.getTypes(['var']) if k in warmHR.symbols and k not in targetSymbols1]; # do not copy the target-path symbols\n"
                             "M.db.mergeInternal()\n"
                             "sols[state] = M.solve(runJobOpt = {'checkpoint': cp}) # plain solve (the homotopy solve is not square for the EB regulations)")
    if rename:
        j = find(cells, r"v\.export\(name = f'\{M\.name\}_\{k\}'")
        cells.insert(j, md("*Rename to the sensitivity check so that the main results are not overwritten:*"))
        cells.insert(j + 1, code(f"name = 'GRH2M0_{tag}CGE'\nM.name = name\nM.db.name = name+'db'"))
    save(f"{tag}_3_Shocks.ipynb", o)

# SENS5: interest rate 4.5 %
data_notebook("SENS5",
    "The notebook repeats ```Main_1_Data.ipynb``` with a long-run real interest rate of 4.5% instead of 5%. The discount factor follows from "
    "$\\beta=(1+g)^{\\epsilon}/(1+r)$ and stays below one ($0.9956$); a 4% rate would give $\\beta>1$ with $g=2\\%$ and $\\epsilon=2$. "
    "The technology databases from the main version are reused, since they do not depend on the interest rate.",
    extra=[md("*Sensitivity: lower long-run real interest rate. `R_LR` is the gross rate from the IO database (1.05 in the main version); override it before the model data are created (discount factor, interest rate path and user costs are derived from it in `Main_1A_ModelData`):*"),
           code("db['R_LR'] = gpy(1.045, name = 'R_LR', type = 'par')\nassert (1+db('g_LR'))**2/db('R_LR') < 1, 'discount factor must be below one'")])
cge_notebook("SENS5", "*Sensitivity 5: long-run real interest rate 4.5% (set in `SENS5_1_Data`). Otherwise identical to `Main_2_CGE` except for the version name.*")
shocks_notebook("SENS5", "*Sensitivity 5: long-run real interest rate 4.5%. Identical to `Main_3_Shocks` except for the version name. Note that the Hotelling rule uses the model's interest rate, so the Hotelling path is steeper/flatter accordingly.*", v="SENS5")

# SENS6: adjustment costs doubled (ordinary capital and abatement capital)
data_notebook("SENS6",
    "The notebook repeats ```Main_1_Data.ipynb``` for the sensitivity check with doubled adjustment costs. The parameters are changed in "
    "```SENS6_2_CGE```; the data step is repeated only to keep the version names consistent (the technology databases from the main version are reused).")
def mutate6(cells):
    i = find(cells, r"name = 'adjCostPar', priority = 'second'")
    edit(cells, i, "pd.Series(5, index = M.get('dur', m = nest.name)), name = 'adjCostPar'", "pd.Series(10, index = M.get('dur', m = nest.name)), name = 'adjCostPar'")
    cells.insert(i, md("*Sensitivity 6: adjustment-cost parameter for ordinary capital doubled (10 instead of 5):*"))
    j = find(cells, r"M\.stdEmissions\('M', partial = True\)")
    cells.insert(j + 1, md("*Sensitivity 6: adjustment-cost parameter for abatement capital doubled as well (the technology data set it to 0.5):*"))
    cells.insert(j + 2, code("M.db['adjCostParEOP'].vals = M.db('adjCostParEOP')*2 # change values in place (keeps the symbol's type and name)\n"
                             "M.db.mergeInternal() # push to the GAMS database now: the abatement calibration below reads it from there\n"
                             "M.db('adjCostParEOP').head()"))
cge_notebook("SENS6", "*Sensitivity 6: adjustment costs of ordinary capital and of abatement capital doubled. Since the baseline is not a steady state, the calibration changes as well, so the full chain is rerun.*", mutate=mutate6)
shocks_notebook("SENS6", "*Sensitivity 6: adjustment costs doubled. Identical to `Main_3_Shocks` except for the version name.*", v="SENS6")

# SENS7: net zero in 2060 (larger carbon budget)
shocks_notebook("SENS7",
    "*Sensitivity 7: net zero in 2060 instead of 2050. Loads the main calibrated instance; the linear reduction path, the carbon budget and the "
    "control years (2019-2059) follow from the target year. Results are exported under the name `GRH2M0_SENS7CGE`.*",
    targets="targets1 = pd.Series([0], index = pd.Index([2060], name = 't')) # net zero in 2060 (sensitivity 7)\n"
            "targetSymbols1 = mEmissions.targetsFromSYT(targets1, M.db('t'), M.db('qCO2agg').xs(t0))\n"
            "[M.db.__setitem__(k, v) for k,v in targetSymbols1.items()]; # replace, do not merge: the calibrated instance already holds the 2050 target sets from the data step, and merging would make target and pre-target years overlap (non-square model)\n"
            "[M.db.__setitem__(k, (M.db(k) * (1+M.db('g_LR'))**(t0-M.db(k).index.to_series()))) for k in ('qCO2_SYT','qCO2_LRP','qCO2_EB')];",
    rename=True)

# SENS8: Danish legislated path (70 % below 1990 in 2030, net zero 2050), single carbon budget
shocks_notebook("SENS8",
    "*Sensitivity 8: Denmark's legislated path, 70% below 1990 emissions in 2030 and net zero in 2050 (emissions in the model are measured relative to 1990, "
    "so the 2030 target is 0.3). The linear reduction path is piecewise linear through the interim target; the Hotelling and optimal scenarios face a single "
    "carbon budget over 2019-2050 equal to the cumulative emissions of that path (`mEmissions.singleBudget`), i.e. the budget is about 14% smaller than in the "
    "main analysis. Loads the main calibrated instance; results are exported under the name `GRH2M0_SENS8CGE`.*",
    targets="targets1 = pd.Series([0.3, 0], index = pd.Index([2030, 2050], name = 't')) # Danish legislated path (sensitivity 8)\n"
            "targetSymbols1 = mEmissions.targetsFromSYT(targets1, M.db('t'), M.db('qCO2agg').xs(t0))\n"
            "targetSymbols1 = mEmissions.singleBudget(targetSymbols1, M.db('t'), 2050) # one carbon budget over 2019-2050 instead of one per sub-period\n"
            "[M.db.__setitem__(k, v) for k,v in targetSymbols1.items()]; # replace, do not merge: the calibrated instance already holds the 2050 target sets from the data step, and merging would make target and pre-target years overlap (non-square model)\n"
            "[M.db.__setitem__(k, (M.db(k) * (1+M.db('g_LR'))**(t0-M.db(k).index.to_series()))) for k in ('qCO2_SYT','qCO2_LRP','qCO2_EB')];",
    rename=True, budgetHomotopy=True)
print("done")

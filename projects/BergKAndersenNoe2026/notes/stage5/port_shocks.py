"""Stage 5 (2026-12-07): port 3_Shocks.ipynb to the new experiments and relabel 'real GDP' as 'real gross output'
in the code that builds tables (the measure is gross output of production and investment sectors over the CPI).
Run once from the project folder: python notes/stage5/port_shocks.py"""
import json, os
PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); os.chdir(PROJ)
def relabel(s):
    return (s.replace('Change in real GDP (%)', 'Change in real gross output (%)').replace('Real GDP (%)', 'Real gross output (%)')
             .replace("'Real GDP'", "'Real gross output'"))

# 1. Labels
for f in ['py/paper_figures.py', 'py/robust_baseyear.py']:
    s = open(f, encoding = 'utf-8').read(); new = relabel(s)
    open(f, 'w', encoding = 'utf-8').write(new); print(f, 'relabelled' if new != s else 'unchanged')
for nb in ['5b_RobustMarkup.ipynb', '5c_RobustDataVersions.ipynb', '4_Plots.ipynb', '5_Robust.ipynb']:
    d = json.load(open(nb, encoding = 'utf-8')); k = 0
    for c in d['cells']:
        if c['cell_type'] != 'code': continue
        src = ''.join(c['source']) if isinstance(c['source'], list) else c['source']
        new = relabel(src)
        if new != src: k += 1; c['source'] = new.splitlines(keepends = True)
    if k: json.dump(d, open(nb, 'w', encoding = 'utf-8'), indent = 1, ensure_ascii = False)
    print(nb, k, 'code cells relabelled')

# 2. 3_Shocks
d = json.load(open('3_Shocks.ipynb', encoding = 'utf-8')); C = d['cells']
md = lambda s: {'cell_type': 'markdown', 'metadata': {}, 'source': s}
code = lambda s: {'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': s}
src = lambda c: ''.join(c['source']) if isinstance(c['source'], list) else c['source']
if 'on = \'product\'' in ''.join(src(c) for c in C):
    print('3_Shocks.ipynb already ported'); raise SystemExit
assert src(C[14]).startswith('## 1.') and src(C[33]).startswith('## X.'), 'unexpected layout of 3_Shocks.ipynb'
C[3]['source'] = (r"The notebook loads the calibrated model and runs through the experiments described in the paper, using the experiment definitions in `py/experiments.py` "
    r"(shared with the robustness checks). Plots and tables are compiled in the next stage." "\n\n"
    r"*December 2026:* (i) the recovered share of generated waste $\kappa\xi$ rises by 5 percentage points, one material at a time (the experiment for all materials is dropped); "
    r"(ii) the costly improvement is for metal, with the cost deducted from the firm's own result (`book = 'own'`, cost share `c` of the private gain); "
    r"(iii) the recycling mandate is a pure mandate: a target for the treatment firm's recycling rate, met by an endogenous subsidy or, without a subsidy, by a shadow value so that the cost passes into the treatment fee.")
mI = "pd.Index(['{}'], name = 'm')"
new = [md(r"## 1. Higher recovered share of generated waste in firms ($\kappa\xi$ + 5 points)"),
    md("### A. Metal:"), code(f"shocks['IRRmetal'] = experiments.runIRR(M, Rep, d0, m = {mI.format('Metal')}, Δ = .05, on = 'product')"),
    md("### B. Plastic:"), code(f"shocks['IRRplastic'] = experiments.runIRR(M, Rep, d0, m = {mI.format('Plastic')}, Δ = .05, on = 'product')"),
    md("### C. Paper:"), code(f"shocks['IRRpaper'] = experiments.runIRR(M, Rep, d0, m = {mI.format('Paper')}, Δ = .05, on = 'product')"),
    md("### D. Metal, costly improvement (cost share $c$ of the private gain, deducted from the firm's own result):"),
    code("for c in (0.5, 1.0, 1.5):\n    shocks[f'IRRmetal_c{c}'] = experiments.runIRR(M, Rep, d0, m = " + mI.format('Metal') + ", Δ = .05, on = 'product', c = c)"),
    C[21], C[22], C[23], C[24],
    md("## 4. Recycling mandate for textile\n\nThe treatment firm's recycling rate out of recyclable textile waste rises from roughly 26% to the target. The targets are stepped up with warm starts."),
    code("mT = " + mI.format('Textile') + "\nmandate = {}\nfor instr in ('subsidy', 'shadow'):\n    init = None\n    for target in (.31, .35, .40, .45, .50):\n"
         "        mandate[(instr, target)] = experiments.runRCMandate(M, Rep, d0, targetRate = target, m = mT, instrument = instr, init = init)\n"
         "        init = mandate[(instr, target)]['db']\n"
         "shocks['RCmandate'] = mandate[('subsidy', .50)] # mandate met by an endogenous subsidy\n"
         "shocks['RCmandateShadow'] = mandate[('shadow', .50)] # mandate without subsidy: the cost passes into the treatment fee\n"
         "shocks['RCmandatePath'] = pd.DataFrame({k: {'instrument (2030)': v['instr'].xs(2030, level = 't').iloc[0], 'ΔQv/Qv (%)': 100*v['ΔQvTot_QvTot'].xs(2030)} for k, v in mandate.items()}).T\n"
         "shocks['RCmandatePath']"),
    C[27], C[28], C[29], C[30], C[31],
    code("pd.DataFrame({k: {'ΔQv/Qv (%)': 100*v['ΔQvTot_QvTot'].xs(2030), 'ΔQr/Qr (%)': 100*v['ΔQrTot_QrTot'].xs(2030),\n"
         "                  'Rebound (virgin)': v['RbvTot'].xs(2030) if k.startswith('IRR') or k == 'RCEff' else np.nan,\n"
         "                  'Real gross output (%)': 100*(v['RealGDP']/d0['RealGDP']-1).xs(2030)} for k, v in shocks.items() if k not in ('Baseline', 'RCmandatePath')}).T.round(3)"),
    C[33], C[34]]
d['cells'] = C[:14] + new
json.dump(d, open('3_Shocks.ipynb', 'w', encoding = 'utf-8'), indent = 1, ensure_ascii = False); print('3_Shocks.ipynb ported')

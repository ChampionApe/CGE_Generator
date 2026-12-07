"""Stage 5 (2026-12-07): port the notebooks and scripts downstream of 3_Shocks to the new experiment keys.

New keys: IRRmetal, IRRplastic, IRRpaper (recovered share κξ + 5 points, one material at a time), IRRmetal_c0.5/1.0/1.5,
RCEff, taxVirgin, taxWasteGen, RCmandate (mandate met by a subsidy), RCmandateShadow, subsidyRecycledInputs.
IRRall (all materials at once) is dropped. Provisional numbering in tables: 1a metal, 1b plastic, 1c paper, 2 recycling
technology, 3 virgin tax, 4 waste tax, 5 mandate, 6 subsidy to recycled inputs.
Run once from the project folder: python notes/stage5/port_downstream.py"""
import json, os, re
PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); os.chdir(PROJ)
src = lambda c: ''.join(c['source']) if isinstance(c['source'], list) else c['source']
def setsrc(c, s):
    c['source'] = s.splitlines(keepends = True)
    if c['cell_type'] == 'code': c['outputs'] = []; c['execution_count'] = None
def load(nb): return json.load(open(nb, encoding = 'utf-8'))
def save(nb, d): json.dump(d, open(nb, 'w', encoding = 'utf-8'), indent = 1, ensure_ascii = False)
MAPEXP = "mapExp = {'1a': 'IRRmetal', '1b': 'IRRplastic', '1c': 'IRRpaper', 2: 'RCEff', 3: 'taxVirgin', 4: 'taxWasteGen', 5: 'RCMandate', 6: 'subsidyRecycledInputs'}"

# ---- 3_Shocks: keep the mandate path inside the mandate entry (every entry of `shocks` is then an experiment) ----
d = load('3_Shocks.ipynb'); k = 0
for c in d['cells']:
    s = src(c)
    if c['cell_type'] == 'code' and "shocks['RCmandatePath'] = " in s:
        s = s.replace("shocks['RCmandatePath'] = ", "shocks['RCmandate']['path'] = ").replace("shocks['RCmandatePath']", "shocks['RCmandate']['path']"); setsrc(c, s); k += 1
    elif c['cell_type'] == 'code' and "k not in ('Baseline', 'RCmandatePath')" in s:
        setsrc(c, s.replace("k not in ('Baseline', 'RCmandatePath')", "k != 'Baseline'")); k += 1
save('3_Shocks.ipynb', d); print('3_Shocks.ipynb', k, 'cells')

# ---- 5_Robust, 5b_RobustMarkup: experiment calls and numbering ----
def portCalls(s):
    out = []
    for l in s.splitlines(keepends = True):
        if 'experiments.runIRR(' in l and "['IRRall']" in l:
            l = re.sub(r"\['IRRall'\]", "['IRRpaper']", l)
            l = re.sub(r"Δ ?= ?\.05\)", "m = pd.Index(['Paper'], name = 'm'), Δ=.05, on = 'product')", l)
            l = re.sub(r"#.*$", "# Experiment 1c", l)
        elif 'experiments.runIRR(' in l and "on = 'product'" not in l:
            l = re.sub(r"Δ ?= ?\.05\)", "Δ=.05, on = 'product')", l)
        out.append(l)
    s = ''.join(out)
    s = re.sub(r"mapExp = \{1: 'IRRall'.*?\}", MAPEXP, s)
    return s
for nb in ['5_Robust.ipynb', '5b_RobustMarkup.ipynb']:
    d = load(nb); k = 0
    for c in d['cells']:
        if c['cell_type'] != 'code': continue
        s = src(c); new = portCalls(s)
        if new != s: setsrc(c, new); k += 1
    save(nb, d); print(nb, k, 'cells')
    left = [i for i, c in enumerate(d['cells']) if c['cell_type'] == 'code' and 'IRRall' in src(c)]
    if left: print('   IRRall still referenced in code cells', left)

# ---- 5c_RobustDataVersions ----
d = load('5c_RobustDataVersions.ipynb'); k = 0
for c in d['cells']:
    s = src(c)
    if c['cell_type'] == 'code' and "reboundExps = ('IRRall','IRRmetal','IRRplastic','RCEff','RCmandate')" in s:
        setsrc(c, s.replace("reboundExps = ('IRRall','IRRmetal','IRRplastic','RCEff','RCmandate')",
                            "reboundExps = ('IRRall','IRRmetal','IRRplastic','IRRpaper','IRRmetal_c0.5','IRRmetal_c1.0','IRRmetal_c1.5','RCEff')")); k += 1
save('5c_RobustDataVersions.ipynb', d); print('5c_RobustDataVersions.ipynb', k, 'cells')

# ---- 4_Plots ----
d = load('4_Plots.ipynb'); C = d['cells']; k = 0
for i, c in enumerate(C):
    s = src(c); new = s
    if c['cell_type'] == 'code':
        if s.startswith('shockNames = {'):
            new = ("shockNames = {'Baseline': 'Baseline',\n              'IRRmetal': 'Experiment 1a',\n              'IRRplastic': 'Experiment 1b',\n              'IRRpaper': 'Experiment 1c',\n"
                   "              'RCEff': 'Experiment 2',\n              'taxVirgin': 'Experiment 3', \n              'taxWasteGen': 'Experiment 4',\n              'RCmandate': 'Experiment 5',\n"
                   "              'subsidyRecycledInputs': 'Experiment 6'}")
        elif "shockId = 'IRRall'" in s:
            new = s.replace("shockId = 'IRRall'", "shockId = 'IRRmetal'")
        elif "di_all = shocks['IRRall']" in s:
            new = "di_metal = shocks['IRRmetal']\ndi_plastic = shocks['IRRplastic']\ndi_paper = shocks['IRRpaper']"
        elif 'Exp2_ReboundMetal.pdf' in s:
            new = ("%%capture\nlargeFont()\nfig, ax = plt.subplots(1,1, figsize = (10,6))\n"
                   "df = pd.Series({'Metal': di_metal['RbvTot'].xs(tPlot1), 'Plastic': di_plastic['RbvTot'].xs(tPlot1), 'Paper': di_paper['RbvTot'].xs(tPlot1)})\n"
                   "bars = ax.bar(df.index, df.values, width = .5, color = colors[:3])\nax.bar_label(bars, fmt = '%.2f', padding = 3)\nax.set_xlabel('');\nax.set_ylabel('Rebound rate');\n"
                   "ax.axhline(1, color = 'k', linewidth = 1.5)\nax.margins(y = .12)\nfig.tight_layout()\nfig.savefig(os.path.join(d['figs'],f\"Exp1_ReboundByMaterial.pdf\"),edgecolor='k')")
        elif 'Exp2_ReboundPlastic.pdf' in s:
            new = ("# Costly improvement for metal: change in virgin material use against the cost share\n"
                   "pd.Series({c: 100*shocks[k]['ΔQvTot_QvTot'].xs(tPlot1) for c, k in ((0, 'IRRmetal'), (.5, 'IRRmetal_c0.5'), (1, 'IRRmetal_c1.0'), (1.5, 'IRRmetal_c1.5'))}, name = 'ΔQv/Qv (%)').rename_axis('c')")
    else:
        new = (s.replace('## Experiment 1 - Improvement of internal recycling efficiency for all materials', '## Experiment 1a - Higher recovered share of generated waste, metal')
                .replace('**Short description:** The internal recycling efficiency is increased by 5 percentage points for all materials simultaneously.', '**Short description:** The share of generated metal waste that firms recover in-house rises by 5 percentage points.')
                .replace('## Experiment 2 -  Improvement of internal recycling efficiency for one material type', '## Experiments 1a-1c - Higher recovered share, one material at a time')
                .replace('**Short description:** The internal recycling efficiency is increased by 5 percentage points for one material type. This is done for plastics and metal separately.', '**Short description:** The share of generated waste that firms recover in-house rises by 5 percentage points for one material at a time: metal, plastic and paper.')
                .replace('Compare rebound effects of single material type vs. all:', 'Rebound rates by material:').replace('*For metal:*', '*By material:*').replace('*For plastic:*', '*Costly improvement, metal:*'))
    if new != s: setsrc(c, new) if c['cell_type'] == 'code' else c.__setitem__('source', new.splitlines(keepends = True)); k += 1
save('4_Plots.ipynb', d); print('4_Plots.ipynb', k, 'cells')
left = [i for i, c in enumerate(C) if c['cell_type'] == 'code' and re.search(r"IRRall|di_all", src(c))]
if left: print('   IRRall still referenced in code cells', left)

# ---- py/paper_figures.py ----
f = 'py/paper_figures.py'; s = open(f, encoding = 'utf-8').read()
s = s.replace("	'Tech_IRRall': 'IRRall', 'Tech_RCEff': 'RCEff',", "	'Tech_IRRmetal': 'IRRmetal', 'Tech_IRRplastic': 'IRRplastic', 'Tech_IRRpaper': 'IRRpaper', 'Tech_RCEff': 'RCEff',")
s = s.replace("	'Policy_RCMandate': 'RCmandate', 'Policy_SubsidyRecyc': 'subsidyRecycledInputs',", "	'Policy_RCMandate': 'RCmandate', 'Policy_RCMandateShadow': 'RCmandateShadow', 'Policy_SubsidyRecyc': 'subsidyRecycledInputs',")
s = s.replace("	for name, key in (('1', 'IRRall'), ('2a', 'IRRmetal'), ('2b', 'IRRplastic'), ('3', 'RCEff')):",
              "	for name, key in (('1a metal', 'IRRmetal'), ('1b plastic', 'IRRplastic'), ('1c paper', 'IRRpaper'), ('metal, c = 0.5', 'IRRmetal_c0.5'),\n"
              "					  ('metal, c = 1', 'IRRmetal_c1.0'), ('metal, c = 1.5', 'IRRmetal_c1.5'), ('2', 'RCEff')):")
open(f, 'w', encoding = 'utf-8').write(s); print(f, 'IRRall left:', s.count('IRRall'))

# ---- py/robust_baseyear.py ----
f = 'py/robust_baseyear.py'; s = open(f, encoding = 'utf-8').read()
a = s.index("EXPS = {"); b = s.index("SECTORS = {")
s = s[:a] + ("EXPS = {'IRRmetal': '1a Recovered share, metal', 'IRRplastic': '1b Recovered share, plastic', 'IRRpaper': '1c Recovered share, paper',\n"
             "		'RCEff': '2 Recycling efficiency', 'taxVirgin': '3 Virgin material tax', 'taxWasteGen': '4 Waste tax',\n"
             "		'RCmandate': '5 Recycling mandate', 'subsidyRecycledInputs': '6 Recycled input subsidy'}\n"
             "REBOUND = ['IRRmetal', 'IRRpaper', 'RCEff'] # 1b (IRRplastic) is reported in the text: the expected effect is close to zero, so the rate is large\n") + s[b:]
s = s.replace("b, e = sh['Baseline']['db'], sh['IRRall']['db']", "b, e = sh['Baseline']['db'], sh['IRRmetal']['db']")
open(f, 'w', encoding = 'utf-8').write(s); print(f, 'IRRall left:', s.count('IRRall'))

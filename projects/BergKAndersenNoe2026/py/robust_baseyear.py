""" Robustness to the base year (appendix): the main version (base year 2019) against vRbstT (base year 2020).

    python py/robust_baseyear.py            # main version = vMain
    python py/robust_baseyear.py vOldIO     # main version read from another results file (e.g. the previous data release)

Writes, for the appendix on the base year:
    1_figures/Results_Nov26/Robust_BaseYear_Effects.pdf     (a) change in virgin use, (b) rebound rate, 2030
    1_figures/Results_Nov26/Robust_BaseYear_Mechanism.pdf   (a) export shares in the base year, (b) metal sector in exp. 1
    1_tables/tab_robust_baseyear.tex                       the appendix table (generated; \input in app_robust.tex)
    notes/stage4/robust_baseyear_effects.csv, robust_baseyear_structure.csv   every number used in the table and text
Run in the GAMS46 environment with PYTHONUTF8=1 (the results pickles hold model objects; no solve).
"""
import os, sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import figstyle as fs
from paper_figures import load_shocks, RESULTS_FIGS

T = 2030
VERSIONS = {'main': ('vMain', 2019, 'Base year 2019 (main)'), 'alt': ('vRbstT', 2020, 'Base year 2020')}
EXPS = {'IRRmetal': '1a Recovered share, metal', 'IRRplastic': '1b Recovered share, plastic', 'IRRpaper': '1c Recovered share, paper',
		'RCEff': '2 Recycling efficiency', 'taxVirgin': '3 Virgin material tax', 'taxWasteGen': '4 Waste tax',
		'RCmandate': '5 Recycling mandate', 'subsidyRecycledInputs': '6 Recycled input subsidy'}
REBOUND = ['IRRmetal', 'IRRpaper', 'RCEff'] # 1b (IRRplastic) is reported in the text: the expected effect is close to zero, so the rate is large
SECTORS = {'man_met': 'Metal products', 'man_rub_pla': 'Paper, rubber and plastic', 'man_tex': 'Textiles', 'man_oth': 'Other manufacturing'}
OUTDIR_NOTES = os.path.join(PROJ, 'notes', 'stage4')


def effects(sh):
	b = sh['Baseline']
	return pd.DataFrame({EXPS[k]: {'Virgin use (%)': 100*sh[k]['ΔQvTot_QvTot'].xs(T), 'Recycled use (%)': 100*sh[k]['ΔQrTot_QrTot'].xs(T),
								   'Rebound rate': sh[k]['RbvTot'].xs(T) if k in REBOUND + ['IRRplastic'] else np.nan,
								   'Real gross output (%)': 100*(sh[k]['RealGDP']/b['RealGDP']-1).xs(T)} for k in EXPS}).T

def baseYearStructure(dbname, t0):
	""" Output and export shares of the manufacturing sectors in the base-year data (data/<v><t0>_db). """
	from pyDatabases.gpyDB import GpyDB
	db = GpyDB(os.path.join(PROJ, 'data', dbname))
	vD = db('vD').xs(t0, level = 't'); n, s = vD.index.get_level_values('n'), vD.index.get_level_values('s')
	sp = list(db('s_p'))
	out = vD[n.isin(sp)].groupby(level = 'n').sum(); exp = vD[n.isin(sp) & (s == 'F')].groupby(level = 'n').sum()
	res = pd.DataFrame({'Export share of output (%)': 100*exp.reindex(out.index)/out, 'Share of total output (%)': 100*out/out.sum()})
	res.loc['Total'] = [100*exp.sum()/out.sum(), 100.0]
	return res

def metalResponse(sh):
	""" Change in output and exports of the material-intensive sectors in experiment 1, 2030 (%). """
	b, e = sh['Baseline']['db'], sh['IRRmetal']['db']
	g = lambda db, k: db(k).xs(T, level = 't')
	qS0, qS1, qD0, qD1 = g(b, 'qS'), g(e, 'qS'), g(b, 'qD'), g(e, 'qD')
	out = (100*(qS1.groupby(level = 'n').sum()/qS0.groupby(level = 'n').sum()-1))
	exp = (100*(qD1.xs('F', level = 's')/qD0.xs('F', level = 's')-1))
	return pd.DataFrame({'Output (%)': out.reindex(list(SECTORS)), 'Exports (%)': exp.reindex(list(SECTORS))})

def hbar_variants(ax, df, xlabel, labels, fmt = None):
	""" Horizontal bars, one group per row of df and one bar per column (= model version): the main version solid
		charcoal, the alternative open with a charcoal edge (the paper's convention for model variants). """
	cats = list(df.index); h, gap = 0.36, 0.06
	styles = ({'color': fs.TOTAL, 'edgecolor': fs.TOTAL}, {'color': 'white', 'edgecolor': fs.TOTAL, 'hatch': None})
	for j in range(df.shape[1]):
		off = (j - 0.5) * (h + gap); vals = df.iloc[:, j].values
		ax.barh([i + off for i in range(len(cats))], vals, height = h, linewidth = 0.8, label = labels[j], zorder = 2, **styles[j])
		if fmt:
			for i, v in enumerate(vals):
				ax.annotate(fmt(v), xy = (v, i + off), xytext = (3 if v >= 0 else -3, 0), textcoords = 'offset points',
							ha = 'left' if v >= 0 else 'right', va = 'center', fontsize = 7, color = fs.INK)
	ax.set_yticks(range(len(cats)), cats); ax.set_ylim(len(cats) - 0.45, -0.55)
	fs.reference(ax, x = 0); ax.xaxis.grid(True); ax.tick_params(axis = 'y', length = 0); ax.spines['left'].set_visible(False)
	lo, hi = min(0, np.nanmin(df.values)), max(0, np.nanmax(df.values)); span = hi - lo
	ax.set_xlim(lo - (0.22*span if lo < 0 else 0), hi + 0.15*span) # room for the value labels on both sides
	ax.set_xlabel(xlabel)

TABLE = os.path.join(PROJ, 'writing', 'Material_flows__recycling__and_the_macroeconomy', '1_tables', 'tab_robust_baseyear.tex')
COLS = list(EXPS)  # order of the experiment columns, as in the other robustness tables

def writeTable(e0, e1, lab0 = 'Base year 2019', lab1 = 'Base year 2020'):
	""" The appendix table, in the layout of the other robustness tables (generated; do not edit by hand). """
	f = lambda v: '--' if pd.isna(v) else f'{v:.2f}'
	def block(var, title):
		r0 = '& '.join(f(e0.loc[EXPS[k], var]) for k in COLS); r1 = '& '.join(f(e1.loc[EXPS[k], var]) for k in COLS)
		eol = '\\\\\n' # LaTeX row end: two backslashes and a newline
		return ('    \\multirow{2}{*}{\\parbox{2.5cm}{' + title + '}} & ' + lab0 + ' & ' + r0 + ' ' + eol
				+ '     & ' + lab1 + ' & ' + r1 + ' ' + eol + '    \\hline\n')
	head = r"""%% GENERATED by py/robust_baseyear.py from results/vMain_shocks and results/vRbstT_shocks -- do not edit by hand
\begin{table}
  \centering
  \begin{threeparttable}
  \caption{Robustness -- base year}
  \label{table:robust_baseyear}
  {\footnotesize
  \renewcommand{\arraystretch}{1.5}
    \begin{tabularx}{\textwidth}{|p{2.5cm}|p{2.5cm}|YYYYYYYY|}
    \hline
     & & \multicolumn{8}{c|}{\textbf{Experiment}} \\ \cline{3-10}
    \multicolumn{1}{|c|}{\textbf{Variable}} & \multicolumn{1}{c|}{\textbf{Scenario}\tnote{a}} & \ref{ex:results:technology:IRRall} & \ref{ex:results:technology:MetalVsPlastic}a\tnote{b} & \ref{ex:results:technology:MetalVsPlastic}b\tnote{c} & \ref{ex:results:technology:RCEff} & \ref{ex:results:policy:Vtax} & \ref{ex:results:policy:WasteTax} & \ref{ex:results:policy:RCMandate} & \ref{ex:results:policy:SubsidyRecyc} \\
    \hline
"""
	tail = r"""    \end{tabularx}
  }
  \begin{tablenotes}
  \footnotesize
  \item Note: Changes relative to the corresponding baseline in 2030. Both versions use the same material flow accounts, material prices and parameters.
  \item[a] ``Base year 2019'' is the main version: input-output data for 2019 and material flow accounts for 2020. ``Base year 2020'' calibrates the model to the input-output data for 2020, the year of the material flow accounts.
  \item[b] \Exref{ex:results:technology:MetalVsPlastic}a refers to the increase in internal recycling efficiency of metal only.
  \item[c] \Exref{ex:results:technology:MetalVsPlastic}b refers to the increase in internal recycling efficiency of plastic only.
  \end{tablenotes}
  \end{threeparttable}
\end{table}
"""
	body = (block('Virgin use (%)', r'Change in the virgin material throughput (\%)') + block('Recycled use (%)', r'Change in the recycled material throughput (\%)')
			+ block('Rebound rate', 'Rebound rate'))
	with open(TABLE, 'w', encoding = 'utf-8', newline = '\n') as fh:
		fh.write(head + body + tail)

def figLegend(fig, ax):
	""" One legend for the whole figure, centred above the panels. """
	h, l = ax.get_legend_handles_labels()
	fig.legend(h, l, loc = 'outside upper center', ncol = len(l))

def main(mainResults = 'vMain'):
	fs.setup()
	v0, t00, lab0 = VERSIONS['main']; v1, t01, lab1 = VERSIONS['alt']
	sh0 = load_shocks(os.path.join(PROJ, 'results', f'{mainResults}_shocks')); sh1 = load_shocks(os.path.join(PROJ, 'results', f'{v1}_shocks'))
	e0, e1 = effects(sh0), effects(sh1)
	eff = pd.concat({lab0: e0, lab1: e1}, axis = 1)
	for c in e0.columns:
		eff[('Change (%)', c)] = 100*(e1[c]/e0[c]-1)
	s0 = baseYearStructure(f'{mainResults if mainResults != "vMain" else v0}{t00}_db', t00); s1 = baseYearStructure(f'{v1}{t01}_db', t01)
	m0, m1 = metalResponse(sh0), metalResponse(sh1)
	struct = pd.concat({lab0: pd.concat([s0, m0.add_prefix('Exp. 1: ')], axis = 1), lab1: pd.concat([s1, m1.add_prefix('Exp. 1: ')], axis = 1)}, axis = 1)
	base = pd.DataFrame({lab0: {'Circular rate (%)': 100*sh0['Baseline']['CircularRateTot'].xs(T), 'Virgin use': sh0['Baseline']['QvTot'].xs(T)},
						 lab1: {'Circular rate (%)': 100*sh1['Baseline']['CircularRateTot'].xs(T), 'Virgin use': sh1['Baseline']['QvTot'].xs(T)}})
	os.makedirs(OUTDIR_NOTES, exist_ok = True)
	eff.to_csv(os.path.join(OUTDIR_NOTES, 'robust_baseyear_effects.csv')); struct.to_csv(os.path.join(OUTDIR_NOTES, 'robust_baseyear_structure.csv'))
	base.to_csv(os.path.join(OUTDIR_NOTES, 'robust_baseyear_baseline.csv'))
	writeTable(e0, e1)

	# Figure 1: effects
	fig, axes = plt.subplots(1, 2, figsize = (fs.FULL, 2.9), gridspec_kw = {'width_ratios': [1.35, 1]})
	hbar_variants(axes[0], pd.concat([e0['Virgin use (%)'], e1['Virgin use (%)']], axis = 1), r'Change in 2030 (\%)', (lab0, lab1), fmt = lambda v: f'{v:.2f}')
	rb = pd.concat([e0.loc[[EXPS[k] for k in REBOUND], 'Rebound rate'], e1.loc[[EXPS[k] for k in REBOUND], 'Rebound rate']], axis = 1)
	hbar_variants(axes[1], rb, 'Rebound rate in 2030', (lab0, lab1), fmt = lambda v: f'{v:.2f}')
	fs.reference(axes[1], x = 1)
	axes[0].set_title('(a) Virgin material use', loc = 'left', fontsize = 9); axes[1].set_title('(b) Rebound rate', loc = 'left', fontsize = 9)
	figLegend(fig, axes[0])
	fs.save(fig, os.path.join(RESULTS_FIGS, 'Robust_BaseYear_Effects.pdf'))

	# Figure 2: mechanism
	fig, axes = plt.subplots(1, 2, figsize = (fs.FULL, 2.4))
	ex = pd.concat([s0['Export share of output (%)'], s1['Export share of output (%)']], axis = 1).reindex(list(SECTORS) + ['Total'])
	ex.index = [SECTORS.get(i, 'All industries') for i in ex.index]
	hbar_variants(axes[0], ex, r'\% of output in the base year', (lab0, lab1), fmt = lambda v: f'{v:.1f}')
	mr = pd.DataFrame({lab0: [m0.loc['man_met', 'Output (%)'], m0.loc['man_met', 'Exports (%)']], lab1: [m1.loc['man_met', 'Output (%)'], m1.loc['man_met', 'Exports (%)']]},
					  index = ['Output', 'Exports'])
	hbar_variants(axes[1], mr, r'Change in 2030 (\%)', (lab0, lab1), fmt = lambda v: f'{v:.2f}')
	axes[0].set_title('(a) Exports', loc = 'left', fontsize = 9); axes[1].set_title('(b) Metal products in experiment 1', loc = 'left', fontsize = 9)
	figLegend(fig, axes[0])
	fs.save(fig, os.path.join(RESULTS_FIGS, 'Robust_BaseYear_Mechanism.pdf'))
	return eff, struct, base

if __name__ == '__main__':
	eff, struct, base = main(*(sys.argv[1:2] or ['vMain']))
	pd.set_option('display.width', 250)
	print(eff.round(3).to_string()); print(struct.round(3).to_string()); print(base.round(3).to_string())

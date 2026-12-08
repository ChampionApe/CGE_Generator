"""Draw every data figure in the paper in the style of figstyle.py (November 2026).

    python py/paper_figures.py              # all figures
    python py/paper_figures.py data tech    # only some groups: results, sigma, tech, data

Groups and sources:
    results  results/vMain_shocks (needs the model code to unpickle; run in the GAMS environment)
    sigma    notes/stage2/elasticity_sweep.csv and notes/stage3/virgin_supply.csv
    tech     the recycling function of section 3 (no data)
    data     the cached outputs of the paper's data scripts in writing/.../python (PricesByKN.xlsx,
             PricesByYear.xlsx, Prices.xlsx); redrawing does not rerun the scraping.
Figures are written into the paper folder: results and sigma to 1_figures/Results_Nov26/, the others to
1_figures/ under their existing names.
"""
import os
import sys
import pickle
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import figstyle as fs

PAPER = os.path.join(PROJ, 'writing', 'Material_flows__recycling__and_the_macroeconomy')
FIGS = os.path.join(PAPER, '1_figures')
RESULTS_FIGS = os.path.join(FIGS, 'Results_Nov26')
T = 2030


# ----------------------------------------------------------------------------------------------------------
# Results: material use by material group in 2030
# ----------------------------------------------------------------------------------------------------------
def load_shocks(path=os.path.join(PROJ, 'results', 'vMain_shocks')):
	cge_py = os.path.abspath(os.path.join(PROJ, '..', '..', 'py'))
	cwd = os.getcwd()
	os.chdir(cge_py)
	sys.path.insert(0, cge_py)
	try:
		import mCGE  # noqa: F401  (the pickle holds model objects)
		with open(path, 'rb') as f:
			return pickle.load(f)
	finally:
		os.chdir(cwd)


def composition(d, t=T):
	""" Percentage change in virgin, recycled and total use by material group, plus the aggregate. """
	df = pd.DataFrame({'Virgin': d['ΔQv_Qv'].xs(t, level='t'), 'Recycled': d['ΔQr_Qr'].xs(t, level='t'),
					   'Total': d['ΔQt_Qt'].xs(t, level='t')}).reindex(fs.MATERIALS) * 100
	df.loc[fs.AGGREGATE] = [100 * d[f'ΔQ{k}Tot_Q{k}Tot'].xs(t) for k in ('v', 'r', 't')]
	return df


RESULTS = {  # file name: key in the shocks dictionary
	'Tech_IRRmetal': 'IRRmetal', 'Tech_IRRplastic': 'IRRplastic', 'Tech_IRRpaper': 'IRRpaper', 'Tech_RCEff': 'RCEff',
	'Policy_Vtax': 'taxVirgin', 'Policy_WasteTax': 'taxWasteGen',
	'Policy_RCMandate': 'RCmandate', 'Policy_RCMandateShadow': 'RCmandateShadow', 'Policy_SubsidyRecyc': 'subsidyRecycledInputs',
}


def results_figures(shocks=None, outdir=RESULTS_FIGS):
	shocks = shocks if shocks is not None else load_shocks()
	os.makedirs(outdir, exist_ok=True)
	matched = os.path.join(PROJ, 'results', 'vMain_shocks_matched')  # the two taxes at the rates that lower virgin use by 1 % (notes/stage5/sec5_runs.py)
	if os.path.exists(matched):
		shocks = dict(shocks, **{k: v for k, v in load_shocks(matched).items() if k != 'rates'})
	for fname, key in RESULTS.items():
		fig, ax = plt.subplots(figsize=(fs.HALF, 2.6))
		fs.hbar_materials(ax, composition(shocks[key]))
		fs.legend_top(ax)
		fs.save(fig, os.path.join(outdir, f'{fname}.pdf'))


def results_table_tech(shocks=None):
	""" Aggregate effects of the technological experiments in 2030, for the table in section 5.1. """
	shocks = shocks if shocks is not None else load_shocks()
	b, rows = shocks['Baseline'], {}
	for name, key in (('1a metal', 'IRRmetal'), ('1b plastic', 'IRRplastic'), ('1c paper', 'IRRpaper'), ('metal, c = 0.5', 'IRRmetal_c0.5'),
					  ('metal, c = 1', 'IRRmetal_c1.0'), ('metal, c = 1.5', 'IRRmetal_c1.5'), ('2', 'RCEff')):
		d = shocks[key]
		rows[name] = {'Expected change in virgin use (kt)': 100 * d['Δexp'].groupby('t').sum().xs(T),
					  'Change in virgin use (kt)': 100 * (d['QvTot'] - b['QvTot']).xs(T),
					  'Change in virgin use (%)': 100 * d['ΔQvTot_QvTot'].xs(T),
					  'Change in recycled use (%)': 100 * d['ΔQrTot_QrTot'].xs(T),
					  'Rebound rate': d['RbvTot'].xs(T),
					  'Change in real gross output (%)': 100 * (d['RealGDP'] / b['RealGDP'] - 1).xs(T)}
	return pd.DataFrame(rows).T


# ----------------------------------------------------------------------------------------------------------
# Elasticity sweep (section 5.3)
# ----------------------------------------------------------------------------------------------------------
def sigma_figures(sigmadir=os.path.join(PROJ, 'notes', 'stage2'), psidir=os.path.join(PROJ, 'notes', 'stage3'), outdir=RESULTS_FIGS,
				  sigmas=(0.64, 0.1, 1.5), psis=(0.0, 1.0, 2.0)):
	""" Change in virgin material use against the cost share c of section 5.2, for alternative elasticities of
		substitution (sigma_z and sigma_zym jointly) and of virgin material supply (psi). Both panels share the
		vertical axis: the lines differ in slope and cross zero at the same cost share. """
	os.makedirs(outdir, exist_ok=True)
	sweep = pd.read_csv(os.path.join(sigmadir, 'elasticity_sweep.csv'))
	sweep = sweep[sweep.nest == 'both'].rename(columns={'sigma': 'value'})
	supply = pd.read_csv(os.path.join(psidir, 'virgin_supply.csv')).rename(columns={'psi': 'value'})
	lines = fs.VARIANT_LINES + ({'color': fs.TOTAL, 'linestyle': (0, (1, 1.5))},)
	markers = fs.VARIANT_MARKERS + ({'marker': 's', 'markerfacecolor': fs.TOTAL},)
	panels = (('Cost_Sigma', sweep, sigmas, r'$\sigma={:g}$'), ('Cost_Psi', supply, psis, r'$\psi={:g}$'))
	sel = pd.concat([df[df.value.isin(vals)].dQvTot_pct for _, df, vals, _ in panels])
	ylim = (sel.min() - 0.15, sel.max() + 0.15)
	for fname, df, vals, label in panels:
		fig, ax = plt.subplots(figsize=(fs.HALF, 2.4))
		for i, v in enumerate(vals):
			g = df[np.isclose(df.value, v)].sort_values('c')
			ax.plot(g.c, g.dQvTot_pct, label=label.format(v), zorder=3, **lines[i], **markers[i])
		fs.reference(ax, y=0)
		fs.calibrated(ax, 1, label='Break-even')
		ax.yaxis.grid(True)
		ax.set_ylim(*ylim)
		ax.set_xticks([0, 0.5, 1, 1.5])
		ax.set_xlabel(r'Cost share, $c$')
		ax.set_ylabel(r'Change in virgin material use (\%)')
		fs.legend_top(ax, handlelength=2.2)
		fs.save(fig, os.path.join(outdir, f'{fname}.pdf'))


# ----------------------------------------------------------------------------------------------------------
# Robustness (section 5.3): what moves the results
# ----------------------------------------------------------------------------------------------------------
# Rebound rate of the metal experiment under assumptions that leave it nearly unchanged: (low, high). From the
# robustness tables of 5_Robust, 5b_RobustMarkup and results/vRbstT_shocks (RESEARCH_LOG 2026-12-07, cont. 3).
MINOR = (('Virgin against recycled', 1.07, 1.12), ('Across material groups', 1.09, 1.12), ('Domestic against foreign', 1.10, 1.10),
		 ('Markups', 1.09, 1.10), ('Base year', 1.10, 1.10))

def robust_rows(rundir=os.path.join(PROJ, 'notes', 'stage5')):
	""" Rows of the range plot: (label, low, high, note at the low end, note at the high end). """
	cost = pd.read_csv(os.path.join(rundir, 'sec5_cost.csv')); sig = pd.read_csv(os.path.join(rundir, 'sec5_sigma.csv'))
	psi = pd.read_csv(os.path.join(rundir, 'sec5_psi.csv')); pol = pd.read_csv(os.path.join(rundir, 'sec5_other.csv'), index_col=0)
	main = cost[cost.version == 'vMain'].set_index('c').Rb; tied = cost[cost.version == 'vTiedExt'].set_index('c').Rb
	s0 = lambda nest: sig[(sig.nest == nest) & (sig.c == 0)].set_index('sigma').Rb
	p0 = psi[psi.c == 0].set_index('psi').Rb
	base = main[0.0]
	rows = [('Cost of the improvement', main[1.5], base, '$c=1.5$', '$c=0$'),
			('Materials against services', s0('RxE').iloc[0], s0('RxE').iloc[-1], rf'$\sigma={s0("RxE").index[0]:g}$', rf'$\sigma={s0("RxE").index[-1]:g}$'),
			('Supply of virgin materials', p0.iloc[-1], base, rf'$\psi={p0.index[-1]:g}$', r'$\psi=0$'),
			('General waste service', base, tied[0.0], 'unrelated', 'tied'),
			('Waste intensities', pol.loc['vRbstB', 'Rb'], base, 'uniform', 'by input')]
	return base, rows, s0('KELM')

def robust_figures(rundir=os.path.join(PROJ, 'notes', 'stage5'), outdir=RESULTS_FIGS):
	""" (a) Range of the rebound rate of the metal experiment by assumption; (b) virgin material use against the cost
		share under the assumptions that move it most. """
	os.makedirs(outdir, exist_ok=True)
	base, rows, kelm = robust_rows(rundir)
	minor = list(MINOR) + [('Materials against other factors', kelm.min(), kelm.max())]
	fig, ax = plt.subplots(figsize=(0.57 * fs.TEXTWIDTH, 3.0))
	y = 0
	for label, lo, hi, nlo, nhi in rows:
		ax.plot([lo, hi], [y, y], color=fs.VIRGIN, linewidth=3.2, solid_capstyle='butt', zorder=2)
		ax.annotate(nlo, xy=(min(lo, hi), y), xytext=(-4, 0), textcoords='offset points', ha='right', va='center', fontsize=7, color=fs.MUTED)
		ax.annotate(nhi, xy=(max(lo, hi), y), xytext=(6, 0), textcoords='offset points', ha='left', va='center', fontsize=7, color=fs.MUTED)
		y += 1
	y += 0.3; ysep = y - 0.65
	for label, lo, hi in minor:
		ax.plot([lo, hi], [y, y], color=fs.MUTED, linewidth=3.2, solid_capstyle='butt', zorder=2)
		y += 0.8
	labels = [r[0] for r in rows] + [r[0] for r in minor]
	ypos = list(range(len(rows))) + [len(rows) + 0.3 + 0.8 * i for i in range(len(minor))]
	ax.set_yticks(ypos, labels)
	[t.set_color(fs.MUTED) for t in ax.get_yticklabels()[len(rows):]]
	ax.axhline(ysep, color=fs.GRID, linewidth=0.6, zorder=1)
	ax.plot([base] * len(ypos), ypos, linestyle='none', marker='o', markersize=3.2, markerfacecolor='white', markeredgecolor=fs.INK, markeredgewidth=0.8, zorder=4)
	fs.reference(ax, x=1)
	ax.set_ylim(y - 0.3, -0.75)
	ax.xaxis.grid(True); ax.tick_params(axis='y', length=0); ax.spines['left'].set_visible(False)
	ax.set_xlim(0.5, 1.95); ax.set_xticks([0.75, 1.0, 1.25, 1.5, 1.75])
	ax.set_xlabel('Rebound rate')
	fs.save(fig, os.path.join(outdir, 'Robust_Range.pdf'))

	cost = pd.read_csv(os.path.join(rundir, 'sec5_cost.csv')); sig = pd.read_csv(os.path.join(rundir, 'sec5_sigma.csv'))
	fig, ax = plt.subplots(figsize=(0.42 * fs.TEXTWIDTH, 3.0))
	g = cost[cost.version == 'vMain'].sort_values('c')
	ax.plot(g.c, g.dQv_pct, label='Baseline', zorder=4, color=fs.INK, marker='o', markerfacecolor=fs.INK)
	g = cost[cost.version == 'vTiedExt'].sort_values('c')
	ax.plot(g.c, g.dQv_pct, label='Tied waste service', zorder=3, color=fs.VIRGIN, linestyle=(0, (4, 2)), marker='o', markerfacecolor='white', markeredgewidth=0.9)
	r = sig[sig.nest == 'RxE']
	for i, σ in enumerate(sorted(r.sigma.unique())):
		g = r[r.sigma == σ].sort_values('c')
		ax.plot(g.c, g.dQv_pct, label=rf'$\sigma={σ:g}$', zorder=2, color=fs.MUTED, linewidth=1.0, linestyle=((0, (1, 1.5)), '-')[i], marker=None)
	fs.reference(ax, y=0)
	ax.yaxis.grid(True)
	ax.set_xticks([0, 0.5, 1, 1.5])
	ax.set_xlabel(r'Cost share, $c$'); ax.set_ylabel(r'Change in virgin material use (\%)')
	ax.legend(loc='upper right', handlelength=2.2, fontsize=7.5)
	fs.save(fig, os.path.join(outdir, 'Robust_Cost.pdf'))


# ----------------------------------------------------------------------------------------------------------
# Recycling technology (section 3.3.2)
# ----------------------------------------------------------------------------------------------------------
def tech_figures(outdir=FIGS):
	r = np.linspace(0, 1, 501)

	def F(r, al=0.0, au=1.0, b=2.0):  # average recycling intensity A/R
		return al + (au - al) * (1 - r ** b / (1 + b))

	def G(r, al=0.0, au=1.0, b=2.0):  # marginal recycling intensity dA/dR
		return al + (au - al) * (1 - r ** b)

	variants = {
		'TechFuncOfAlpha': [(r'$\underline{\alpha}=0$, $\overline{\alpha}=1$', dict(al=0, au=1)),
							(r'$\underline{\alpha}=0.25$, $\overline{\alpha}=0.75$', dict(al=0.25, au=0.75))],
		'TechFuncOfBeta': [(r'$\beta=2$', dict(b=2)), (r'$\beta=0.5$', dict(b=0.5))],
	}
	for fname, vs in variants.items():  # one half-width panel each: the marginal yield against the recycling rate
		fig, ax = plt.subplots(figsize=(fs.HALF, 2.25))
		for i, (label, kw) in enumerate(vs):
			ax.plot(r, G(r, **kw), label=label, **fs.VARIANT_LINES[i])
		ax.set_ylim(0, 1.05)
		ax.set_xlim(0, 1)
		ax.yaxis.grid(True)
		ax.set_xlabel(r'$r$')
		ax.set_ylabel(r'$\partial A/\partial R$')
		fs.legend_top(ax, handlelength=2.2)
		fs.save(fig, os.path.join(outdir, f'{fname}.pdf'))


# ----------------------------------------------------------------------------------------------------------
# Material prices from trade statistics (section 4.2 and appendix D.5)
# ----------------------------------------------------------------------------------------------------------
def model_price(ax, values):
	""" Dotted charcoal line at the price the model uses (the weighted mean of the base year), labelled once. """
	for i, v in enumerate(values):
		ax.axhline(v, color=fs.TOTAL, linewidth=0.7, linestyle=(0, (1, 1.5)), zorder=2, label='Model price' if i == 0 else None)


def data_figures(datadir=os.path.join(PAPER, 'python'), outdir=FIGS):
	means = pd.read_excel(os.path.join(datadir, 'Prices.xlsx'), sheet_name='p (DKK per kg)', index_col=0)
	sources = (('Virgin', 'V', fs.VIRGIN), ('Recycled', 'R', fs.RECYCLED))
	for m in fs.MATERIALS:
		# (a) distribution of commodity prices over cumulative mass share, highest price first
		fig, ax = plt.subplots(figsize=(fs.HALF, 2.3))
		for name, k, color in sources:
			kn = pd.read_excel(os.path.join(datadir, 'PricesByKN.xlsx'), sheet_name=f'{m} {k}', index_col=0)
			first = kn.iloc[[0]].assign(CDF=0.0)  # start the step function at zero
			df = pd.concat([first, kn])
			ax.step(df['CDF'], df['p'], where='pre', color=color, label=name, zorder=3)
		model_price(ax, [means.loc[k, m] for _, k, _ in sources])
		ax.set_yscale('log')
		ax.set_xlim(0, 1)
		ax.yaxis.grid(True, which='major')
		ax.set_xlabel('Cumulative mass share')
		ax.set_ylabel(f'{m} price (DKK/kg)')
		fs.legend_top(ax)
		fs.save(fig, os.path.join(outdir, f'CDF_{m}.pdf'))

		# (b) weighted mean price by year, against the price used in the model (the base_year value)
		years = pd.read_excel(os.path.join(datadir, 'PricesByYear.xlsx'), sheet_name=m, index_col=0)
		years.index = years.index.astype(int)
		fig, ax = plt.subplots(figsize=(fs.HALF, 2.3))
		for name, k, color in sources:
			s = years[f'{name} {m}']
			ax.plot(s.index, s.values, color=color, marker='o', label=name, zorder=3)
		model_price(ax, [means.loc[k, m] for _, k, _ in sources])
		ax.set_ylim(bottom=0)
		ax.set_xticks(years.index[::2])
		ax.yaxis.grid(True)
		ax.set_ylabel(f'{m} price (DKK/kg)')
		fs.legend_top(ax)
		fs.save(fig, os.path.join(outdir, f'Price_{m}.pdf'))


if __name__ == '__main__':
	groups = sys.argv[1:] or ['results', 'sigma', 'tech', 'data']
	fs.setup(usetex=True)
	if 'results' in groups:
		shocks = load_shocks()
		results_figures(shocks)
		print(results_table_tech(shocks).round(3).to_string())
	if 'sigma' in groups:
		sigma_figures()
	if 'robust' in groups:
		robust_figures()
	if 'tech' in groups:
		tech_figures()
	if 'data' in groups:
		data_figures()
	print('figures written for:', ', '.join(groups))

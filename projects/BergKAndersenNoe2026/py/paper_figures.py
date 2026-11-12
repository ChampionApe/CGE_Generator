"""Draw every data figure in the paper in the style of figstyle.py (November 2026).

    python py/paper_figures.py              # all figures
    python py/paper_figures.py data tech    # only some groups: results, sigma, tech, data

Groups and sources:
    results  results/vMain_shocks (needs the model code to unpickle; run in the GAMS environment)
    sigma    notes/stage2/elasticity_sweep.csv and elasticity_cstar.csv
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
	'Tech_IRRall': 'IRRall', 'Tech_RCEff': 'RCEff',
	'Policy_Vtax': 'taxVirgin', 'Policy_WasteTax': 'taxWasteGen',
	'Policy_RCMandate': 'RCmandate', 'Policy_SubsidyRecyc': 'subsidyRecycledInputs',
}


def results_figures(shocks=None, outdir=RESULTS_FIGS):
	shocks = shocks if shocks is not None else load_shocks()
	os.makedirs(outdir, exist_ok=True)
	for fname, key in RESULTS.items():
		fig, ax = plt.subplots(figsize=(fs.HALF, 2.6))
		fs.hbar_materials(ax, composition(shocks[key]))
		fs.legend_top(ax)
		fs.save(fig, os.path.join(outdir, f'{fname}.pdf'))


def results_table_tech(shocks=None):
	""" Aggregate effects of the technological experiments in 2030, for the table in section 5.1. """
	shocks = shocks if shocks is not None else load_shocks()
	b, rows = shocks['Baseline'], {}
	for name, key in (('1', 'IRRall'), ('2a', 'IRRmetal'), ('2b', 'IRRplastic'), ('3', 'RCEff')):
		d = shocks[key]
		rows[name] = {'Expected change in virgin use (kt)': 100 * d['Δexp'].groupby('t').sum().xs(T),
					  'Change in virgin use (kt)': 100 * (d['QvTot'] - b['QvTot']).xs(T),
					  'Change in virgin use (%)': 100 * d['ΔQvTot_QvTot'].xs(T),
					  'Change in recycled use (%)': 100 * d['ΔQrTot_QrTot'].xs(T),
					  'Rebound rate': d['RbvTot'].xs(T),
					  'Change in real GDP (%)': 100 * (d['RealGDP'] / b['RealGDP'] - 1).xs(T)}
	return pd.DataFrame(rows).T


# ----------------------------------------------------------------------------------------------------------
# Elasticity sweep (section 5.3)
# ----------------------------------------------------------------------------------------------------------
def sigma_figures(csvdir=os.path.join(PROJ, 'notes', 'stage2'), outdir=RESULTS_FIGS, sigma0=0.64):
	os.makedirs(outdir, exist_ok=True)
	sweep = pd.read_csv(os.path.join(csvdir, 'elasticity_sweep.csv'))
	cstar = pd.read_csv(os.path.join(csvdir, 'elasticity_cstar.csv'))
	labels = {'KELM': r'$\sigma_z$ only', 'both': r'$\sigma_z$ and $\sigma_{zym}$'}
	panels = (('Sigma_Rebound', sweep[sweep.c == 0], 'Rb_value', 'Rebound rate'),
			  ('Sigma_Cstar', cstar, 'c_star', r'Cost share ending backfire, $c^*$'))
	for fname, df, col, ylabel in panels:
		fig, ax = plt.subplots(figsize=(fs.HALF, 2.4))
		for i, nest in enumerate(('KELM', 'both')):
			g = df[df.nest == nest].sort_values('sigma')
			ax.plot(g.sigma, g[col], label=labels[nest], zorder=3, **fs.VARIANT_LINES[i], **fs.VARIANT_MARKERS[i])
		fs.reference(ax, y=1)
		fs.calibrated(ax, sigma0)
		ax.yaxis.grid(True)
		ax.set_xlabel(r'Elasticity of substitution, $\sigma$')
		ax.set_ylabel(ylabel)
		fs.legend_top(ax, handlelength=2.2)
		fs.save(fig, os.path.join(outdir, f'{fname}.pdf'))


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
	for fname, vs in variants.items():
		fig, axes = plt.subplots(1, 2, figsize=(fs.FULL, 2.25))
		for i, (label, kw) in enumerate(vs):
			axes[0].plot(r, F(r, **kw), label=label, **fs.VARIANT_LINES[i])
			axes[1].plot(r, G(r, **kw), **fs.VARIANT_LINES[i])
		for ax, ylabel in zip(axes, (r'$A/R$', r'$\partial A/\partial R$')):
			ax.set_ylim(0, 1.05)
			ax.set_xlim(0, 1)
			ax.yaxis.grid(True)
			ax.set_xlabel(r'$r$')
			ax.set_ylabel(ylabel)
		fs.legend_top(axes[0], handlelength=2.2)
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
	if 'tech' in groups:
		tech_figures()
	if 'data' in groups:
		data_figures()
	print('figures written for:', ', '.join(groups))

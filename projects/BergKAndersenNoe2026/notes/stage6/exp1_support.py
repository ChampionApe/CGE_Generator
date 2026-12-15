"""Supporting figure and tables for experiment 1 (section 5.1), drafts kept out of the paper folder. No model solve:
reads sector_shares.csv (sector_shares.py), plastic_rebound_*.csv (plastic_rebound.py) and baseline_materials.csv.
  -> fig_scrap_vs_virgin.pdf/.png, tab_exp1_sectors.tex, tab_exp1_response.tex, tab_materials_trade.tex
  python notes/stage6/exp1_support.py"""
import os, sys, pandas as pd, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(PROJ, 'py'))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, figstyle as fs
SECTORS = {'man_met': 'Metal manufacturing', 'man_rub_pla': 'Rubber and plastic manuf.', 'man_tex': 'Textile manufacturing', 'man_oth': 'Other manufacturing',
           'constr': 'Construction', 'Energy': 'Energy', 'sale': 'Trade', 'other': 'Other production', 'pub': 'Public services', 'I_K': 'Investment'}
MATS = ['Metal', 'Plastic', 'Paper']
sh = pd.read_csv(os.path.join(HERE, 'sector_shares.csv')).set_index(['s', 'm'])
dv = pd.read_csv(os.path.join(HERE, 'plastic_rebound_bySector.csv')).rename(columns = {'Unnamed: 0': 'm'}).set_index(['s', 'm'])
summ = pd.read_csv(os.path.join(HERE, 'plastic_rebound_summary.csv'), index_col = 0)
base = pd.read_csv(os.path.join(HERE, 'baseline_materials.csv'), index_col = 0)

# Figure: share of virgin use and of the additional scrap by sector
fs.setup()
fig, axes = plt.subplots(1, 3, figsize = (fs.FULL, 2.9), sharey = True)
y = np.arange(len(SECTORS)); h = 0.36
for ax, m in zip(axes, MATS):
    d = sh.xs(m, level = 'm').reindex(SECTORS.keys()).fillna(0)
    ax.barh(y - h/2, d['V_share'], height = h, color = fs.VIRGIN, label = 'Virgin material use', linewidth = 0, zorder = 2)
    ax.barh(y + h/2, d['extraScrap_share'], height = h, color = fs.RECYCLED, label = 'Additional internal recycling', linewidth = 0, zorder = 2)
    ax.set_title(m, fontsize = 9, loc = 'left'); ax.set_xlim(0, 100); ax.set_xticks([0, 25, 50, 75, 100]); ax.xaxis.grid(True)
    ax.set_xlabel(r'Share of total (\%)'); ax.tick_params(axis = 'y', length = 0); ax.spines['left'].set_visible(False)
axes[0].set_yticks(y, list(SECTORS.values())); axes[0].set_ylim(len(SECTORS) - 0.45, -0.55)
hd, lb = axes[0].get_legend_handles_labels()
fig.legend(hd, lb, loc = 'outside upper left', ncol = 2)
fig.savefig(os.path.join(HERE, 'fig_scrap_vs_virgin.pdf')); fig.savefig(os.path.join(HERE, 'fig_scrap_vs_virgin.png'), dpi = 400); plt.close(fig)

f0 = lambda v: f'{v:.0f}'
def sgn(v, n = 2): return (f'{v:.{n}f}' if abs(v) >= .5 * 10**-n else f'{0:.{n}f}').replace('-', '$-$') if v <= 0 or abs(v) < .5 * 10**-n else f'{v:.{n}f}'
W = lambda name, tex: open(os.path.join(HERE, name), 'w', encoding = 'utf-8', newline = '\n').write(tex)
HEAD = '%% DRAFT from notes/stage6/exp1_support.py -- not part of the paper yet\n'

# Table: sectors
rows = []
for s, lab in SECTORS.items():
    c = [lab]
    for m in MATS:
        c += [f0(sh.loc[(s, m), 'extraScrap_share']), f0(sh.loc[(s, m), 'V_share']), sgn(dv.loc[(s, m), f'dQv_{m}'])]
    rows.append(' & '.join(c) + r' \\')
tot = ['Total (kt)']
for m in MATS:
    x = sh.xs(m, level = 'm'); tot += [f"{x['extraScrap'].sum():.1f}", f"{x['V'].sum():,.0f}".replace(',', r'\,'), sgn(float(summ.loc['dQv_own', m]))]
W('tab_exp1_sectors.tex', HEAD + r"""\begin{table}
  \centering
  \begin{threeparttable}
    \caption{Where scrap arises and where virgin material is used, experiment 1, 2030}
    \label{t:results:sectors}
    \footnotesize
    \begin{tabular}{l rrr rrr rrr}
    \toprule
    & \multicolumn{3}{c}{Metal (1a)} & \multicolumn{3}{c}{Plastic (1b)} & \multicolumn{3}{c}{Paper (1c)} \\
    \cmidrule(lr){2-4} \cmidrule(lr){5-7} \cmidrule(lr){8-10}
    Sector & Scrap & Virgin & $\Delta$ & Scrap & Virgin & $\Delta$ & Scrap & Virgin & $\Delta$ \\
    \midrule
    """ + '\n    '.join(rows) + '\n    \\addlinespace\n    ' + ' & '.join(tot) + r""" \\
    \bottomrule
    \end{tabular}
    \caption*{
      \footnotesize
      Note: Scrap is the sector's share (\%) of the additional internally recycled material in the experiment, Virgin its share (\%) of the baseline use of the virgin material, and $\Delta$ the change in its use of the virgin material (kt). Households and the solid waste management sector are left out.
    }
  \end{threeparttable}
\end{table}
""")

# Table: response per material
r = []
for m in MATS:
    top = summ.loc['top_sector', m]
    r.append(' & '.join([m, SECTORS[top], f0(100 * float(summ.loc['top_share_of_shock', m])), f0(100 * float(summ.loc['top_share_of_virgin_use', m])),
                         f0(100 * float(summ.loc['share_used_home', m])), sgn(float(summ.loc['dpR_pct', m]), 1), sgn(float(summ.loc['dQv_per_extra_t', m])),
                         f"{float(summ.loc['Rb', m]):.2f}"]) + r' \\')
W('tab_exp1_response.tex', HEAD + r"""\begin{table}
  \centering
  \begin{threeparttable}
    \caption{What drives the rebound rate of improved internal recycling, 2030}
    \label{t:results:response}
    \footnotesize
    \begin{tabular}{ll rr rr rr}
    \toprule
    & & \multicolumn{2}{c}{Share of main sector (\%)} & \multicolumn{2}{c}{Additional recycled material} & Virgin use per & Rebound \\
    \cmidrule(lr){3-4} \cmidrule(lr){5-6}
    Material & Main sector & Scrap & Virgin use & Used at home (\%) & Price (\%) & extra tonne (t) & rate \\
    \midrule
    """ + '\n    '.join(r) + r"""
    \bottomrule
    \end{tabular}
    \caption*{
      \footnotesize
      Note: The main sector is the one where most of the additional internally recycled material arises. Used at home is the change in domestic use of the recycled material relative to the additional amount recycled internally, and Price the change in the price of the domestic recycled material. Virgin use per extra tonne is the change in virgin use of all material groups per additional tonne recycled internally.
    }
  \end{threeparttable}
\end{table}
""")

# Table: material use with trade in recycled materials (base year)
t = []
for m in fs.MATERIALS:
    b = base.loc[m]
    t.append(' & '.join([m, f"{b.use_kt:,.0f}".replace(',', r'\,'), f'{100*b.virgin:.1f}', f'{100*b.recycled:.1f}', f"{b.supplyRD_kt:,.0f}".replace(',', r'\,'),
                         f'{100*b.int_share_of_supply:.0f}', f'{100*max(b.exported_share, 0):.0f}', f'{100*b.rec_foreign:.0f}']) + r' \\')
W('tab_materials_trade.tex', HEAD + r"""\begin{table}
  \centering
  \begin{threeparttable}
    \caption{Supply of and trade in recycled materials in the base year, 2019}
    \label{t:calibration:trade}
    \footnotesize
    \begin{tabular}{l r rr r rr r}
    \toprule
    & & \multicolumn{2}{c}{Share of use (\%)} & \multicolumn{3}{c}{Domestic supply of recycled material} & Imported share of \\
    \cmidrule(lr){3-4} \cmidrule(lr){5-7}
    Material & Use (kt) & Virgin & Recycled & kt & Internal (\%) & Exported (\%) & recycled use (\%) \\
    \midrule
    """ + '\n    '.join(t) + r"""
    \bottomrule
    \end{tabular}
    \caption*{
      \footnotesize
      Note: Domestic supply is recycled material from internal recycling and from the solid waste management sector. Internal is the share of this supply that comes from internal recycling, and Exported the share that is exported.
    }
  \end{threeparttable}
\end{table}
""")
for f in ('tab_exp1_sectors.tex', 'tab_exp1_response.tex', 'tab_materials_trade.tex'): print(open(os.path.join(HERE, f), encoding = 'utf-8').read())

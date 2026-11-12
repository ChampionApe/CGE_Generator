""" Regenerate Figures 5.1-5.4 from stored solutions, with the optimal-policy scenario read from
    results/<model>_EB_OPT_<suffix>. Figures 51-53 mirror Main_4A_Plots; Figure 54 (optimal paths in every
    sensitivity analysis, grouped in rows) replaces the old Figures 54-55 from Main_5_SENS.
    Usage (GAMS46 env, cwd = CGE_Generator/py): python make_figures.py <suffix|none> [outdir]
    Default outdir = results/. Pass 'none' as suffix to reproduce the figures from the original EB_OPT solutions. """
import os, sys
sys.path.insert(0, os.getcwd())
from auxfuncs import *
from pyDatabases.gpyDB import GpyDB
import mCGE, mOther, mEmissions
import pandas as pd, numpy as np
import matplotlib as mpl, matplotlib.pyplot as plt, seaborn
plt.style.use('seaborn-v0_8-whitegrid'); mpl.style.use('seaborn-v0_8')
plt.rcParams['font.family'] = 'DejaVu Serif'; plt.rcParams['mathtext.fontset'] = 'cm'
def mult_graphs():
    for k, v in (('font', 16), ('axes', None), ('xtick', 16), ('ytick', 16), ('legend', 16)):
        pass
    plt.rc('font', size=16); plt.rc('axes', titlesize=22); plt.rc('axes', labelsize=19)
    plt.rc('xtick', labelsize=16); plt.rc('ytick', labelsize=16); plt.rc('legend', fontsize=16); plt.rc('figure', titlesize=22)

d = r"C:/Users/sxj477/Documents/GitHub/CGE_Generator/projects/BergSorensen2025_NCP"
suffix = sys.argv[1] if len(sys.argv) > 1 else "Uhat"
outdir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(d, "results")
optKey = "EB_OPT" if suffix.lower() == "none" else f"EB_OPT_{suffix}"
t0 = 2019
nameMain = "GRH2M0_CDCGE"; sensName = "GRH2M0"
M = mCGE.NCP_CGE.load(os.path.join(d, "results", nameMain))
scale = M.db._scale
tPlot = M.db('t')[0:42]
fCO2 = (scale / (M.db('M1990') * 1e6)) / 7.46
growthAdj = pd.Series((1 + M.db('g_LR')) ** (M.db('t') - t0), index=M.db('t'))
states = ['Baseline', 'LRP', 'EB_HR', optKey]
labels3 = ['Linear reduction', 'Hotelling (CB)', 'Optimal (CB)']
def loadSols(name): return {k: GpyDB(os.path.join(d, "results", f"{name}_{k}")) for k in states}
sols = loadSols(nameMain)

def twoPanel(dfL, dfR, titleL, titleR, ylabL, ylabR, fname, ylim=None):
    mult_graphs()
    fig, axes = plt.subplots(1, 2, figsize=(14, 4))
    ax = plt.subplot(1, 2, 1)
    seaborn.lineplot(data=dfL, linewidth=3, ax=ax, legend='full')
    handles, labels = ax.get_legend_handles_labels(); ax.get_legend().remove()
    ax.set_title(titleL, fontsize=18); ax.set_ylabel(ylabL); ax.set_xlabel('')
    if ylim: ax.set_ylim(ylim)
    ax = plt.subplot(1, 2, 2)
    seaborn.lineplot(data=dfR, linewidth=3, ax=ax, legend=None)
    ax.set_title(titleR, fontsize=18); ax.set_ylabel(ylabR); ax.set_xlabel('')
    if ylim: ax.set_ylim(ylim)
    fig.legend(handles, labels, loc=7, ncol=1, fontsize=16, frameon=True)
    fig.tight_layout(); fig.subplots_adjust(right=0.78)
    fig.savefig(os.path.join(outdir, fname), edgecolor='k'); plt.close(fig)
    print("wrote", fname)

# Figure 5.1: taxes and emissions
dfτ = pd.concat([adj.rc_pd(sols[s]('tauCO2agg') * fCO2, tPlot).rename(s) for s in states[1:]], axis=1); dfτ.columns = labels3
dfq = pd.concat([adj.rc_pd(sols[s]('qCO2agg') * growthAdj, tPlot).rename(s) for s in states], axis=1)
dfq = (dfq / dfq['Baseline'].loc[t0])[states[1:]]; dfq.columns = labels3
twoPanel(dfτ, dfq, 'Tax rates', 'Emissions', '€/ton CO2', '$M/M_0$', "Figure51.pdf")

# Figure 5.2: leisure-adjusted consumption by group
dfCons = pd.concat([adj.rc_pd(sols[s]('qC'), tPlot).rename(s) for s in states], axis=1)
# normalized by the *baseline path* (not by baseline consumption in 2019), so the panels show the policy
# effect at each date net of the baseline's own profile
dfC = dfCons.div(dfCons['Baseline'], axis=0)[states[1:]]; dfC.columns = labels3
ylimC = [0.975, 1.02]; ylabC = r'$C_t/C_t^{\mathrm{base}}$'
mult_graphs()
fig, axes = plt.subplots(1, 2, figsize=(14, 4))
ax = plt.subplot(1, 2, 1)
seaborn.lineplot(data=dfC.xs('Ramsey', level='s'), linewidth=3, ax=ax, legend='full')
handles, labels = ax.get_legend_handles_labels(); ax.get_legend().remove()
ax.set_title('Consumption smoother', fontsize=18); ax.set_xlabel(''); ax.set_ylabel(ylabC); ax.set_ylim(ylimC)
ax = plt.subplot(1, 2, 2)
seaborn.lineplot(data=dfC.xs('H2M', level='s'), linewidth=3, ax=ax, legend=None)
ax.set_title('Hand-to-mouth', fontsize=18); ax.set_xlabel(''); ax.set_ylabel(ylabC); ax.set_ylim(ylimC)
fig.legend(handles, labels, loc=7, ncol=1, fontsize=16, frameon=True)
fig.tight_layout(); fig.subplots_adjust(right=0.78)
fig.savefig(os.path.join(outdir, "Figure52.pdf"), edgecolor='k'); plt.close(fig); print("wrote Figure52.pdf")

# Figure 5.3: average export price and aggregate capital stock
def f_pIdxAvg(dbi): return adj.rc_pd(dbi('p'), dbi('n_p')).groupby('t').mean()
dfP = adj.rc_pd(pd.concat([f_pIdxAvg(sols[s]) for s in states[1:]], axis=1), tPlot); dfP.columns = labels3
dfCap = pd.concat([adj.rc_pd(sols[s]('qD'), sols[s]('dur_p')).groupby('t').sum() for s in states[1:]], axis=1); dfCap.columns = labels3
dfCap = adj.rc_pd(dfCap.div(dfCap.iloc[0], axis=1), tPlot)
twoPanel(dfP, dfCap, 'Average export price', 'Aggregate capital stock', '', '', "Figure53.pdf")

# Figure 5.4: optimal paths in every sensitivity analysis, grouped in rows. SENS1-4 were re-solved under EB_OPT_<suffix>; the SENS5-8 chains export the
# optimal scenario under EB_OPT with the new objective, so fall back to that name. SENS6: the optimum was solved from the
# corrected Hotelling solution and stored as EB_OPT_fix (py/sens6_fix.py); EB_OPT_Uhat for SENS6 is an infeasible point.
def loadOpt(name):
    for key in (("EB_OPT_fix",) if name.endswith("SENS6CGE") else (optKey, "EB_OPT")):
        p = os.path.join(d, "results", f"{name}_{key}")
        if os.path.exists(p): return GpyDB(p)
    return None
sensLabels = {'1': 'Faster decline in BAU\nemission intensity', '2': 'Faster decline in\nabatement costs',
              '3': 'Zero mark-ups', '4': 'No credit constraints', '5': 'Real interest rate 4.5%',
              '6': 'Adjustment costs doubled', '7': 'Net zero in 2060', '8': 'Danish path\n(-70% in 2030)'}
optS = {k: loadOpt(f"{sensName}_SENS{k}CGE") for k in sensLabels}
missing = [k for k, v in optS.items() if v is None]
optS = {k: v for k, v in optS.items() if v is not None}
print("optimal paths found for SENS", list(optS), "; missing (not in figures):", missing)
tPlotS = M.db('t')[0:47]   # to 2065, so that the tax path after the 2060 target (SENS7) is visible
q0 = float((sols['Baseline']('qCO2agg') * growthAdj).loc[t0])   # relative to 2019 baseline emissions, as stated in the figure notes
base = 'Baseline calibration'
dfτS = pd.concat([adj.rc_pd(sols[optKey]('tauCO2agg') * fCO2, tPlotS).rename(base)] +
                 [adj.rc_pd(v('tauCO2agg') * fCO2, tPlotS).rename(k) for k, v in optS.items()], axis=1)
dfqS = pd.concat([adj.rc_pd(sols[optKey]('qCO2agg') * growthAdj, tPlotS).rename(base)] +
                 [adj.rc_pd(v('qCO2agg') * growthAdj, tPlotS).rename(k) for k, v in optS.items()], axis=1) / q0
cSens = ['#0072B2', '#D55E00', '#009E73', '#CC79A7']   # Okabe-Ito; colour-blind safe with the line styles
lsSens = ['--', ':', '-.', (0, (6, 2, 1, 2, 1, 2))]

# Figure 5.4: all optimal paths, one row per group of sensitivity analyses, baseline repeated in each row
groups = [('Technology', ['1', '2']), ('Markets, interest rate\nand adjustment costs', ['3', '4', '5', '6']), ('Emission target', ['7', '8'])]
groups = [(g, [k for k in ks if k in optS]) for g, ks in groups]
groups = [(g, ks) for g, ks in groups if ks]
mult_graphs()
fig, axes = plt.subplots(len(groups), 2, figsize=(14, 3.6 * len(groups)), sharex=True, sharey='col', squeeze=False)
for i, (g, ks) in enumerate(groups):
    for j, df in enumerate((dfτS, dfqS)):
        ax = axes[i, j]
        ax.plot(df.index, df[base], color='k', linewidth=2.5, label='Baseline calibration')
        for c, ls, k in zip(cSens, lsSens, ks):
            ax.plot(df.index, df[k], color=c, linestyle=ls, linewidth=2.5, label=sensLabels[k])
        ax.set_xlabel(''); ax.set_xticks(range(2020, 2070, 10))
        if i == 0: ax.set_title(('Tax rates', 'Emissions')[j], fontsize=18)
        ax.set_ylabel(('€/ton CO2', '$M/M_0$')[j])
    handles, labels = axes[i, 0].get_legend_handles_labels()
    axes[i, 1].legend(handles, labels, loc='center left', bbox_to_anchor=(1.04, 0.5), fontsize=15, frameon=True,
                      title=g, title_fontsize=16, alignment='left')
fig.tight_layout(); fig.subplots_adjust(right=0.72)
fig.savefig(os.path.join(outdir, "Figure54.pdf"), edgecolor='k'); plt.close(fig); print("wrote Figure54.pdf with groups", groups)

# Dump the plotted paths for the record
pd.concat({'main': dfτ}, axis=1).to_csv(os.path.join(outdir, f"taxpaths_{suffix}.csv"))
dfC.unstack('s').to_csv(os.path.join(outdir, f"conspaths_{suffix}.csv"))
pd.concat({'tax': dfτS.rename(columns=lambda k: k if k == base else f"SENS{k}"),
           'emissions': dfqS.rename(columns=lambda k: k if k == base else f"SENS{k}")}, axis=1).to_csv(
    os.path.join(outdir, f"optpaths_sens_{suffix}.csv"))
print("done")

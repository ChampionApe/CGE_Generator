""" Regenerate Figures 5.1-5.5 from stored solutions, with the optimal-policy scenario read from
    results/<model>_EB_OPT_<suffix>. Mirrors Main_4A_Plots (Figures 51-53) and Main_5_SENS (Figures 54-55).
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
solsS = {k: loadSols(f"{sensName}_SENS{k}CGE") for k in ('1', '2', '3', '4')}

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
dfC = dfCons.div(dfCons['Baseline'].xs(t0), axis=0)[states[1:]]; dfC.columns = labels3
mult_graphs()
fig, axes = plt.subplots(1, 2, figsize=(14, 4))
ax = plt.subplot(1, 2, 1)
seaborn.lineplot(data=dfC.xs('Ramsey', level='s'), linewidth=3, ax=ax, legend='full')
handles, labels = ax.get_legend_handles_labels(); ax.get_legend().remove()
ax.set_title('Consumption smoother', fontsize=18); ax.set_xlabel(''); ax.set_ylim([0.875, 1.05])
ax = plt.subplot(1, 2, 2)
seaborn.lineplot(data=dfC.xs('H2M', level='s'), linewidth=3, ax=ax, legend=None)
ax.set_title('Hand-to-mouth', fontsize=18); ax.set_xlabel(''); ax.set_ylim([0.875, 1.05])
fig.legend(handles, labels, loc=7, ncol=1, fontsize=16, frameon=True)
fig.tight_layout(); fig.subplots_adjust(right=0.78)
fig.savefig(os.path.join(outdir, "Figure52.pdf"), edgecolor='k'); plt.close(fig); print("wrote Figure52.pdf")

# Figure 5.3: average export price and aggregate capital stock
def f_pIdxAvg(dbi): return adj.rc_pd(dbi('p'), dbi('n_p')).groupby('t').mean()
dfP = adj.rc_pd(pd.concat([f_pIdxAvg(sols[s]) for s in states[1:]], axis=1), tPlot); dfP.columns = labels3
dfCap = pd.concat([adj.rc_pd(sols[s]('qD'), sols[s]('dur_p')).groupby('t').sum() for s in states[1:]], axis=1); dfCap.columns = labels3
dfCap = adj.rc_pd(dfCap.div(dfCap.iloc[0], axis=1), tPlot)
twoPanel(dfP, dfCap, 'Average export price', 'Aggregate capital stock', '', '', "Figure53.pdf")

# Figures 5.4 / 5.5: optimal tax paths across calibrations
allSols = [sols, solsS['1'], solsS['2'], solsS['3'], solsS['4']]
cols = ['Baseline calibra-\ntion', 'Faster decline in\nBAU emission in-\ntensity', 'Faster decline in\nabatement costs', 'Zero markups', 'No credit con-\nstrains']
dfτS = pd.concat([adj.rc_pd(si[optKey]('tauCO2agg') * fCO2, tPlot) for si in allSols], axis=1); dfτS.columns = cols
dfqS = pd.concat([adj.rc_pd(si[optKey]('qCO2agg') * growthAdj, tPlot) for si in allSols], axis=1); dfqS.columns = cols
dfqS = dfqS / float((sols['Baseline']('qCO2agg') * growthAdj).loc[t0])   # relative to 2019 baseline emissions, as stated in the figure notes
twoPanel(dfτS[cols[:4]], dfqS[cols[:4]], 'Tax rates', 'Emissions', '€/ton CO2', '$M/M_0$', "Figure54.pdf")
twoPanel(dfτS[[cols[0], cols[4]]], dfqS[[cols[0], cols[4]]], 'Tax rates', 'Emissions', '€/ton CO2', '$M/M_0$', "Figure55.pdf")

# Appendix figure: optimal tax paths under the additional robustness checks (SENS5-8), when available.
# The new chains export the optimal scenario under EB_OPT with the new objective, so fall back to that name.
def loadOpt(name):
    for key in (optKey, "EB_OPT"):
        p = os.path.join(d, "results", f"{name}_{key}")
        if os.path.exists(p): return GpyDB(p), key
    return None, None
extra = {'5': 'Real interest\nrate 4.5%', '6': 'Adjustment costs\ndoubled', '7': 'Net zero\nin 2060', '8': 'Danish path\n(-70% in 2030)'}
avail = {k: loadOpt(f"{sensName}_SENS{k}CGE") for k in extra}
avail = {k: v for k, v in avail.items() if v[0] is not None}
if avail:
    tPlotL = M.db('t')[0:52]   # to 2070, so that the 2060 target is visible
    dfτX = pd.concat([adj.rc_pd(sols[optKey]('tauCO2agg') * fCO2, tPlotL).rename('Baseline calibra-\ntion')] +
                     [adj.rc_pd(v[0]('tauCO2agg') * fCO2, tPlotL).rename(extra[k]) for k, v in avail.items()], axis=1)
    q0 = float((sols['Baseline']('qCO2agg') * growthAdj).loc[t0])
    dfqX = pd.concat([adj.rc_pd(sols[optKey]('qCO2agg') * growthAdj, tPlotL).rename('Baseline calibra-\ntion')] +
                     [adj.rc_pd(v[0]('qCO2agg') * growthAdj, tPlotL).rename(extra[k]) for k, v in avail.items()], axis=1) / q0
    twoPanel(dfτX, dfqX, 'Tax rates', 'Emissions', '€/ton CO2', '$M/M_0$', "FigureF1.pdf")
    dfτX.to_csv(os.path.join(outdir, f"taxpaths_extra_{suffix}.csv"))
    print("appendix figure with", list(avail))
else:
    print("no SENS5-8 optimal solutions found; appendix figure skipped")

# Dump the plotted tax paths for the record
pd.concat({'main': dfτ, 'sens_opt': dfτS}, axis=1).to_csv(os.path.join(outdir, f"taxpaths_{suffix}.csv"))
print("done")

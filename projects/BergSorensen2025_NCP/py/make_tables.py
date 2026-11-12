""" Build Tables 2 and 3 (welfareCosts_H2M.tex, welfareCosts_sensitivity.tex) and the unrounded appendix table
    (welfareCosts_unrounded.tex) from the EV report CSVs written by report_EV.py.
    Usage: python make_tables.py <suffix> <tablesDir>
    Reads results/EV_<model>_<suffix>.csv for the main model and SENS1-4. """
import os, sys
import pandas as pd
d = r"C:/Users/sxj477/Documents/GitHub/CGE_Generator/projects/BergSorensen2025_NCP"
suffix = sys.argv[1] if len(sys.argv) > 1 else "Uhat"
tablesDir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(d, "local", "NCP_0909_0826", "Tables")
def load(name):
    # SENS6: the stored linear/Hotelling solutions sat on a spurious root of the abatement-capital market; the corrected
    # solutions and the optimum are reported in EV_<model>_fix.csv (py/sens6_fix.py, notes/sens6_fix_2026-09-11.md)
    fix = os.path.join(d, "results", f"EV_{name}_fix.csv")
    if name == "GRH2M0_SENS6CGE" and os.path.exists(fix): return pd.read_csv(fix, index_col=0)
    return pd.read_csv(os.path.join(d, "results", f"EV_{name}_{suffix}.csv"), index_col=0)
main = load("GRH2M0_CDCGE")
sens = {}
for k in ("1", "2", "3", "4", "5", "6", "7", "8"):
    try:
        sens[k] = load(f"GRH2M0_SENS{k}CGE")
    except FileNotFoundError:
        print(f"WARNING: EV csv for SENS{k} missing; its rows are skipped (rerun after the solves finish)")
        sens[k] = None
pols = ["Linear reduction", "Hotelling (CB)", "Optimal (CB)"]
rowLabels = {"Linear reduction": "Linear emissions reduction path",
             "Hotelling (CB)": "Hotelling rule with carbon budget\\tnote{b}",
             "Optimal (CB)": "Optimal time path with carbon budget\\tnote{b}"}
pct = lambda x: ("n.c.\\tnote{e}" if pd.isna(x) else f"{x:.2f}\\%")   # n.c. = the optimization did not converge for this calibration
anyNC = any(df is not None and pd.isna(df.loc["Optimal (CB)", "EV_avg_pct"]) for df in sens.values())
tgt = "f" if anyNC else "e"   # letter of the emission-target note (follows the n.c. note when there is one)
ncNote = r"\item[e] Not converged: for this calibration the nonlinear program for the optimal time path terminated locally infeasible from four different starting points (see online appendix \ref{app:Numerical}); only the two simple rules are reported." + "\n" if anyNC else ""

# Table 2
lines = []
for p in pols:
    r = main.loc[p]
    lines.append(f"        {rowLabels[p]} & {pct(r['EV_Ramsey_pct'])} & {pct(r['EV_H2M_pct'])} & {pct(r['EV_avg_pct'])} & {r['EUR_per_ton']:.1f} €/ton\\\\")
table2 = r"""\begin{table}[!htb]
\centering
\begin{threeparttable}
\caption{Welfare costs as a percentage of initial wealth}
\label{table:H2M}
{\small
\renewcommand{\arraystretch}{1.5}
    \begin{tabularx}{\textwidth}{p{3.5cm}|YYY|p{2.5cm}}
        \hline
        & \multicolumn{3}{c|}{\textbf{Welfare loss of}}& \\ \cline{2-4}
        \multicolumn{1}{c|}{\textbf{Climate policy}} & Consumption smoother & Hand-to-mouth consumer & Average household & Average cost of cumulative emission reductions\tnote{a} \\ \hline
""" + "\n".join(lines) + r"""
        \hline
    \end{tabularx}
}
\begin{tablenotes}
\footnotesize
\item[] \textit{Note:} Welfare losses are equivalent variations, eq. \eqref{eq:CGE:CONS:EV}, measured as a percentage of the household group's initial wealth-equivalent $P^{u0}\hat{U}^{0}$ in the baseline scenario; for the average household the loss is the population-weighted average, eq. \eqref{eq:CGE:CONS:EVav}.
\item[a]We define average costs as the equivalent variation of the average household divided by the cumulative emission reductions between 2019-2050.
\item[b]The carbon budget is defined as the cumulative emission reductions from the linear reduction path. Between 2019-2050 this amounts to roughly 759 MT\CO2.
\end{tablenotes}
\end{threeparttable}
\end{table}
"""
open(os.path.join(tablesDir, "welfareCosts_H2M.tex"), "w", encoding="utf8").write(table2)

# Table 3
def row(label, df):
    return f"        {label} & " + " & ".join(pct(df.loc[p, 'EV_avg_pct']) for p in pols) + " \\\\"
lines3 = [row(lab, df) for lab, df in [("Baseline calibration (table \\ref{table:H2M})", main),
          ("Faster decline in BAU emission intensity\\tnote{a}", sens["1"]),
          ("Faster decline in cost of abatement technologies\\tnote{b}", sens["2"]),
          ("Zero mark-ups", sens["3"]),
          ("No credit constraints ($\\lambda = 0$)", sens["4"]),
          ("Real interest rate 4.5\\% instead of 5\\%\\tnote{c}", sens["5"]),
          ("Adjustment costs doubled\\tnote{d}", sens["6"]),
          (f"Net zero in 2060 instead of 2050\\tnote{{{tgt}}}", sens["7"]),
          (f"Danish legislated path: $-$70\\% in 2030, net zero 2050\\tnote{{{tgt}}}", sens["8"])] if df is not None]
table3 = r"""\begin{table}[!htb]
\centering
\begin{threeparttable}
\caption{Welfare costs as a percentage of initial wealth -- sensitivity analysis}
\label{table:sens}
{\small
\renewcommand{\arraystretch}{1.5}
    \begin{tabularx}{\textwidth}{p{4.5cm}|YYY|}
        \hline
        & \multicolumn{3}{c|}{\textbf{Welfare loss of average household}} \\ \cline{2-4}
        \multicolumn{1}{c|}{\textbf{Calibration}} & Linear emissions reduction path & Hotelling rule & Optimal time path for carbon taxes  \\ \hline
""" + "\n".join(lines3) + r"""
        \hline
    \end{tabularx}
}
\begin{tablenotes}
\footnotesize
\item[] \textit{Note:} All policy scenarios respect the same carbon budget as that implied by the linear emissions reduction path towards net zero by 2050 (or by the alternative path indicated). The budget is recomputed within each calibration, so it is common to the three policies within a row but differs across rows. Welfare costs are equivalent variations for the average household measured as a percentage of its initial wealth-equivalent in the calibrated baseline for each scenario.
\item[a] Rate of decline is set to 50\% of historically observed fall in emission intensity between 1990-2020 instead of 25\% in baseline calibration.
\item[b] The rate of decline in abatement costs after final data estimate is set to 2\% instead of 1\% in the baseline calibration.
\item[c] The discount factor is recalibrated to $\beta=(1+g)^{\epsilon}/(1+r)=0.996$, and the Hotelling rule uses the lower interest rate.
\item[d] Adjustment-cost parameters for ordinary capital and for abatement capital both doubled; the model is recalibrated.
""" + ncNote + r"""\item[""" + tgt + r"""] Main calibration with a different emission target path. Net zero in 2060 gives a carbon budget 31\% larger than in the main analysis; the Danish path (70\% below 1990 emissions in 2030, net zero in 2050) gives a budget 14\% smaller.
\end{tablenotes}
\end{threeparttable}
\end{table}
"""
open(os.path.join(tablesDir, "welfareCosts_sensitivity.tex"), "w", encoding="utf8").write(table3)

# Unrounded companion table (appendix): four decimals plus the objective value
calibs = [("Baseline calibration", main), ("Faster decline in BAU emission intensity", sens["1"]),
          ("Faster decline in cost of abatement technologies", sens["2"]), ("Zero mark-ups", sens["3"]),
          ("No credit constraints ($\\lambda = 0$)", sens["4"]), ("Real interest rate 4.5\\%", sens["5"]),
          ("Adjustment costs doubled", sens["6"]), ("Net zero in 2060", sens["7"]), ("Danish legislated path", sens["8"])]
pol4 = {"Linear reduction": "Linear reduction path", "Hotelling (CB)": "Hotelling rule", "Optimal (CB)": "Optimal time path"}
linesU = []
for lab, df in calibs:
    if df is None: continue
    W0 = df.loc["Baseline", "Welfare_objective_Uhat"]
    for i, p in enumerate(pols):
        r = df.loc[p]
        nc = lambda x, fmt: "n.c." if pd.isna(x) else format(x, fmt)
        h2m = nc(r["EV_H2M_pct"], ".4f") if "EV_H2M_pct" in df.columns else "--"
        sm = nc(r["EV_Ramsey_pct"], ".4f") if "EV_Ramsey_pct" in df.columns else nc(r["EV_HH_pct"], ".4f")
        first = ("\\multirow{3}{=}{" + lab + "}") if i == 0 else ""
        linesU.append(f"        {first} & {pol4[p]} & {sm} & {h2m} & {nc(r['EV_avg_pct'], '.4f')} & {nc(r['EUR_per_ton'], '.3f')} & {nc(r['Welfare_objective_Uhat'], '.6f')} \\\\")
    linesU.append("        \\hline")
tableU = r"""\begin{table}[!htb]
\centering
\begin{threeparttable}
\caption{Unrounded welfare effects and objective values}
\label{table:unrounded}
{\footnotesize
\renewcommand{\arraystretch}{1.25}
    \begin{tabularx}{\textwidth}{p{2.9cm}|p{2.6cm}|YYY|Y|Y}
        \hline
        \textbf{Calibration} & \textbf{Policy} & \multicolumn{3}{c|}{\textbf{Welfare loss, \% of wealth-equivalent}} & \textbf{€/ton} & \textbf{Objective $W_{t-1}$} \\ \cline{3-5}
        & & Smoother & H2M & Average & & \\ \hline
""" + "\n".join(linesU) + r"""
    \end{tabularx}
}
\begin{tablenotes}
\footnotesize
\item[] \textit{Note:} Welfare losses are the equivalent variations of eqs. \eqref{eq:CGE:CONS:EV}-\eqref{eq:CGE:CONS:EVav} in percent of the baseline wealth-equivalent. The last column reports the level of the planner's objective $W_{t-1}$ in \eqref{eq:CGE:CONS:EVav} in model units; the average welfare loss equals minus the change in the objective relative to its baseline value by construction. The H2M column is empty in the calibration without credit constraints.
\end{tablenotes}
\end{threeparttable}
\end{table}
"""
open(os.path.join(tablesDir, "welfareCosts_unrounded.tex"), "w", encoding="utf8").write(tableU)

# Machine-readable record
rec = pd.concat({"main": main, **{f"SENS{k}": v for k, v in sens.items() if v is not None}}, axis=0)
rec.to_csv(os.path.join(d, "results", f"EV_all_{suffix}.csv"))
print(rec[[c for c in rec.columns if c.endswith("_pct") or c == "EUR_per_ton"]].to_string(float_format=lambda x: f"{x:.4f}"))
print("tables written to", tablesDir)

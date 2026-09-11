""" Audit of abatement potentials: sum of technology potentials theta_j by sector and year (calibrated baseline data),
    and the role of negative emissions from CCS in the waste sector in 2050 in the optimal scenario.
    Usage (GAMS46 env or base with pyDatabases, cwd = CGE_Generator/py): python make_potentials_audit.py [<EB_OPT suffix>]
    Writes Tables/potentialsAudit.tex in the draft folder and prints the numbers used in the appendix text. """
import os, sys
sys.path.insert(0, os.getcwd())
from pyDatabases.gpyDB import GpyDB
import pandas as pd
d = r"C:/Users/sxj477/Documents/GitHub/CGE_Generator/projects/BergSorensen2025_NCP"
suffix = sys.argv[1] if len(sys.argv) > 1 else "Uhat"
tablesDir = os.path.join(d, "local", "NCP_0909_0826", "Tables")
b = GpyDB(os.path.join(d, "results", "GRH2M0_CDCGE_Baseline"))
o = GpyDB(os.path.join(d, "results", f"GRH2M0_CDCGE_EB_OPT_{suffix}"))
waste = "38393"
pot = b("techPot").groupby(["t", "s"]).sum()
em = b("qCO2").groupby(["t", "s"]).sum()
rows = []
for yr in (2025, 2035, 2050):
    T = pot.xs(yr, level="t"); E = em.xs(yr, level="t").reindex(T.index).fillna(0); w = E / E.sum()
    over = T[T > 1]
    exw = T.drop(waste, errors="ignore")
    rows.append(dict(year=yr, nsec=len(T), nover=len(over), share_over=100 * w[over.index].sum(),
                     wmean=(T * w).sum(), wmean_capped=(T.clip(upper=1) * w).sum(), max_exwaste=exw.max(), waste=T.get(waste, float("nan"))))
df = pd.DataFrame(rows).set_index("year")
print(df.round(3).to_string())
lines = [f"        {r.name} & {int(r.nsec)} & {int(r.nover)} & {r.share_over:.1f}\\% & {r.wmean:.2f} & {r.max_exwaste:.2f} & {r.waste:.2f} \\\\" for _, r in df.iterrows()]
tex = r"""\begin{table}[!htb]
\centering
\begin{threeparttable}
\caption{Sum of abatement potentials across technologies, by sector}
\label{table:potentialsAudit}
{\small
\renewcommand{\arraystretch}{1.4}
    \begin{tabularx}{\textwidth}{l|YY|YY|YY}
        \hline
        Year & Sectors with technologies & Sectors with $\sum_j\theta_j>1$ & Emission share of those sectors & Emission-weighted mean of $\sum_j\theta_j$ & Largest $\sum_j\theta_j$ excl. waste incineration & $\sum_j\theta_j$ in waste incineration \\ \hline
""" + "\n".join(lines) + r"""
        \hline
    \end{tabularx}
}
\begin{tablenotes}
\footnotesize
\item[] \textit{Note:} $\theta_j$ is the maximum share of a sector's pre-abatement emissions that technology $j$ can abate, cf. \eqref{eq:CGE:emissions}, in the baseline calibration. Emission shares use baseline emissions in the year shown.
\end{tablenotes}
\end{threeparttable}
\end{table}
"""
open(os.path.join(tablesDir, "potentialsAudit.tex"), "w", encoding="utf8").write(tex)
# Negative emissions in 2050, optimal scenario, relative to 2019 baseline emissions
q19 = float(b("qCO2agg").loc[2019])
q50 = o("qCO2").xs(2050, level="t")
wneg = float(q50.xs(waste, level="s").sum()); gross = float(q50[q50 > 0].sum()); net = float(o("qCO2agg").loc[2050])
print(f"2019 baseline emissions (model units): {q19:.4f}")
print(f"2050 optimal scenario: waste sector net emissions = {wneg:.4f} ({100*wneg/q19:.2f}% of 2019), other sectors gross = {gross:.4f} ({100*gross/q19:.2f}% of 2019), economy net = {net:.5f} ({100*net/q19:.3f}% of 2019)")
for k in ("LRP", "EB_HR"):
    s = GpyDB(os.path.join(d, "results", f"GRH2M0_CDCGE_{k}"))("qCO2").xs(2050, level="t")
    print(f"   {k}: waste = {100*float(s.xs(waste, level='s').sum())/q19:.2f}% of 2019, others gross = {100*float(s[s>0].sum())/q19:.2f}%")
print("written", os.path.join(tablesDir, "potentialsAudit.tex"))

""" Terms-of-trade income effect of the optimal path relative to the Hotelling path:
    PV over 2019-2119 of sum_n (p_n^OPT - p_n^HR) * X_n, with X_n export volumes (foreign agent's demand for domestic good n)
    under the Hotelling path (Laspeyres) or the optimal path (Paasche). Import prices are fixed, so this is the full
    terms-of-trade income effect. Reported in percent of the baseline wealth-equivalent, next to the EV gain of the optimal
    path over the Hotelling path from report_EV.py.
    Usage (cwd = CGE_Generator/py): python tot_income_effect.py [<EB_OPT suffix>]  -> results/ToT_income_<suffix>.csv """
import os, sys
sys.path.insert(0, os.getcwd())
from pyDatabases.gpyDB import GpyDB
import pandas as pd
d = r"C:/Users/sxj477/Documents/GitHub/CGE_Generator/projects/BergSorensen2025_NCP"
suffix = sys.argv[1] if len(sys.argv) > 1 else "Uhat"
rows = []
for model in ["GRH2M0_CDCGE"] + [f"GRH2M0_SENS{k}CGE" for k in range(1, 9)]:
    try:
        optKey = f"EB_OPT_{suffix}" if os.path.exists(os.path.join(d, "results", f"{model}_EB_OPT_{suffix}")) else "EB_OPT"
        S = {k: GpyDB(os.path.join(d, "results", f"{model}_{k}")) for k in ["Baseline", "EB_HR", optKey]}
        ev = pd.read_csv(os.path.join(d, "results", f"EV_{model}_{suffix}.csv"), index_col=0)
    except Exception as e:
        print(f"{model}: skipped ({e.__class__.__name__})"); continue
    b = S["Baseline"]; g = float(b("g_LR")); R = b("Rrate")
    disc = ((1 + g) / R).cumprod().shift(1).fillna(1.0)          # detrended flows discounted to t0, as in the reporting code
    X = {k: S[k]("qD").xs("F", level="s").unstack("n") for k in S}
    P = {k: S[k]("p").unstack("n").reindex(columns=X[k].columns) for k in S}
    pv = lambda s: float((s * disc.reindex(s.index)).sum())
    Wtot = ev.loc["Linear reduction", "EV_sum_model_units"] / (ev.loc["Linear reduction", "EV_avg_pct"] / 100)
    gain = ev.loc["Hotelling (CB)", "EV_sum_model_units"] - ev.loc["Optimal (CB)", "EV_sum_model_units"]
    dp = P[optKey] - P["EB_HR"]
    L = pv((dp * X["EB_HR"]).sum(axis=1)); Pa = pv((dp * X[optKey]).sum(axis=1))
    L25 = pv((dp * X["EB_HR"]).sum(axis=1).loc[:2025])
    rows.append(dict(model=model, gain_pct=100 * gain / Wtot, ToT_Laspeyres_pct=100 * L / Wtot, ToT_Paasche_pct=100 * Pa / Wtot,
                     ToT_Laspeyres_2019_2025_pct=100 * L25 / Wtot, share_L=L / gain, share_P=Pa / gain))
df = pd.DataFrame(rows).set_index("model")
print(df.to_string(float_format=lambda x: f"{x:.4f}"))
out = os.path.join(d, "results", f"ToT_income_{suffix}.csv"); df.to_csv(out); print("written", out)

# Referee point 1: alignment of social objective and welfare metric

Working note, 2026-09-09. Concerns the "Alignment of social objectives and welfare metrics"
paragraph in `local/refereeing/feedback-...-2026-08-27.md` and the old idea in
`local/EVtest_RBS_PBS_RBS.docx` (text extracted to `local/EVtest_extracted.md`).

## 1. What the paper currently does (three different objects)

| Where | Object | Formula |
|---|---|---|
| §5 text, §2 theory | population-weighted sum of per-capita lifetime utilities | $\lambda U^{c} + (1-\lambda)U^{s}$ |
| Optimizer (`welfare.py`, `HouseholdWelfare`) | sum of the two *sectors'* CRRA lifetime utilities, weights 1 | $\sum_s vU_{t_0,s}$ with $vU_s$ built from sector totals $qC_s = \lambda_s c_s$ |
| Table 2 (`Main_4A_Plots`) | money metrics summed and divided by total wealth | $CV^{s}$ (wealth CV), $CV^{H2M}$ (PV of real-income gaps); average $=\sum_s CV_s/\sum_s W_s$ |

Because $qC_s$ is the sector total and $U$ is CRRA with $\epsilon=2$,
$U(\lambda_s c_s)=\lambda_s^{1-\epsilon}U(c_s)=U(c_s)/\lambda_s$. The coded objective therefore
weights per-capita utilities by $1/\lambda_s$: 2.5 on H2M and 1.67 on smoothers, relative weight
1.5 on H2M. The text claims weights 0.4 and 0.6, relative weight 0.67. The comment in
`Main_2_CGE` cell 78, "don't use weights - they are already captured in U", is only true for a
transform that is homogeneous of degree one (see §3 below).

## 2. Is the referee's worry material? Yes, marginally but demonstrably.

From the stored solution databases (`results/GRH2M0_CDCGE_*`), losses relative to baseline:

| Baseline model | Table 2 average CV | $\sum_s \hat U_s$, consumption-equivalent (pop-weighted) | coded objective $\sum_s vU_s$ (change, % of $|W|$) |
|---|---|---|---|
| Linear | 1.03 % | 1.201 % | −1.040 % |
| Hotelling (CB) | 1.02 % | 1.199 % | −1.038 % |
| Optimal (CB) | 1.02 % | **1.220 %** | **−0.911 %** |

The optimal path is best by the maximand (as it must be), *worst* by the population-weighted
consumption-equivalent sum, and marginally best by the reported money metric. Same pattern in
SENS1 and SENS2; in SENS3 the optimal path is best under all three. The headline "differences
are negligible" survives every aggregator, but the paper cannot currently say the optimal path
is optimal *by the reported measure*, and the referee has spotted exactly that.

Per-group, $\hat U$-based losses (EV at baseline prices as a share of the group's
wealth-equivalent) versus Table 2's CV:

| | H2M, $\hat U$ | H2M, Table 2 | Smoother, $\hat U$ | Smoother, Table 2 |
|---|---|---|---|---|
| Linear | 0.82 % | 0.62 % | 1.41 % | 1.25 % |
| Hotelling | 0.82 % | 0.61 % | 1.40 % | 1.25 % |
| Optimal | 0.52 % | 0.28 % | 1.60 % | 1.43 % |

The smoother gap (1.41 vs 1.25) is EV versus CV plus whatever the reporting code does with
trends; worth a consistency check against $\hat U = (B+H)/P^u$ before anything is rewritten. The
H2M gap is conceptual: Table 2 values H2M income gaps at the interest rate, the utility-consistent
metric values them at H2M marginal utilities.

## 3. What the Word note supplies

For any consumption stream $C_{t}$ (not necessarily optimal), find the cheapest stream of
adjustments $\Delta_t$ that delivers a target lifetime utility $\hat U$:

$$\min_{\Delta}\sum_t \frac{P_t\Delta_t}{(1+r)^t}\quad\text{s.t.}\quad \sum_t\beta^t\frac{(C_t+\Delta_t)^{1-\epsilon}}{1-\epsilon}=U.$$

The FOC makes the compensated path $C_t+\Delta_t$ follow the Euler equation regardless of the
original path, so the minimum cost is the expenditure function
$e(U,P)=P^u\hat U-\sum_t P_tC_t/(1+r)^t$ with $\hat U=[(1-\epsilon)U]^{1/(1-\epsilon)}$ and
$P^u$ the intertemporal price index already in eq. (Copt) of §3. For a smoother this is zero
at its own utility; for a H2M consumer it is negative (the two-period example in the note),
and $P^u\hat U^{H2M}$ is the H2M consumer's *wealth-equivalent*: the wealth which, optimally
smoothed, yields the utility the H2M path actually delivers.

This is exactly the paper's $\hat U=(B+H)/P^u$ (eq. Uhat_v2) extended to the H2M group. It is
already implemented as `ReportCVcostMin` in `py/OtherFiles/welfare.py` (used only in the
NCPConfidential plotting notebooks, never in this project's `Main_4A`).

Two things the note does *not* do by itself: it does not fix the aggregation (a sum of money
metrics still need not rank like a sum of utilities), and it uses CV (scenario prices), under
which the linearity below is only approximate.

## 4. The piece that closes the gap: $\hat U$ is homogeneous of degree one

$\hat U(\lambda c)=\lambda\hat U(c)$. Hence

- the sector-level sum $\sum_s\hat U_s(qC_s)=\sum_s\lambda_s\hat U_s(c_s)$ *is* the
  population-weighted average the paper claims, with no extra weights;
- with a common intertemporal price index $P^{u0}$ (same $\beta,\epsilon$, same prices; check
  the two groups' $P^u$ agree), the equivalent variation at baseline prices,
  $EV_s=P^{u0}(\hat U_s^0-\hat U_s)$, is exactly linear in the objective:
  $\sum_s EV_s=P^{u0}(W^0-W)$, $W\equiv\sum_s\hat U_s$.

So: planner maximizes $W=\sum_s\hat U_s$ (utilitarian over consumption-equivalents, equivalently
over wealth-equivalents at baseline prices); each group's welfare is reported as $EV_s$; the
average household's welfare is the population-weighted $EV$; the ranking of scenarios by the
reported aggregate coincides with the ranking by the maximand, identically. That is the "single,
formally derived social objective that governs both the optimization routine and the aggregate
reporting" the referee asks for.

## 5. Options

**A. Reporting-only (no re-solve).** Keep the optimizer. Replace Table 2's H2M column with the
cost-min money metric (`ReportCVcostMin`), add a column with the objective, and say openly that
the money aggregate and the maximand can rank differently and here do so within 0.02 pp.
Cheap; honest; but leaves "optimal" unanchored and the 1/λ weighting undocumented.

**B. Re-optimize with the $\hat U$ objective and report EV (recommended).** New welfare class
with objective `sum(s, ((1-crra[s])*vU[t0,s])**(1/(1-crra[s])))`; re-run EB_OPT for the main
model and SENS1–SENS4; replace the CV block in §3.2 with the EV construction (one formula for
both groups, H2M interpreted via the note); regenerate Tables 2–3 and Figures 5.1–5.5.
Risks: the optimum moves, since the relative weight on H2M falls from 1.5 to 0.67, so the
redistribution motive and the early front-loading weaken. Text in §5 and §6 attributing
front-loading to redistribution must be re-read against the new figures. Unknown solve time for
five NLP optimizations (launch detached).

**C. Objective switch only, keep CV.** Same re-solve as B, keep the current CV reporting but
compute the H2M CV with `ReportCVcostMin`. Consistency then holds up to the scenario-specific
price index $P^u_j/P^{u0}$, i.e. approximately. Not worth the half-measure given the referee's
separate precision comment.

**Theory section.** §2's planner maximizes $\lambda U^c+(1-\lambda)U^s$ with log utility; the
CGE planner under B maximizes population-weighted $\hat U$. Both are population-weighted
utilitarian; the cardinalization differs. One sentence in §5 ("we adopt the consumption-equivalent
cardinalization so that the objective has an exact money-metric representation") covers it.

## 6. Checks to run before building B

1. Confirm the two groups' $P^u_0$ coincide (they should: same $\beta,\epsilon$; consumption
   baskets both priced by `pD[t,s,n]` on `C`).
2. Reconcile $1-\hat U_j/\hat U_0$ for the smoother with the reported CV/wealth (1.41 vs 1.25),
   e.g. by running `ReportEV` and `ReportCVcostMin` on the stored solutions.
3. Time one EB_OPT solve.

## 7. Build log (2026-09-09, option 2 in progress)

- Environment: notebooks run in conda env `GAMS46` (Python 3.11.8, gams API 46.2, GAMS at `C:\GAMS\46`); base env's `gmsPython` is broken (stale install), local clone at `Documents/GitHub/gmsPython` is newer.
- Checks: baseline $P^u_0$ identical across the two groups (1307.59 model units). The old reporting code's wealth (`vAInc+HInc`) is 10 % below $P^u\hat U$ for the smoother because `yInc` adds the *quantity* `qC` rather than `pC*qC`; this explains the 1.25 vs 1.41 % gap. The EV construction does not use that recursion.
- New class `HouseholdWelfareUhat` in `py/OtherFiles/welfare.py` (exported via `mOther`). Scripts in project `py/`: `check_welfare_consistency.py`, `resolve_EB_OPT.py`, `report_EV.py`, `make_figures.py`, `make_tables.py`, `run_resolves.ps1`.
- Gotcha: the objective equation is compiled into the warm-start checkpoint, so the welfare class must be swapped *before* the EB_HR solve that creates the checkpoint. First attempt (swap after) reproduced the old optimum exactly after 60 min (CONOPT, 20 iterations, locally optimal).
- Five parallel solves were killed by the session's memory watchdog; now running sequentially, detached, via `run_resolves.ps1` (logs in `local/logs/`, ~1 h each).
- Draft edits already made in `local/NCP_0909_0826`: §3.2 consumer-welfare block replaced by $\hat U^{H2M}$, wealth-equivalent, EV and $W$ definitions (eqs UhatH2M, H2Mwealth, EV, EVav); Appendix D gained the cost-minimising compensation derivation; §5 objective/metric descriptions updated. Builds clean, 63 pages. Still to do: numbers, figures, tables, §5/§6 narrative.

## 8. Referee robustness runs (prepared 2026-09-09 afternoon, to be launched tonight)

New sensitivity chains, all with the Uhat objective (notebooks generated by `py/prepare_sens_notebooks.py`, which also switched
`Main/SENS1/SENS2/SENS4_2_CGE` and all `*_3_Shocks` notebooks to `HouseholdWelfareUhat`; note `*.ipynb` is gitignored):

| Tag | Change | Chain | Notes |
|---|---|---|---|
| SENS5 | long-run real interest rate 4.5 % (R_LR 1.045) | 1_Data (reuses main tech dbs) -> 2_CGE -> 3_Shocks | 4 % would give beta = 1.02^2/1.04 > 1; at 4.5 % beta = 0.9956. Hotelling rule uses the model rate. |
| SENS6 | adjustment costs doubled: adjCostPar 5->10, adjCostParEOP 0.5->1.0 | full chain | baseline is not a steady state, so calibration changes |
| SENS7 | net zero 2060 | 3_Shocks on main instance | budget 31 % larger; 41 controls |
| SENS8 | Danish path: -70 % vs 1990 in 2030, net zero 2050, single budget | 3_Shocks on main instance | `mEmissions.singleBudget` (new); budget 14 % smaller |

Runner: `py/run_sens_chain.ps1` (nbconvert, kernel `gams46` registered for the GAMS46 env, sequential, logs in `local/logs/`).
Truncated test copies `test_SENS7/8_3_Shocks.ipynb` stop after EB_HR (no NLP) for a dry run once the current chain is done.
Report scripts fall back to `<model>_EB_OPT` when no `_Uhat` file exists (new chains export the new objective under EB_OPT).

## 9. Overnight runs 2026-09-10 (lessons)

- Shocks-only variants (SENS7/8): warm-start copies of stored solutions must exclude the target-path symbols
  (`qCO2_LRP`, `qCO2_EB`, ... are stored as *variables*); the first SENS7 run silently used the 2050 path (deleted).
- The frozen-tax SYT_EXO stepping stone does not solve for a 2060 target; the variants warm-start LRP from the main
  model's LRP solution instead. `jSolve` is not square for the EB regulations (checked). A plain EB_HR solve from the
  2050 Hotelling solution took 4.8 h for 2060; SENS8 uses a 10-step budget homotopy (plain solves) instead.
- Two parallel chains are memory-bound (`gmsgennx` 5-7 GB per model generation); throughput roughly equal to sequential.
- SENS6 notebook's NLP ended at a bad local point (objective below the Hotelling start; taxes at the lower bound
  2019-21). Notebooks do not check solver status; `report_EV.py` now flags Optimal < best simple rule.
- Tax-path homotopy with all 31 taxes fixed is ill-posed: the 2050 tax alone must close the budget equality and blows
  up (overflow in the abatement function). Use `init` mode (levels only) or a scaled-path homotopy.

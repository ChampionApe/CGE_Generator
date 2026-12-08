# Plan: rewrite of section 5 (2026-12-08)

Structure agreed with co-authors: 5.1 Technology shocks, 5.2 Policy instruments, 5.3 Robustness. Baseline is `vMain`.
All numbers below are 2030, from `results/*_shocks` as of 2026-12-08.

## 5.1 Technology shocks

- Experiments: 1a metal, 1b plastic, 1c paper (internal recovery share up 5 points), 2 recycling technology for primary
  waste. Assumption: experiment 2 stays here.
- One table (expected, change in kt and %, recycled use, rebound rate, real gross output) and one figure
  (`Tech_IRRmetal`, `Tech_RCEff`; plastic and paper panels exist if wanted).
- Numbers: metal virgin +0.23%, rebound 1.10; plastic expected -0.2 kt, rebound 3.65; paper 0.94; experiment 2 0.87.
- Text reused from current 5.1: substitution against scale effect, concentration in metal products. Dropped: the
  all-material experiment. The opening list of conclusions is rewritten (backfire is now marginal: 1.10).

## 5.2 Policy instruments

- Current 5.4 with new numbers and the four-panel figure. Virgin tax: virgin -8.5%, recycled +6.0%. Waste tax: -2.8%,
  -18.5%. Subsidy: +0.1%, +13.1%. Mandate: now met exactly, subsidy 55% of the recycled price or shadow value
  1.4 DKK/kg; the paragraph on falling short of the target goes.
- Matched-intensity comparison stays as the closing subsubsection; needs a rerun.

## 5.3 Robustness

Target length 1.5 to 2 pages: an opening paragraph, one figure, one small table, five paragraphs with run-in heads.

**Figure (two panels).**
(a) Range plot. One row per assumption, horizontal axis the rebound rate of the metal experiment, a dot at the baseline
(1.10), a bar over the range of the alternatives, a vertical line at one. Rows that move the result on top, the rest
greyed below.
(b) Virgin material use against the cost share c, one line each for the baseline, the tied waste service, and the low
and high elasticity. Replaces `Cost_Sigma` and `Cost_Psi`.

| Row in panel (a) | Range of the metal rebound rate | Status |
|---|---|---|
| Cost share c, 0 to 1.5 | 1.10 to 0.84, one at c = 0.55 | have; finer grid to run |
| Elasticity materials against services, 0.35 to 0.95 | 1.03 to 1.16 | have |
| Supply elasticity of virgin materials | to run for metal | old sweep is for the all-material experiment |
| General waste service, unrelated or tied | 1.10 to 1.76 | have |
| Waste intensities, by input or uniform | 1.10 to 1.00 | have (fifth candidate) |
| Virgin against recycled, across materials, origins, markups, base year | 1.07 to 1.12 | have, greyed |

**Table (policy instruments).** Change in virgin and recycled use for the four instruments under the baseline, the tied
waste service and uniform waste intensities. Only these two move the policy results: recycled use under the subsidy
is +13.1 / +2.0 / +2.1%, under the waste tax -18.5 / -9.1 / -0.6%; virgin use under the waste tax -2.8 / -2.5 / -1.1%.
No sign changes.

**Paragraphs**, three to five sentences each: cost of the improvement; elasticity between materials and services;
supply of virgin materials; general waste management service; waste generation intensities. Closing sentence points to
the appendix for the rest.

**Moves to the appendix:** the cost-share formula and table, the derivation and two readings of the supply elasticity,
the long elasticity discussion tied to the proposition.

## Runs needed before writing 5.3

1. Cost shares on a finer grid for metal, baseline and tied.
2. Sweep of the upper elasticities (`notes/stage2/elasticity_sweep.py`) and of the supply elasticity
   (`notes/stage3/virgin_supply.py`) for the metal experiment.
3. Matched intensity (`notes/stage3/matched_intensity.py`) and the welfare appendix.
4. `vRbstA_L` and `vRbstC_L` result files date from spring and lack the new experiments.

## Points to settle

- The old headline, backfire ends where the improvement stops being privately profitable, does not hold in the
  baseline: the rebound rate is one at c = 0.55. It holds in the tied version (1.01).
- Whether uniform waste intensities get their own paragraph in 5.3.
- Whether experiment 2 belongs in 5.1.

## Order of work

Runs 1 to 4; figure and table scripts; 5.1 and 5.2; 5.3; then `app_shocks.tex`, `app_robust.tex` labels and the moved
material; opening of section 5, abstract, introduction and conclusion for the changed numbers.

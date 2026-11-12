# Robustness check: markups (monopolistic competition)

Response to the referee point that monopolistic competition "is introduced in §3.2 and then plays no role".
Code: `5b_RobustMarkup.ipynb`. It is a separate notebook so that it runs without rerunning `5_Robust.ipynb`, which takes about 35 min. This notebook takes about 8 min. Results: `results/vRbstMarkup_shocks` (10 % cut), plus `results/vRbstMarkup50_shocks` and `results/vRbstMarkup100_shocks` (bounds). Each file is a dict `{'Baseline': ..., 'IRRall': ..., ...}`, the same layout as the other `vRbst*_shocks` files.

## How markups enter the model
- Price equation of every domestic production module (`E_{name}_pS`, `py/ProductionFiles/gamsProduction.py`):
  `p[t,n] = (1+markup[s]) * (pS[t,s,n] + p[t,n]*tauS[t,s,n])`, where `pS` is the zero-profit price (marginal cost) of the nested CES technology. The resulting profits enter `divd` and firm value `vA`.
- `markup` is indexed over `s` only (no time index). It covers the production sectors `other, man_oth, man_tex, man_rub_pla, man_met, Energy, Waste, constr, sale, pub`, plus investment `I_K` (about 0).
- It is a calibration target. In state `'C'`, `markup[s]` is in `group_endoInCalib` (`py/ProductionFiles/staticNCES.py`) and is the residual that matches base-year output prices and profits given capital costs. In state `'B'` it is exogenous. The `_TP` production classes would instead calibrate share parameters on capital and keep the markup fixed, but this model does not use them.
- Calibrated values: other 0.016, man_oth 0.115, man_tex 0.081, man_rub_pla 0.048, man_met 0.043, Energy -0.174, Waste -0.057, constr 0.103, sale 0.165, pub -0.014.

## Implementation (two-step, as proposed)
1. Cut all markups proportionally, `markup[s] -> (1-κ) markup[s]`, permanently from t0, and solve in state `'B'` starting from the main baseline. Proportional scaling moves every markup towards zero (perfect competition), so the three negative markups rise towards zero.
2. Use that solution as the new baseline (a new `report.Standard`, with `d0['db']` = the new solution). Reset all model variables to it; this keeps the cut markups, which is asserted before and after. Then run experiments 1-7 with the same arguments as in `3_Shocks`/`5_Robust`. The experiment functions reset their shocked parameter to the new baseline. `experimentRCMandate` reads `markup` from `M.db`, so its subsidy uses the cut Waste markup.
- κ = 0.1 is the main version; κ = 0.5 and κ = 1 (no markups) are bounds. All three solved.
- The main model is recomputed in the same notebook. It reproduces `results/vMain_shocks` exactly.
- **Recalibrating instead (state `'C'`) was not done.** Because the markup is the calibrated residual, a lower markup cannot be imposed while the base-year data are still matched unless another parameter is freed in the calibration. That would be a model change, not a parameter change like the σ checks.

## Effect of the markup cut on the baseline, 2030 (relative to main baseline)
| share of markups removed | Real GDP (%) | Virgin use (%) | Recycled use (%) | Secondary use rate (p.p.) |
|---|---|---|---|---|
| 10 %  | 1.17  | 1.72  | 1.66  | -0.01 |
| 50 %  | 6.07  | 8.88  | 8.70  | -0.02 |
| 100 % | 12.82 | 18.45 | 18.55 | 0.01 |

Removing markups is a large level shock: output and material use rise by roughly the same proportion, so the material mix (secondary use rate) is almost unchanged.

## Results, 2030 (format as in `sections/app_robust.tex`; columns: experiments 1, 2a, 2b, 3, 4, 5, 6, 7)
```latex
      \multirow{4}{*}{\parbox{2.5cm}{Change in the virgin material throughput (\%)}} & Base & 1.59& 1.41& 0.17& -0.02& -7.49& -2.61& 0.0& 0.02 \\
      & $-10$\% & 1.58& 1.4& 0.17& -0.02& -7.44& -2.59& 0.0& 0.02 \\
      & $-50$\% & 1.54& 1.37& 0.16& -0.02& -7.23& -2.54& 0.0& 0.01 \\
      & No markups & 1.51& 1.34& 0.16& -0.02& -6.96& -2.49& 0.0& -0.0 \\
      \hline
      \multirow{4}{*}{\parbox{2.5cm}{Rebound rate}} & Base & 2.25& 2.11& 82.92& 0.94& --& --& 1.05& -- \\
      & $-10$\% & 2.25& 2.11& 83.72& 0.94& --& --& 1.05& -- \\
      & $-50$\% & 2.25& 2.11& 87.31& 0.93& --& --& 1.05& -- \\
      & No markups & 2.25& 2.12& 92.89& 0.94& --& --& 1.05& -- \\
      \hline
```

## Reading
Markups move the baseline a lot but barely change the results. With a 10 % cut, every entry is within 0.05 p.p. or 0.01 in rebound of the main results, except 2b. Even with no markups:
- The rebound rate for experiment 1 stays at 2.25 and for 2a at 2.12.
- Virgin use under experiment 1 still rises: +1.51 % against +1.59 % in the main results.
- No sign changes, apart from experiment 7 going from +0.02 to -0.00, which is noise around zero.
- The virgin tax becomes slightly less effective (-6.96 % against -7.49 %).
- 2b (plastic) moves 83 -> 93. Its rate is very large because the value benchmark divides by a small number (recycled plastic trades at about 1/7 of virgin), so small changes in the denominator show up strongly.

Markups therefore scale the economy, not the material-substitution margins that drive rebound. Suggested text: the markup is a calibrated wedge that matters for levels (GDP, welfare) but not for the rebound mechanism.

## Notes / caveats
- The markup cut is an unanticipated permanent shock in t0. The new baseline is a transition path, not a steady state, and the experiments are measured against that path in 2030.
- Each pickle is about 65 MB, and `results/` pickles are tracked in git. Consider not committing the 50 % and 100 % files.
- Execution: `jupyter nbconvert --to notebook --execute --inplace 5b_RobustMarkup.ipynb --ExecutePreprocessor.kernel_name=gams46` using the GAMS46 conda env with `PYTHONUTF8=1`. Log: `notes/markup_logs/5b_RobustMarkup.log`.

## Update 2026-11-12: new IO data release
The numbers above are for the previous IO release. On the new release (`IO2019v26_WCGE_GRS`, now the main data), the calibrated markups are other 0.018, man_oth 0.123, man_tex 0.082, man_rub_pla 0.046, man_met 0.045, Energy -0.149, Waste -0.057, constr 0.102, sale 0.133, pub -0.013. Removing markups now raises 2030 GDP by 1.17/6.11/12.95 %, virgin use by 1.89/9.95/21.16 % and recycled use by 1.49/7.82/16.57 % (10/50/100 %); the secondary use rate falls by 0.05/0.26/0.51 p.p. The experiments still barely move (exp. 1 rebound 2.25/2.26/2.27; table in app_robust.tex). Rerunning this notebook on the old model files (`notes/stage4/old/5b_RobustMarkup_oldIO.ipynb`) reproduces the old numbers exactly, so the change comes from the data (mainly the lower sale markup and the less negative Energy markup), not from the code.

# Draft vs. revision plan, 12 November 2026

The whole draft read against `review_september2026/revision_plan_remaining.md` (and its condensed
`revision_plan.html`), both of 11 November. The local copy equals the Overleaf project 6aa7... as of today
(`overleaf.py pull paper --dry-run`: 0 updated, 51 unchanged); it compiles to 84 pp. with no undefined
references. Edits Peter or Thor may have made in the original Overleaf project since the 11 November merge
are not in it. No file under `writing/` was changed.

Line numbers refer to `writing/Material_flows__recycling__and_the_macroeconomy/sections/*.tex` before
the fixes below.

> **Update, later on 12 November: fixed in the draft and pushed to Overleaf.**
> - Welfare framing: intro l. 58 now says the focus is cost-effectiveness rather than welfare and points to
>   5.4.1. app_welfare l. 41 says its ranking agrees with the cost-effectiveness comparison instead of calling it
>   the basis of the policy discussion.
> - "estimate" wording for prices: numerical l. 210, 217, 256.
> - "exactly" / "whatever the elasticity": intro l. 23, results l. 150 and l. 182, conclusion l. 13.
> - Mandate: results l. 296 reports the achieved rate, 31% against the 50% target (vMain_shocks, 2030:
>   26.6% -> 30.8%). l. 298 now attributes the small effect and the LCA contrast to displaced imports of
>   recycled textile (+0.16 kt domestic, -0.14 kt imported, virgin textile unchanged).
> - beta wording (app_calibration l. 33); typo (analytical l. 132); a `\todo` for Peter at the s_L formula in
>   the Prop. 2 proof.
>
> Everything else below is still open.

---

## Summary

Rasmus's part of the plan is in the draft: the price-ratio benchmark, the cost of improvement, the
sigma and psi sweeps, EV, matched intensity, markups, the base-year check, single-year figures, and a first
text pass on (1). The coauthor-owned parts have not started. In **(2) Data** only "estimate" -> "calculate"
and the 2019/2020 base-year sentence are done. **(3) The analytical model** is unchanged. The new framing has
also left a few internal contradictions (analytical l. 19, app_welfare l. 3/41, conclusion l. 5).

---

## (1) Text

| ID | Plan action | Status in draft |
|---|---|---|
| R2-1, R4-1 | Rewrite the 1.2 defence; positive analysis; pointer to EV appendix | **Partly.** intro l. 58 adds "positive rather than normative" and the pointer, but l. 56 keeps the defence R2 rejected ("Such assessments are very difficult to make ..."). The pointer does not say the taxes' positive EV is a terms-of-trade artefact (the conclusion l. 9 does). |
| R1-M4a | Drop "cost-effective"/"efficient" | **Done** in abstract/intro. "well-designed circular economy policies" remains (intro l. 7; REVISION_PLAN C1 flagged it). |
| R1-M4c | One sentence on scope (fiscal incidence, resource security) | **Half.** Resource security is covered in intro l. 58; fiscal incidence and revenue are not mentioned anywhere. |
| R5-8 | Inefficient recycling markets as an extension | **Done** (conclusion l. 15). |
| s* decision | Keep (as "social cost needed to justify") or drop | **Open.** intro l. 58 and app_welfare l. 6/11/32 use "social cost", which Peter wants to avoid. |
| R4-2a | Materials aggregator, one sentence | **Done** (analytical l. 7). |
| R2-4c | Rename, motivate asymmetry | **Done** (renamed; l. 21 motivates it logically, not from the data as the plan suggested). |
| R2-4b | Reduced form of closed-loop recovery; pointer to c | **Done** (analytical l. 21). |
| R2-4, R5-7 | Sharpen the differences from energy rebound, early in section 1 | **Done** (intro l. 11, l. 25). Peter's sharpening pass is pending. The claim "energy efficiency substitutes capital for energy" may be contested: Saunders-type models treat it as energy-augmenting technical change. |
| R5-1, R4-3 | Engage, not just cite | **Thin.** Fullerton-Ta: one sentence (intro l. 23) and a "cf." (results l. 120). Lemoine: one clause. Gillingham: in a citation list. Dasgupta-Heal and Fullerton-Kinnaman: one clause each (intro l. 35). |
| R5-5 (text) | Lead with "elasticity sets the size, cost share sets the sign" | **Done** (results l. 3, l. 180). The proposition part is in (3). |
| R5-6, R5-3, R2-4d | Present 5.3.2; tone down resource security in section 1 | 5.3.2 **done**. Tone-down **open**: intro l. 3, l. 39 and conclusion l. 5, l. 17 are unchanged. |
| R5-4 | Answer factually (CGE has Frisch 0.1); P decides on the analytical side | **Open.** "Frisch" appears nowhere. numerical l. 14 only says households choose labour supply. analytical l. 125 still frames backfire as "easier to substitute between labor and materials" with fixed labour (l. 59). |
| R1-M3 | Check the text says sweeps are joint | **Done** (results l. 160). |
| R2-5b, R5-9 | Standard CGE except materials; single year | **Done** (numerical l. 12; results footnote l. 71). Tying the theory to 5.3 waits on (3). |
| R2-5c | Monopolistic competition | **Done**, beyond a footnote (numerical l. 20 + appendix table). |
| R2-5d | GreenREFORM paragraph | **Open.** Only footnote l. 248 ("more complex ... over 50 sectors"). **Caution:** app_data l. 13 cites "GreenREFORM's existing waste module (KruseAndersen2020)". The plan's draft wording "GreenREFORM has no material, waste or recycling block" would contradict our own footnote, so the paragraph should say what that module lacks. |
| R4-4 | Future research | **Done** (conclusion l. 15); the plan still lists "to confirm". It does not mention investment in recycling capacity (R2-5b). |

## (2) Data

| ID | Plan action | Status |
|---|---|---|
| R1-M1 | Thor's table; "virgin at the margin"; replace footnote 14 | **Open.** Footnote (data l. 22) is unchanged. |
| R1-M1a | Replace "primary natural resources"; soften geopolitics | **Open.** abstract l. 4; intro l. 3, l. 5, l. 56; framing at intro l. 3, l. 39. |
| R1-M1b | Embodied-content sensitivity (contingent) | **Open.** |
| R2-2, R2-2a, Peter A1 | Section 4 paragraph: positive/negative waste prices; positively priced scrap is R; foreign treatment priced as domestic | **Open.** Only the old footnote (data l. 53). intro l. 15 says "primary waste has a negative market value", which must be squared with A1. **This matters more now:** the new central mechanism rests on the avoided treatment cost of metal being "two to three times the recycled material price" (results l. 152), and part of that cost is the residual sector-specific service (numerical l. 89-93, l. 243). R2 will ask why firms pay that much to treat waste that sells as scrap. |
| R2-7 | "estimate" -> "construct" | **Partly.** data.tex says "calculate", but numerical l. 210 ("price estimates") and l. 217 ("estimated material prices") remain. |
| R2-7a | Price ratio in neighbouring years; rerun if it moves much | **Open, and the data already answer it** (`writing/.../python/PricesByYear.xlsx`): metal p_R/p_V = 1.05, 0.75, 1.46, **0.98 (2019)**, **0.60 (2020)**, 0.59, 0.55, 0.47, 0.50 for 2016-2024. The 2020 ratio is the 9-year median, but far from 2019, the IO base year, and from every pre-2020 year. 2020 has the lowest recycled metal price in the series. Recycled plastic is lowest in 2018-19 (0.09 vs 0.15 in 2020), right after the 2017 reorganisation R2 mentions. data l. 98 calls plastic prices "fairly stable over time", which the panel does not support for the recycled series. By the plan's own rule, the rerun is triggered, and experiment 1 is in effect a metal experiment. |
| R2-2b | Fixed export/landfill shares as a limitation | **Open.** Landfill is justified by regulation (numerical l. 239); the export share (l. 87) is never called a limitation. |

## (3) Analytical model

All **open**: the model, Props 1-2 and the proofs are as in the ReStud version.

- Cost of improvement (R2-4a, R4-2, R5-2, R2-5a); sign and size results (R5-5); calibrated counterpart and
  threshold (R2-6); leisure margin or rewording of Prop. 1 (R5-4); externality decision (C1).
- **Contradiction now in the paper:** analytical l. 19 says unrecyclable waste is disposed of at no cost
  "as this is inconsequential to the material rebound effect". intro l. 11/25 and results l. 152/182 say the
  avoided treatment cost decides the sign, and results l. 152 adds that the analytical model "does not contain
  this channel".
- **Heads-up for Peter (quick derivation, worth checking).** Take the current model and let raising kappa by
  dkappa cost c*p^R per extra unit of scrap (c = 1 is private break-even, as in 5.2). Then
  dR^V/d(dkappa) = phi*R*((1-c)/eps - 1), so backfire ends at c* = 1 - eps, strictly below break-even.
  Adding a disposal cost p^W pushes c* towards 1 but not past it. The CGE gives c* = 1.02, so the extension
  alone will not deliver "backfire ends at private break-even". The text will have to name what closes the
  gap in the CGE: elastic export demand and capital accumulation (cf. the base-year mechanism, app_robust
  l. 277), or the price effect of extra recycled supply on other users.
- **For R2-6.** Since eps = s_L/sigma (app_proof), Prop. 1 gives backfire iff sigma > s_L
  (= 1 - material cost share). This is a sharper Prop. 2 that signs the sigma<1 case (R5-5) and gives the
  threshold R2-6 asks for. "Leaves the sign open" (results l. 180; "silent", intro l. 25) will read as
  avoiding the question. The calibrated threshold depends on the mapping. With R as materials only, the cost
  share is about 7% in metal products (app_robust l. 271), so the threshold is about 0.93 > sigma_z = 0.64:
  the calibrated analytical condition would predict no backfire where the CGE finds 2.25. With R as the
  service-material aggregate, as 5.3.1 implies, the threshold is much lower.

## (4) Figures, tables, numbers

| Item | Status |
|---|---|
| Single-year figures | **Done** (all section 5 figures are 2030). |
| Number consistency | Spot-checked against `notes/stage2/*.csv` and `notes/stage3/*.csv`. Welfare table, matched-intensity table, sigma numbers (1.61/3.22, 2.13/2.42) and the c* range (0.95-1.05) all match. **Two stale cells** left over from the 12 Nov hand edits (`notes/stage4/edit_numbers_newIO.py`): virgin-supply table psi=1, c=0 shows **1.00**, CSV gives **1.01** (1.0059), also in the text at results l. 223; psi=2, c* shows **1.02**, the CSV interpolation with the script's own `cstar()` gives **1.01** (1.0149). |
| R2-6 marker in sigma figure | **Open** (needs (3)). |
| Subsidy EV point at 0.5 | Not shown in the paper, so nothing to document. |
| Candidate runs | (i) other-year price ratio: triggered (see R2-7a); (ii) embodied content: open/contingent; (iii) revenue column: not done; (iv) endogenous waste allocation: not done; (v) markups: **done**. |

## Decisions still open

1. s*: keep or drop, and the word "social cost" (intro l. 58, app_welfare).
2. Externality in the analytical model: the plan suggests dropping it. The html phrases it as "we don't focus on welfare, but only cost-effectiveness", which sits oddly with dropping "cost-effective".
3. Leisure margin vs. rewording Prop. 1 (R5-4).
4. Confirm dynamics and material stocks for a later paper (R4-4).
5. Whether to rerun with another year's price ratio (R2-7a); the data say the metal ratio moves a lot.
6. Ownership of (1): the md says Peter first, the later html says Rasmus first. The html matches what happened.

## Not in the plan: errors and inconsistencies found while reading

1. **app_proof l. 90, 94: wrong exponent.** The closed form for s_L should use rho/(1-rho) = sigma - 1,
   not 1/(1-rho) = sigma. Verified numerically (sigma = 0.5: true s_L 0.512, printed formula 0.672,
   corrected 0.512). The Cobb-Douglas limit also fails with the printed exponent. The proof's conclusion is
   unaffected.
2. **app_welfare vs. the new framing.** l. 3 ("allowing the instruments to be ranked by what they cost") and l. 41 ("dominates ... This is the basis for the policy discussion") contradict intro l. 58 ("we do not rank instruments by welfare"). The conclusion now bases its ranking on output cost (5.4.1). l. 41 also ranks on EVs that l. 39 calls terms-of-trade artefacts.
3. **app_welfare l. 37:** at c=1 "virgin use is unchanged, so the improvement is then beneficial at any social cost". The table row (l. 27) shows +0.6 kt and s* = 552.
4. **conclusion l. 5:** "the material rebound effect results from poorly targeted instruments". In the results, the backfire comes from costless technology, and the instruments barely move virgin use. l. 9 "Our policy recommendation" sits uneasily with "positive rather than normative"; it could be phrased as conditional on the objective.
5. **app_benchmark l. 26-27:** "the one-for-one convention ... understates the rebound rate". This is false for experiment 3 (0.98 vs 0.94). A larger benchmark pulls the rate *towards one* from either side, which the paragraph's own "how far the rate lies from unity" already implies.
6. **"exactly" / "whatever the elasticity"** at intro l. 23, results l. 150, conclusion l. 13, results l. 182. The coauthor removed exactly these words from the abstract on 12 Nov, and c* ranges from 0.95 to 1.05 across sigma.
7. **intro l. 50:** recovered scrap displaces less than a tonne "because the two are imperfect substitutes". The reason is the relative price (MRS = p_R/p_V < 1), as app_shocks l. 19 and results l. 43 say.
8. **results l. 95 vs l. 104:** recycled textile falls "as the economy substitutes towards the now cheaper metal, paper, and plastic", but l. 104 says material groups are gross complements (sigma_zm = 0.1, Table ZM).
9. **results l. 296 vs l. 298 (mandate).** One sentence says the subsidy undershoots and domestic supply displaces imports. The next says scale and substitution cancel, and that the LCA contrast is "mainly due to the scale effect". The achieved recycling rate (about 31% vs the 50% target, per the 11 Nov review) is still not reported. The abstract, 5.4.1 and the conclusion rest "do not deliver the cut at any intensity" on an instrument that never reaches its target.
10. **numerical l. 259:** results "not driven by any of our assumptions regarding ... waste generating intensities". 5.3.3 itself says uniform intensities cut the experiment 1 effect from 1.59% to 0.89%.
11. **app_calibration l. 33:** "we assume that we know beta_m ... beta_m = 1". This contradicts the soft target described at l. 54-56 (the same issue the 11 Nov review fixed in numerical.tex).
12. **numerical l. 228:** "Since internal recycling occurs mechanically, our choice of xi_m is not essential". R2-5a quoted this framing, and Table IRE shows the choice moves the rate from 2.16 to 2.38.
13. **results l. 288:** "backfire" is used for the waste tax, although the rate is undefined for price instruments (intro l. 54).
14. Smaller: markup written as kappa (app_shocks l. 57), clashing with the scrap share; "mass preservation (law of entropy)" (app_recycling l. 26); "prodiction" (analytical l. 132); "–-" (analytical l. 85); f_R'' for f_RR'' (app_proof l. 30); "prices variance" (data l. 93); "how efficient waste is treated" (numerical l. 228, app_calibration l. 10); W^{WG} (app_calibration footnote l. 11); "currently"/"For now" (numerical l. 239, app_calibration l. 13, 21, 33).

## Leftovers from the 11 Nov presentation review

- Waste-tax rate missing from the experiment 5 box (results l. 281).
- No headline-number paragraph in the introduction; intro l. 7 does not say the backfire is from *internal* recycling.
- "Two to three times" (results l. 152) is still not shown in any table.
- Table ZMY partly duplicates the joint sigma sweep in the figure (now used for experiments 3 and 6, so it can stay with a sentence).
- Section 3 is still about 12 pages; the overview table has no intensity column.

## Housekeeping

- Unused figure folders `1_figures/Results_Sep26` (85 files), `Results_Sep25` and `Results_old` are still in the project, and so on Overleaf.
- Per the log: delete `main.bbl-SAVE-ERROR` and `main.bcf-SAVE-ERROR` by hand on Overleaf.
- Per the html plan: archive the ReStud version (Thor) and carry these edits into the shared working copy.

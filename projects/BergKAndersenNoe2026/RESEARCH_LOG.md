# Research log

## 2026-09-14 — Stage 0 of the revision (post-reject at ReStud)

Decision letter received (reject, R1 positive, R2/R4/R5 negative; no R3). Overleaf source copied to
`writing/`. Ran Stage 0 of `review_september2026/REVISION_PLAN.md`; full write-up in
`notes/stage0/STAGE0_FINDINGS.md`.

- Value-weighted benchmark recomputed from saved solutions: backfire classification unchanged,
  rates above one rise (exp 1: 1.33 → 1.55).
- Costly technology improvement in exp 3 (`probe_costlyRCEff.py`): rate falls from 0.977 to 0.957
  at break-even cost; metal/paper flip to just below one.
- R2-2 export sign: not a code bug; primary waste has no trade values, treatment fee assumed equal
  abroad, and the positively priced scrap R2 cites is classified as R in our mapping.
- **Found a mass-balance inconsistency in the internal-recycling block** (`wasteGen_ExoIntRC`): the
  ξ shock creates 194 kt of recycled metal without reducing tonnes treated, and pushes ξ above 1
  in two sectors. A project-local corrected block (`py/massBalanceIntRC.py`) recalibrates exactly to
  the 2019 data; under it exp 1 backfire rises to 1.79 (paper benchmark) / 2.32 (value), virgin
  +3.1 % vs +1.4 %.
- Environment: `GAMS46` conda env, `PYTHONUTF8=1`; the stored model pickle carries the old project
  folder name and is patched at load in the scripts (see `probe_costlyRCEff.py`). A solve is ~6 s.

**Afternoon (RKB approved):** corrected block adopted into the library (`gamsWaste.py`,
`ExtProduction.py`, with `intRcEff0`/`intRcCost` for costly internal recycling); published model files
backed up to `data/published_dec2025/`; model rebuilt via `2_CGE.ipynb` (2019 data reproduced exactly,
WTFpar = 0). Shock set to ξ + 0.05 (feasible everywhere; +0.10 is not). `experiments.py::runIRR` now
caps ξ at 1, uses Δexp = −Δξ κ W^G and takes a cost share `c`. All experiments re-run
(`results/vMain_shocks_corrected`); exp. 1: virgin +1.59 %, Rb 1.745 (mass) / 2.245 (value); cost sweep
c ∈ [0, 2] lowers Rb only to 1.52. Note started: `notes/REVISION_NOTE.md`.

**Late morning:** cost share re-defined on the full private gain p_R + p^{W,ext} (`costBase='full'`,
default): virgin use crosses zero at c* = 1.02 (exp 1) / 1.01 (exp 2a) — backfire disappears exactly at
private break-even. Notebooks ported (`notes/stage0/port_notebooks.py`): 3_Shocks rebuilt on
`experiments.py`, 4_Plots regenerated all figures, 5_Robust rerun on the five rebuilt variants (rows in
`notes/stage0/robustness_rows.tex`). Found that robustness check 6 (uniform intensities) never differed
from the baseline data. Overleaf project synced under `writing/` (RKB's `overleaf.py`, git remote).

**Afternoon:** paper edited in `writing/` (compiles, 70 pp.): `Results_Sep26` figures, all seven
robustness tables, five-point shock, appendix C.1/E.1/E.2 corrections, new §5.1.4 "Costly internal
recycling" with the c-sweep table and c* ≈ 1, two invalidated claims in §5.1 rewritten. Fixed
`B1_Data.ipynb` (uniform intensities were never implemented; now a real check, exp. 1 rate 1.42) and
aligned experiment 7's subsidy to the 10 % of the text (3_Shocks had 25 %). Details and open items in
`notes/REVISION_NOTE.md` §5.5–6.

**Stage 2–3 (afternoon):** elasticity sweep (`notes/stage2/elasticity_sweep.py`): rebound 1.36–2.33
over σ 0.1–1.5, c* ≈ 1 throughout — elasticity sets size, cost sets sign. Welfare (`welfare_EV.py`):
EV from lifetime utility, break-even social cost s*; taxes' small positive EV is a terms-of-trade
artefact (export elasticity check). Paper: new §5.1.5 (sigma figure), new §5.3 welfare table, literature
and "what is different" paragraphs in §1.1, conclusion and abstract updated, six references added.
Compiles, 74 pp. Details in `notes/REVISION_NOTE.md` §7.

**14:30:** pushed to Overleaf (`overleaf.py push paper`, 94 files: nine sources, the bibliography, the
`Results_Sep26` figures). `notes/REVISION_NOTE.md` §8 has the full regeneration recipe; §6 lists what
to commit in `CGE_Generator` (nothing committed yet).

Next: closure text (C5), virgin-definition terminology and embodied-content sensitivity (C7),
value-weighted benchmark into appendix E, disposition margins (C8), then a coauthor read of the
new §5.1.4–5.1.5 and §5.3 before any further text work.

## 2026-09-15 — Stage 3: benchmark switch, restructure, two new experiments

Referee-by-referee ownership for the resubmission elsewhere is now in
`review_september2026/responsibilities.md` (merges REVISION_PLAN, action_plan and REVISION_NOTE; no
response letter, no change-tracking against the rejected version). Scripts for everything below are in
`notes/stage3/`.

**The mechanical effect is now substitution-consistent** (R1-M2, R2-3). `py/report.py` computes
Dexp = -(p_R/p_V) * dY_R as the main definition and keeps the one-for-one rate as `Rbv_alt`, so every
experiment and every robustness variant reports both. Experiment 1's rebound rate is 2.25 against 1.74 on
the old convention. The one-for-one convention has its own appendix with the two side by side, making the
point that both benchmarks are negative, so Rb > 1 iff virgin use rises: the benchmark scales the distance
from one and cannot move an experiment across it. Re-ran 3_Shocks, 4_Plots and 5_Robust on the new
reporting (`chain3.py`, 33 min); appendix F rows rewritten from the executed notebook by
`notes/stage3/update_robust_tables.py`, which supersedes the stage-0 version.

**Section 5 restructured.** 5.1 now closes with one merged subsubsection "Costly technological
improvements"; the welfare material moved to its own appendix with a pointer from 5.2; the old
"Robustness" subsection is replaced by 5.3 "What makes recycling backfire?", led by the elasticity result.
Plastic dropped from the experiment 1 rebound panel (its rate is ~60 under the consistent benchmark, since
recycled plastic trades at a seventh of virgin) and reported in the text instead.

**New: upward-sloping supply of virgin materials** (C5, R5) — `virgin_supply.py`, new 5.3.2. Imports are
77-100 % of virgin metal, plastic, rubber and paper use, priced exogenously. Letting
p_V/p_V0 = (X/Xbase)^psi, solved as a damped fixed point, damps the response in both directions:
at psi = 1 the costless case falls from +1.59 % to +1.00 % virgin use and Rb from 2.25 to 1.79, while the
saving at c = 1.5 falls from 0.70 % to 0.45 %. c* is invariant: 1.017 at psi = 0 to 1.015 at psi = 2. That
is exact, not numerical - where virgin use is unchanged the supply rule returns the baseline price, so the
feedback vanishes at the crossing whatever psi is. psi = 0 reproduces the fixed-price model exactly.

**New: policy instruments at matched intensity** (R1-M4b) — `matched_intensity.py`, new welfare-appendix
subsection. Each instrument scaled to a common 1 % (23.1 kt) cut in virgin use. The virgin tax needs
1.24 % and costs 0.017 % of real GDP; the waste tax needs 3.75 % and costs 0.088 %, five times as much,
because the virgin tax meets part of the target by substitution towards recycled material (+0.45 %) while
the waste tax taxes recycled material's waste content too (-3.19 %). The textile mandate and the recycled
subsidy cannot reach the target at any intensity. One point excluded: the subsidy at intensity 0.5 returns
baseline lifetime utility to machine precision, a solver artefact.

Also done: Table 15 retitled (R1-a); section 1.2 now states why three of the four policy instruments have
no rebound rate (R2-3b). Paper compiles at 79 pp.; line endings normalised back to CRLF (the generator
scripts wrote LF, which would have shown every line as changed on Overleaf). Pushed to Overleaf 22:5x,
verified identical on a following dry-run pull.

Next: still open are the C6 dynamics fork, whether the cost of improvement enters the analytical model,
C7 and C8 ownership (both Thor-shaped), R2-5c and the R2-7 wording sweep. Nothing is committed in
`CGE_Generator` yet.

## 2026-11-11
- Replied to Peter's "Forslag til revision efter ReStud": wrote `review_september2026/revision_plan_remaining.md`, listing open referee comments under (1) text [P,R], (2) data [T,P], (3) analytical model [P], (4) figures/tables/numbers [R], with what is already done.
- Next: coauthors agree on the plan; open decisions are $s^*$ vs. "social cost", whether to drop the externality in the analytical model, and confirming that dynamics are left for a later paper.
- Merged coauthor edits from `writing/Material_flows_original/` into `writing/Material_flows__recycling__and_the_macroeconomy/` (three-way against commit 19b0ed0; checkpoint 508c3d4 before merge). Coauthor changes: "estimate"->"calculate" in data.tex (R2-7), "Online appendix"->"Supplementary material" in main.tex, energy-rebound references with full metadata in the bib. Our citation keys renamed to the bib's (Fullerton2020, Fullerton1995, Dasgupta1974). Compiles cleanly. Not yet committed or pushed to Overleaf.
- Markup robustness check (referee: monopolistic competition "plays no role"): new `5b_RobustMarkup.ipynb`. Markups cut by 10/50/100 % as a permanent state-B shock, the solution used as the new baseline, and experiments 1-7 rerun on top. All solved. The cut raises 2030 GDP by 1.2/6.1/12.8 % and virgin use by 1.7/8.9/18.4 %, but the results barely move (exp. 1: +1.58/+1.54/+1.51 % virgin use against +1.59 %, rebound 2.25 throughout). Rows and notes are in `notes/robust_markup.md`; pickles are `results/vRbstMarkup*_shocks`. A state-C recalibration is not possible without a model change, because the markup is the calibration residual.
- Next: decide whether to add the table to app_robust.tex and a sentence in §3.2/§5.3.
- Figures: all time-path figures replaced by 2030 bar charts (4_Plots.ipynb; aggregate merged as "All materials"; IRRall:sums, RCEff:sums and Exp6 panel (a) dropped). Text pass on revision-plan action (1): welfare framed as positive analysis (abstract, intro, results, conclusion), materials aggregator renamed and scrap recovery motivated (analytical), three differences from energy rebound moved into intro, "standard CGE except materials block" framing (numerical), future-work paragraph (inefficient recycling markets, material stocks). Markup robustness added as appendix subsection a:robust:markups. Not committed; Overleaf push blocked pending --force.
- Section 5 restructured: 5.1 costless improvements (new aggregate table of experiments 1-3, one two-panel composition figure), 5.2 costly improvements (with the avoided-treatment-cost mechanism moved from 5.3.1), 5.3 what sets size and sign (sigma, psi, other parameters), 5.4 policy instruments (one 2x2 figure; matched-intensity table moved from appendix G.1 into 5.4.1; G.1 now reports welfare only). New figure design for every data figure (py/figstyle.py, drawn by py/paper_figures.py at print size, LaTeX/Latin Modern text, one colour per meaning: virgin blue, recycled green, total charcoal, alternative orange; palette validated). Point-2 fixes without numbers (experiment 1 is in effect metal; no paper/plastic rates; 2b rate not reported; experiment 3 aggregate explained; mandate subsidy undershoots target and mostly displaces imported recycled textile). Qualified abstract/intro/conclusion (internal recycling backfires; recycling policies barely reduce virgin use). Errors fixed: base year 2019 vs 2020 accounts, stale 1.42/1.74, 5.3.3 summary, psi header, textile import share, beta wording, footnote markers, relative-price sentence, unverified consumption claim. Pushed to Overleaf on 2026-11-12 with no conflicts.

## 2026-11-12
- Pushed the Section 5 restructure and new figures to Overleaf (29 files, no conflicts).
- Khazzoom-Brookes postulate (intro, related literature): the term was used without defining it or citing Brookes. Now Jevons (1865) on coal, Khazzoom (1980) for appliances, Brookes (1990) for the whole economy, and Saunders (1992) naming the postulate and deriving the substitutability condition. Added Brookes1990 to the bib (metadata checked against Crossref). Compiles at 80 pp. Not pushed.
- Intro: rewrote the energy-vs-material rebound comparison. The main-intro paragraph now states the structural difference (energy efficiency substitutes capital for energy; recycling substitutes recycled for virgin materials made from the waste of material use, so availability of recycled materials depends on total material use) and that recovery pays twice. Section 1.1 lists the three consequences; "joint product" dropped (it only describes the constant-rate internal recycling), "income effect" replaced by "scale effect" as in sections 2 and 5. Compiles at 81 pp. (reference list now spills onto one more page). Not pushed.
- Pushed to Overleaf with --force (user's request): intro.tex and bib. The abstract edit made online (dropped "costless", "exactly", "whatever the elasticity of substitution"; added "may") was taken into the local copy first (commit d5fdda1), so it survived; the online deletion of the old intro paragraph is superseded by the rewritten one.
- Figures: dropped orange from the palette (it gave figures 4 and 7 a look of their own, and charcoal meant "total" in figures 6 and 8 but a model variant in figure 7). Model variants are now charcoal, baseline solid with filled markers, alternative dashed with open markers (figstyle.VARIANT_LINES/VARIANT_MARKERS). Redrew TechFuncOfAlpha/Beta (fig. 4) and Sigma_Rebound/Cstar (fig. 7). Pushed to Overleaf.
- Next: the review on Overleaf continues (more figure notes may follow). Still open from the presentation review: table 17 duplicates the joint sigma sweep in figure 7; the waste-tax rate is not stated in the experiment 5 box; the unused Results_Sep26 figures are still in the folder and on Overleaf; s* in the welfare appendix (decision pending); possibly cite Brookes (2000) for the "economically justified" statement of the Khazzoom-Brookes postulate. Coauthor passes (Peter: text and analytical model, Thor: data) follow review_september2026/revision_plan_remaining.md.
- New IO data release and 2020 base year (robustness). The IOdata project was updated to the current Statbank vintage and the GreenREFORM IO batch efterår 2025 (see `projects/IOdata/UPDATING_DATA.md`). This project only uses `IO<t>_WCGE_GRS`.
  - `1_Data`, `2_CGE`, `3_Shocks` now take `v`, `t0` (and `ioName` in `1_Data`) from the calling notebook, like `v` before; the defaults are unchanged (`vMain`, 2019, `IO2019_WCGE_GRS`).
  - `vNewIO` (`N1_Data`/`N2_CGE`/`N3_shocks`): 2019 on the new release (`IO2019v26_WCGE_GRS`). The results are practically unchanged:
    - baseline circular rates differ by at most 0.1 p.p.;
    - the largest change in an experiment effect is 0.02 p.p. (material use) and 0.11 in the rebound (IRRplastic 82.9 → 83.0);
    - all 32 signs and the rebound ranking are the same.
  - `vRbstT` (`T1_Data`/`T2_CGE`/`T3_shocks`): 2020 base year (`IO2020_WCGE_GRS`), so the IO and material-flow data refer to the same year.
    - All signs and the ranking are the same.
    - The virgin-use effects of experiments 1-3 are about 7% smaller (IRRall +1.48% against +1.59%).
    - Rebound: 2.18 against 2.25 (IRRall), 2.05 against 2.11 (metal), and 74.8 against 83.0 (plastic).
    - GDP effects are unchanged.
  - Comparison in `5c_RobustDataVersions.ipynb` (`results/robust_dataversions_*.csv`). Main results, figures and paper are not changed yet.
- Next: decide whether `vNewIO` becomes the main data version, which means rebuilding `vMain` and the robustness variants on the new release and regenerating figures and tables. Also decide whether to add the 2020 base-year check to `app_robust.tex`. Side finding to check: `B1_Data` cell 150 sets `beta = 2` (main: 1), which is undocumented.
- beta = 2 in `B1_Data` (robustness check 6, uniform waste intensities) was dormant in the published version and became active with the 2026-09-14 uniform-intensity fix. It only moved the Uniform row for RCEff (rebound 0.95 vs 0.93) and the mandate (1.09 vs 1.06). Set to 1 like the main version (`notes/beta_check/README.md`).
- **Main version switched to the new IO release** (`IO2019v26_WCGE_GRS`). Everything was rebuilt with `notes/stage4/chain4.py`: data, models, experiments, figures, 5_Robust, 5b, notes sweeps and generated tables. `vMain` now equals the `vNewIO` test run, so `vNewIO` (N1-N3, data, results) has been removed. The previous main results are kept as `results/vOldIO_shocks`. `5c_RobustDataVersions.ipynb` compares old release, new release and 2020.
  - Paper numbers updated: welfare table and text, technology table, cost-sweep table, virgin-supply table and text, matched-intensity table and text, elasticity paragraph, markup table and text. The generated robustness and benchmark tables were rewritten. Most changes are in the second or third decimal (rebound IRRplastic 82.92 → 83.03; virgin tax −7.49 → −7.48). GDP now stays above baseline up to c ≈ 1.5 (was 1.6).
  - Markups: on the new data, removing all markups lowers the secondary use rate by 0.5 p.p. (it was unchanged before), and rebound IRRall is 2.27 (was 2.25). Rerunning 5b on the old model files reproduces the old numbers, so this is a data effect (the sale markup is 0.133, was 0.165). The text in app_robust.tex is adjusted.
  - Bugs fixed in the notes scripts:
    - `run_costsweep_full.py` and `elasticity_sweep.py` weighted Rep's `Δexp`, which has been the value benchmark since the Sept report.py change, by the price ratio a second time. `Rb_value` came out at 3.07 instead of 2.25, and the σ figure plots `Rb_value`. Both now start from `Δexp_mass`.
    - `elasticity_sweep.py` resumes from its csv, so it has to be run on a fresh file after a data change (old file in `notes/stage4/old`).
    - `update_robust_tables.py` also matched the markup table's rows; it now stops at that subsection.
- **Base-year robustness** in the appendix (`a:robust:baseyear`): generated table `sections/tab_robust_baseyear.tex` plus two figures (`Robust_BaseYear_Effects`, `Robust_BaseYear_Mechanism`), all from `py/robust_baseyear.py`, and explanatory text. One sentence and the reference in the robustness overview of results.tex. The paper compiles at 84 pp.
- Not pushed to Overleaf.
- Next: push to Overleaf after review. Optionally name the IO data release in data.tex.
- Pushed to Overleaf (29 files). The push also uploaded two editor leftovers, `main.bbl-SAVE-ERROR` and `main.bcf-SAVE-ERROR`. They are deleted locally, and `overleaf.py` now treats `*-SAVE-ERROR` as a compile artefact. The filter hides them from the clone too, so a push will not remove them from Overleaf: delete them by hand in the Overleaf editor.
- Next: delete the two files on Overleaf. Read the reworded markup paragraph in app_robust.tex. Optionally name the IO data release in data.tex. Items still open from the presentation review (see above). Coauthor passes per revision_plan_remaining.md.

## 2026-11-12 (evening) — Draft read against the revision plan
- Read the whole draft against `review_september2026/revision_plan_remaining.md` and `revision_plan.html`; details with line references are in `notes/review_vs_revision_plan_2026-11-12.md`. The local copy equals Overleaf (dry-run pull), compiles to 84 pp., no undefined references. Nothing under `writing/` was changed.
- Rasmus's share of the plan is in the draft. (2) Data has only "calculate" and the 2019/2020 base-year sentence, and (3) the analytical model is unchanged. Open text items: "primary natural resources" and the resource-security framing; the GreenREFORM paragraph (R2-5d; app_data already cites GreenREFORM's own waste module); the R5-4 Frisch answer; a fiscal-incidence sentence; the fixed export share as a limitation; welfare-ranking statements in app_welfare and the conclusion that contradict "positive rather than normative".
- Found while reading: the exponent in the s_L closed form (app_proof) is wrong (should be sigma-1); analytical l. 19 calls the disposal cost "inconsequential", while sections 1 and 5 say it decides the sign; two stale cells in the virgin-supply table (psi=1, c=0 and psi=2, c* are 1.01 in the CSVs); the R2-7a check: metal p_R/p_V is 0.98 in 2019 vs 0.60 in 2020 (`PricesByYear.xlsx`), so the plan's rerun trigger is met.
- For (3): with a per-tonne improvement cost the current analytical model gives c* = 1 - eps < 1, and Prop. 2 can be sharpened to "backfire iff sigma > s_L".
- Next: coauthor decisions (s*, externality, labour margin, R2-7a rerun); fix the errors listed in the note; Peter's and Thor's passes.

## 2026-11-12 (late evening) — Fixes before the coauthor pass
- Welfare framing: section 1.2 now says the paper's focus is cost-effectiveness rather than welfare (the model has no environmental damages) and points to the matched-intensity comparison in 5.4.1. The welfare appendix no longer calls its ranking the basis of the policy discussion; it says the ranking agrees with 5.4.1.
- Prices: "estimate(d)" replaced in numerical.tex (three places).
- c*: "exactly" and "whatever the elasticity" softened in the intro, 5.2, 5.3.1 and the conclusion (c* is 0.95-1.05 across sigma).
- Mandate (exp. 6): the text reports the achieved recycling rate, 31% against the 50% target (vMain_shocks, 2030: 26.6% -> 30.8%). It now attributes the small effect and the LCA contrast to displaced imports of recycled textile (+0.16 kt domestic, -0.14 kt imported, virgin textile unchanged) instead of scale vs. substitution.
- Smaller: beta described as a soft target in app_calibration; typo "prodiction"; a `\todo` for Peter at the s_L formula in the Prop. 2 proof (the exponent should be sigma-1).
- Compiles at 84 pp. The Hfootnote.1 hyperref warning predates these edits (same warning when HEAD is compiled). Committed and pushed to Overleaf.
- Next: Peter checks the Prop. 2 note. Open decisions and remaining items are in `notes/review_vs_revision_plan_2026-11-12.md`.

## 2026-11-12 (night) — Draft moved to the shared Overleaf project
- Pushed the fixes to the separate project (6aa7..., 8 files). Then replaced the contents of the coauthors' shared project https://da.overleaf.com/project/66f6a0c95234298b663ddf58 with the draft (`overleaf.py push shared --force`: 124 files updated, 1 deleted, a stray `python/__pycache__/*.pyc`).
- Before the overwrite, the shared project (last version 11 Nov 12:25, labelled "RESTUD (+ en smule)") was identical to `writing/Material_flows_original/`: all 238 files compared, whose coauthor edits were merged on 11 Nov. Nothing unmerged was lost, and that version remains in Overleaf's history.
- Both Overleaf projects now match the local folder (dry-run pulls: 0 changes).
- `overleaf.py`: second target `shared`, same folder, with its own clone, URL and push record under `exports/git-shared*`.
- Pushed `data-vintage-2026` to GitHub (new branch on origin).
- Next: decide whether the shared project replaces the separate one as the sync target in CLAUDE.md, which still names 6aa7.
- Decided: the separate project stays the default. CLAUDE.md now says how to reach the shared project (`pull shared`, `push shared`).
- Merged `data-vintage-2026` into `main` (fast-forward), pushed `main` to GitHub and deleted the branch locally and on GitHub. `PKA`, `Peter` and `version-0.1.0` stay on GitHub.

## 2026-11-16 — Literature review and section 5 pass
- Section 1.1: the contribution is now stated twice (after the energy-rebound strand, and in a closing paragraph) instead of after each strand.
- Section 5, intuition. Diagnostic runs of experiment 1 at c = 0, 1 and 1.5 (vMain, 2030) show how the backfire works:
  - Costless case: real GDP +0.08%, but metal products +1.4% in output and +2.7% in virgin metal use (the industry uses 71% of virgin metal).
  - 71% of domestic recycled metal is exported in the baseline; exports absorb 84% of the extra scrap at c = 0 and 96% at c = 1 (price of recycled metal about -1%).
  - At c = 1 the cost of material use is unchanged, metal products +0.03%, virgin use unchanged; at c = 1.5 metal products -0.7%.
  - So the sign follows the net private return through the cost of material use, and the rebound rate is one (not zero) at break-even because the scrap leaves through exports. The text in 5.1, 5.2 and 5.3.1 says this now; "the substitution effect dominates" is gone.
- Waste tax: one explanation (same tax per tonne on virgin and recycled, recycled is cheaper, so its price rises by more); "may backfire" dropped.
- Figures and tables: figure 7 is now the change in virgin use against c, by sigma and by psi (`Cost_Sigma.pdf`, `Cost_Psi.pdf` from `py/paper_figures.py sigma`); `Sigma_Rebound.pdf` and `Sigma_Cstar.pdf` removed. The virgin-supply table moved to appendix E. The matched-intensity table has one mandate row. Figure 8 no longer sits on a page of its own.
- Cuts: expected-effect paragraph to a footnote, experiment 2, 5.3.2, 5.3.3 (the ratio caveat moved to appendix H), policy text. Section 5 is about 11 pages (was 12.5); the paper compiles at 83 pp.
- Not committed, not pushed. The shared Overleaf project has edits from 13 Nov (abstract, intro l. 5 and l. 11, results l. 3) that are not in the local copy: merge by hand before pushing, do not `pull shared`.
- Next: decide how to treat the export of scrap in the framing (intro l. 25, conclusion, rebound benchmark); the rest of the user's list.
- Section 3 restructured into five parts (overview; materials in production; waste generation and internal recycling; solid waste management; calibration). 12 pages -> about 7; the paper compiles at 82 pp.
  - New: a paragraph on trade (fixed foreign prices, imperfect substitution, export demand), a table of key elasticities (`t:CGE:elasticities`, values read from `vMain2019CGE`), the two private returns read off eq. `eq:WGD:pWn`, and a GreenREFORM paragraph for R2-5d with a `\todo` to check its wording.
  - Moved to the new appendix B `sections/app_model.tex`: the full production nest (old figure 1), the CET and CES equations, the derivation of the cost of external waste management, the waste-management nest and the treatment-fee equation. All labels are kept. The later appendices shift one letter.
  - Figure 1 is now one tree (`1_figures/CGE_productionNestMain.tex`: top nest plus services and materials); `CGE_productionNestZYM.tex` removed. The recycling-technology figure shows the marginal yield only, two half-width panels (`py/paper_figures.py tech`).
  - Calibration is one paragraph per block (identified / assumed); the details were already in appendix C.
- Open: sources for the elasticity values are not stated anywhere in the paper; the sector count is left to section 4.
- Dropped again from section 3.5 (user's decision): the GreenREFORM paragraph and the elasticity table. R2-5d is open again; the elasticity values are stated only where they are varied (section 5.3, appendix H).
- Pushed to the separate Overleaf project (`push paper`: 12 files updated, 3 deleted, no conflicts). Not pushed to the shared project, which still has the 13 Nov online edits that are not merged locally. Not committed.
- Shared Overleaf project: the three online edits of 13 Nov (abstract, intro l. 5 and l. 11, results l. 3) were merged into the local copy by hand, then the user ran `push shared --force` (12 updated, 3 deleted). The shared project matches the local folder. The separate project lacks the three merged edits. Not committed.
- Next:
  - Decide how to frame the export of scrap (intro l. 25, conclusion, the rebound benchmark): at break-even 96% of the extra recycled metal is exported, so the rate is one rather than zero.
  - `push paper` to bring the separate Overleaf project in line (three files behind).
  - Still open: R2-5d (GreenREFORM), sources for the elasticity values, the resource-security tone in intro l. 3 and l. 39, "cost-effective" back in the abstract (R1-M4a), section 4 not yet reviewed for length (option: move calibration there).

## 2026-12-07 — Draft read ahead of the new experiment design
- Read the draft (local copy equals the shared Overleaf project; the separate project is 13 files behind) and the code behind experiments 1, 2 and 6. Nothing under `writing/` or `py/` was changed.
- Proposed by Rasmus: internal-recycling experiment per material (metal, plastic, paper) instead of experiment 1; costly improvement for metal only; cost booked as a deduction from the firm's own result instead of purchases of waste services; mandate with an endogenous subsidy and a target equation, starting at 31%.
- Found in `py/WasteFiles/gamsWaste.py`, `E_pW` of `wasteGen_ExoIntRC`: the recovered scrap is valued at `p[t,n]`, the price of the waste-generating input, where `p[t,nn]`, the recycled material price, is meant. In the 2030 baseline of `vMain2019CGE` this overstates the private gain per tonne recovered by 8% in metal products, 40% in `other`, 10% in `pub`. Not fixed yet; a fix needs a recalibration.
- Also noted: `pWext` is 15-65 DKK/kg for metal in several sectors and 119 DKK/kg for plastic in metal products, against a recycled metal price of 2.9 DKK/kg. `report.getRealGDP` sums `p*qS` over sectors (gross output). Adjustment costs enter `divd` only, not goods-market clearing.
- Next: decisions on the points above; then fix `E_pW`, recalibrate, and rerun.
- Decisions (same day):
  - Internal recycling is shocked per material (metal, plastic, paper) through the product kappa*xi, the same number of points for each; experiment 1 is dropped. The costly improvement is for metal only.
  - The cost of the improvement is deducted from the firm's result (numeraire value, as adjustment costs are) in the main variant; purchases of waste services become a robustness line. c = 1 is presented as the run that isolates the substitution effect: dV(c) = S + (1-c)K, where the factor (1-c) is by construction and S close to zero is the finding (the scrap is exported). A sweep over the export demand elasticity of recycled metal replaces the sigma panel.
  - Mandate: endogenous subsidy with a target equation, starting from 31%; a shadow-price version without a subsidy alongside.
  - The residual waste service keeps following waste sent to treatment in the main specification. A variant where it follows generated waste is a robustness row.
  - "Real GDP" in the tables is renamed real gross output.
  - Write-up of the three checks, equations next to code: `notes/prerun_findings_2026-12-07/index.html` (published as a private artifact).
- Price index in `E_pW` fixed (`p[t,n]` -> `p[t,nn]`, `py/WasteFiles/gamsWaste.py`), on branch `fix-pW-price`. Working changes were committed first (fced3b2).
- Main model recalibrated (`notes/stage5/recalib.py 2_CGE`). The new baseline satisfies eq. (WGD:pWn) with the recycled price to 1e-15; the old one misses it by up to 0.18 (1.8 DKK/kg). The baseline itself barely moves, as the share parameters absorb the change: virgin use in 2030 is 2314.4 kt (2314.2 before), and the markup in metal products is 4.1% (4.5%).
- Note for comparisons: a model pickle loads its database from `data/` by name, wherever the pickle sits. To compare with an old baseline, unpickle the old `*_db` file directly.
- All seven models recalibrated after the fix (`notes/stage5/recalib.py`; main, A_H, A_L, B, C_H, C_L, T). Not committed yet.
- Old experiments 1 and 2a on the new baseline, same experiment code (`notes/stage5/exp1_after_fix.py`, csv beside it). Experiment 1: virgin use +1.31% at c = 0 (was +1.59%), rebound rate 2.03 (2.25); -0.17% at c = 1 (+0.02%), rate 0.87; c* = 0.89 (1.02). Metal only: +1.16%, rate 1.91, c* = 0.88. So S = -0.17% and K = 1.48% in dV(c) = S + (1-c)K.
- Treatment fees and the residual waste service (base year, all sectors): tracked waste treated abroad 1,504 kt, fees imputed 9.7 bn DKK, residual -9.2 bn, so 0.3 DKK/kg actually paid; treated at home 660 kt, fees 4.6 bn, residual 21.5 bn, 39.6 DKK/kg. Tracked waste from domestic sources is 17% of the 12 Mt in `sizeWTD` (`domWasteGenShare`, 1_Data cell 83, unused). Avoided cost for metal in metal products: 0.12 x (6.8 + 147) = 19 DKK/kg.
- The fee vector (`pWTD` tab) is table 2 of Copenhagen's Ressource- og Affaldsplan 2030, bilag 5 (15 May 2024): 2023 unit prices for household waste, collection plus treatment. Metal 8,218 - 1,411 = 6,807; plastic 5,463 + 2,509 = 7,972; textile 17,038 + 2,746 = 19,784 DKK/tonne. Treatment alone is negative for metal, paper and cardboard. The paper calls it a price vector for treatment.
- Open: redesign of external waste costs (collection per tonne on all tracked waste, treatment price by destination, the rest of the payment to the waste sector as an ordinary input). With a private gain of 2-4 DKK/kg instead of 22, the linear form above puts the costless rebound rate near one, so the backfire result may not survive.

### 2026-12-07 (cont. 2): robustness variants, per-material shocks, pure mandate

- Firm shares stay at the official key figures (decision). `notes/stage5/patch_fees.py` applied to `A1`, `B1`, `C1`
  (`AL1`, `CL1`, `T1` are wrappers); all six data notebooks and six models recalibrated (exit 0). The split between
  fees and the general waste service is the same in the five 2019 variants as in the main version.
- `experiments.runIRR(..., on='product')`: κξ + Δ in every sector with internal recycling of m (through ξ = κξ/κ, so ξ
  exceeds one in two sectors for metal and one for paper; read as a higher κ).
- `experiments.runRCMandate(..., instrument='subsidy'|'shadow', init=...)`: target for `WTD_r`, met by endogenous `tauS`
  on the treatment firm's recycled output or by a shadow value `WTD_shadow` in its recycling choice (no subsidy, cost
  in the fee). Block in `gamsWaste.wasteTreatment(mandate=True)`, active once `experiments.addMandateSymbols` has added
  the symbols. Two traps: module groups are cached and adjusted after initialisation, so the new variables are appended
  to the existing groups (rebuilding them makes the model non-square); an emptied set is not written over a non-empty
  one on merge, so the records are cleared explicitly. Old PE subsidy version kept as `runRCMandateSubsidyPE`.
- `3_Shocks.ipynb` ported (`notes/stage5/port_shocks.py`) and run; keys: `IRRmetal`, `IRRplastic`, `IRRpaper`,
  `IRRmetal_c0.5/1.0/1.5`, `RCEff`, `taxVirgin`, `RCmandate` (subsidy, 50%), `RCmandateShadow`, `RCmandatePath`,
  `taxWasteGen`, `subsidyRecycledInputs`. `IRRall` is gone, so `4_Plots`, `py/paper_figures.py` and `5_Robust` need
  porting before they run. "Real GDP" relabelled "real gross output" in the table code.
- 2030 results: metal κξ+5: expected −54.6 kt, virgin +0.227%, rebound 1.10, gross output +0.027%; c = 0.5: 1.01;
  c = 1: 0.92 (−0.182%); c = 1.5: 0.84. Plastic: expected −0.2 kt, rebound 3.65. Paper: expected −0.6 kt, 0.94.
  Mandate textile 26% → 50%: subsidy rate 55% of the recycled price, or shadow value 1.4 DKK/kg with the fee up 0.7%;
  virgin use +0.002% / +0.001%.

**Next.** Decide whether plastic and paper stay as experiments given their size; port `4_Plots`, `paper_figures.py`,
`5_Robust` (+ σ/ψ sweeps for metal, export-elasticity sweep); rewrite results 5.x and `app_shocks.tex`.

### 2026-12-07 (cont. 3): downstream port and robustness rerun

- Plastic and paper stay as separate experiments (decision). `notes/stage5/port_downstream.py` ports `4_Plots`,
  `5_Robust`, `5b_RobustMarkup`, `5c_RobustDataVersions`, `py/paper_figures.py`, `py/robust_baseyear.py` to the new keys
  (provisional numbering 1a metal, 1b plastic, 1c paper, 2 RCEff, 3 virgin tax, 4 waste tax, 5 mandate, 6 subsidy).
  All ran: `3_Shocks`, `A3/B3/C3/T3_shocks`, `4_Plots`, `5c`, `5b`, `5_Robust`, both figure scripts. Two fixes on the way:
  `5c` compares only rows shared with the previous data release; the baseline reset in `5b` skips variables that the
  saved baseline does not have (the mandate's target and shadow value). `runRCMandate` steps towards the target if the
  direct solve fails.
- Robustness, metal experiment (base: virgin +0.23%, rebound 1.10): σ virgin/recycled 2–4: 1.12–1.07; σ across
  materials: 1.09–1.12; σ domestic/foreign: 1.10; σ materials/services 0.35–0.95: 1.03–1.16 (virgin +0.07% to +0.39%);
  uniform waste intensities: 1.00 (virgin −0.01%); β: 1.10; markups cut to zero: 1.09. The check on the assumed internal
  recycling efficiency (±10 points) is now identical to the base by construction, since the shock is to κξ.
- The robustness tables still print a rebound rate for the mandate column (1.14); the paper does not use one.
- Co-author summary page: `notes/changes_2026-12-07/index.html`, published privately.

**Next.** Rewrite results 5.1–5.3 and `app_shocks.tex`; update experiment labels in the LaTeX table headers
(`robust_baseyear.py`, `5_Robust` tables); decide whether to drop the κ/ξ-split robustness table; rerun the σ/ψ sweeps
for metal, add the export-elasticity sweep, the matched-intensity table and the welfare appendix; push to Overleaf.

### 2026-12-07 (cont. 4): variants for the general waste service (written, not run)

- Decision: three variants for the 22.9 bn DKK of payments to the waste industry beyond per-tonne fees. `vMain`
  (ordinary service input) is the optimistic case and not the intended baseline; `vTiedGen` (Leontief per tonne of
  tracked waste generated, before in-house recovery) is the candidate baseline; `vTiedExt` (per tonne sent to
  external treatment) is the draft's form. A fourth, other materials in the nest, is designed only.
- `notes/stage5/patch_tied.py` applied: switch `tiedWaste` in `1_Data`, flag `tiedGen` in the waste blocks, wrappers
  `G*` and `X*`. Model text unchanged with the switch off. Nothing run.
- Co-author pages: `notes/changes_2026-12-07/index.html` (long, published privately) and `changes_short.html`.

**Next.** `notes/stage5/PLAN_general_waste_service.md`: calibrate and run the two tied variants, compare, choose the
baseline, then the light form of the fourth variant.

### 2026-12-08: four variants for the general waste service, calibrated and run

- Fourth variant coded in its light form (`notes/stage5/patch_oth.py`, switch `tiedWaste = 'othermat'`, wrappers `O1/O2/O3`,
  version `vTiedOth`): the general service is a Leontief input per unit of other manufacturing goods used (`man_oth`,
  domestic and imported), which stay in the service branch. Its cost enters the price of those inputs through `pW`
  (set `dWTyOth`, added to `dWSn`), its demand follows their quantity. Not tied: the waste industry's own use and
  exports. Coefficients: 0.42 DKK per DKK in metal and in rubber and plastic manufacturing, 0.15 public sector,
  0.12 trade, 0.05 households, 0.03 or less elsewhere.
- `vTiedGen` and `vTiedExt` do not calibrate with five steps (negative CES base in the material nest, sectors `other`
  and `Energy`). `2_CGE` now reads `nCalibSteps` (default 5); `G2_CGE` and `X2_CGE` set 25, and both calibrate.
- Checks: payments to the waste industry equal the data in all four. `pWext` for metal in 2030 is 0.08 to 2.7 DKK/kg
  in `vMain`, `vTiedGen`, `vTiedOth`, and 19 (metal manufacturing), 13 (other services), 61 (public) in `vTiedExt`.
  In `vTiedGen` the service costs 12 DKK per kg generated in metal manufacturing, 35 in the public sector, 23 in
  rubber and plastic, against a recycled metal price of 2.9.
- Comparison (`notes/stage5/compare_tied.py`, csv beside it), 2030, order `vMain` / `vTiedGen` / `vTiedExt` / `vTiedOth`:
  metal rebound 1.10 / 1.08 / 1.76 / 1.10; break-even cost share 0.55 / 0.55 / 1.01 / 0.55; plastic rebound
  3.7 / 2.7 / 37 / 3.6; virgin tax, virgin use -8.5 / -7.2 / -7.3 / -8.5 % and recycled use +6.0 / +2.9 / +3.6 / +6.0 %;
  waste tax, recycled use -18.5 / -6.7 / -9.1 / -18.5 %; subsidy to recycled inputs, recycled use +13.1 / +1.6 / +2.0 /
  +13.1 %; mandate subsidy rate 55 / 71 / 172 / 54 %.
- Reading: `vTiedOth` reproduces `vMain` to the second decimal. `vTiedGen` agrees on internal recycling but damps
  substitution between virgin and recycled inputs in the policy experiments, since the tied cost is several times the
  material price. `vTiedExt` alone gives a metal rebound well above one.

**Next.** Choose the baseline (the rule in `PLAN_general_waste_service.md` points to `vMain`, with the other three as
one robustness table); then rerun `3_Shocks` to `5_Robust` if the baseline changes, rewrite 5.1 to 5.3, the shock
appendix and the general service paragraphs in B.2 and D.2.

### 2026-12-08 (cont.): baseline chosen for the general waste service

- Decision: `vMain` is the baseline and `vTiedExt` the other extreme; `vTiedGen` and `vTiedOth` are not used in the
  paper. `vMain` is presented as the assumption that the general service pays for waste unrelated to the tracked
  material groups, which gives a conservative estimate of the rebound effect. No reruns are needed, since the figures
  and robustness runs already use `vMain`.
- A further variant was discussed and not built: the general service as a sixth branch of the material nest. We expect
  it to stay close to `vMain`.
- Draft (local only, not pushed): new subsection `a:robust:wasteservice` in `app_robust.tex` with
  `1_tables/tab_robust_wasteservice.tex` (generated by `notes/stage5/table_tied.py` from the comparison csv); framing
  sentences in `app_model.tex` (B.2), `app_calibration.tex` and `numerical.tex`.
- The local draft differs from the Overleaf project `paper` in 15 files (dry run); not pulled.

**Next.** Rewrite results 5.1 to 5.3 and `app_shocks.tex` for the new experiments, with a reference to the new
subsection in the paragraph on other parameters; update experiment labels in the robustness tables; check the Overleaf
differences before pushing.

### 2026-12-08 (cont. 2): plan for the rewrite of section 5

- New structure from the co-authors: 5.1 technology shocks, 5.2 policy instruments, 5.3 robustness (short, only what
  moves results). Plan in `notes/stage5/PLAN_section5_rewrite.md`; nothing rewritten yet.
- Check across the robustness versions: uniform waste intensities (`vRbstB`) move results as much as the candidates
  named so far (metal rebound 1.00; waste tax, recycled use -0.6 against -18.5%). `vRbstA_L` and `vRbstC_L` result
  files are from spring and lack the new experiments.

**Next.** Settle the open points in the plan, then the runs listed there.

### 2026-12-08 (cont. 3): first draft of the new section 5

- Runs (`notes/stage5/sec5_runs.py`, csv files `sec5_*.csv` beside it), metal experiment, 2030:
  cost share 0 to 1.5 in `vMain`: rebound 1.10 to 0.84, one at about 0.55; in `vTiedExt`: 1.76 to 0.65, one at about 1.0.
  Elasticity materials against services 0.35 / 0.95: 1.03 / 1.17; all lines meet at c = 1 (virgin use -0.18%).
  Material-service aggregate against other factors 0.35 / 0.9: 1.09 / 1.10. Both jointly 0.1 / 1.5: 0.96 / 1.30.
  Supply elasticity of virgin materials 0.5 / 1 / 2: 1.07 / 1.05 / 1.04.
- Policy at matched intensity: virgin tax 1.08% and waste tax 3.46% each lower virgin use by 1% (23.2 kt); recycled
  use +0.65% against -7.73%, real gross output -0.014% against -0.080%. Same rates in `vTiedExt` and `vRbstB`:
  virgin -0.85 / -0.98% (virgin tax), -0.89 / -0.39% (waste tax). Solutions for the figures in
  `results/vMain_shocks_matched`.
- `sections/results.tex` rewritten: 5.1 technology shocks (metal, plastic, paper, primary waste recycling), 5.2 policy
  instruments (matched rates from the start), 5.3 robustness (range plot and cost-share panel from
  `paper_figures.py robust`, policy table, six short paragraphs). The supply equation moved to `app_shocks.tex`.
  Old labels are kept as aliases so the draft compiles; not pushed to Overleaf.
- Not trusted: the vMain run of the recycled subsidy at 25% in `sec5_policy.csv` (same recycled use as at 10%) and
  the welfare number for the subsidy in `vMain` (exactly zero). Neither is used in the draft.

**Next.** Go through the flagged language outside section 5 (abstract, introduction, conclusion, 3.x, appendices on
shocks, benchmark, welfare and robustness tables); rerun `vRbstA_L` and `vRbstC_L`.

### 2026-12-09: adjustments to section 5 after reading the first draft

- Opening conclusions restored to the earlier five points; point 2 now reads that we generally find strong rebound
  effects across several robustness checks. "Recovered in-house" replaced by internal recycling wording.
- Experiment 5 keeps only the mandate with a subsidy; the variant where the cost passes into the price of waste
  management services is a footnote. Opening of 5.2 shortened: matched 1% reduction where possible, experiments 5 and 6
  at illustrative rates because they raise virgin material use.
- 5.3 opens with robustness of the strong rebound effect and the range 0.84 to 1.76 (one assumption at a time).
  Figure 6: panel (a) shows only the five assumptions that move the rate; panel (b) shows the baseline, the tied waste
  service (highest) and uniform waste intensities (lowest at no cost).
- New run (`sec5_runs.py costB`, `sec5_costB.csv`): cost share 0 to 1.5 with uniform waste intensities, rebound 1.00
  to 0.91. The line is flatter than the baseline and crosses it at a cost share of about 0.85, so uniform intensities
  give the lowest rate only for cheap improvements.

**Next.** Language outside section 5 as flagged; appendix on the mandate still describes both forms.

### 2026-12-09 (cont.): figure 6 as a single figure

- Figure 6 is now one figure (`Robust_CostAll.pdf`, from `paper_figures.py robust`): one row for the baseline and for
  each of the five alternatives, with the rebound rate of the metal experiment at no cost and at break-even.
  No cost / break-even: baseline 1.10 / 0.92, elasticity materials against services 0.35: 1.03 / 0.92, 0.95: 1.17 / 0.92,
  supply elasticity 2: 1.04 / 0.97, tied waste service 1.76 / 1.01, uniform waste intensities 1.00 / 0.94.
- Text of 5.3 adjusted to the figure. New sentence: at break-even all versions lie between 0.92 and 1.01, so the
  assumptions mainly move the rebound effect of cheap improvements.
- `Robust_Range.pdf` and `Robust_Cost.pdf` are still written by the script but no longer used in the draft.

### 2026-12-09 (cont. 2): text outside section 5, solver checks, robustness appendix regenerated

- `Model.solve` returns a database also when GAMS stops without a solution. `notes/stage5/solvecheck.py` reads the
  solver and model status from the newest listing file; `notes/stage5/robust_runs.py` runs every experiment in the main
  version and in every robustness version with that check (`robust_runs.csv`, `results/vMain_shocks_checked`).
- Finding: the main version run of the subsidy on recycled inputs at 10% was never a solution (model status 6,
  intermediate infeasible), so the +13.1% recycled use and +0.11% virgin use were wrong. Reason
  (`check_subsidy3.py`): in the sector "other" the price of recycled metal net of scrap revenue is 13% of the market
  price (25% in energy), so a 10% subsidy on the price cuts the net cost by about 80%. Experiment 6 is now a 5% subsidy,
  which solves from the baseline: virgin +0.13%, recycled +3.17%, real gross output +0.012%. All other main version
  experiments pass the check and reproduce the stored numbers. All 152 rows of `robust_runs.csv` pass.
- Robustness appendix: all tables are generated (`notes/stage5/robust_tables.py` -> `1_tables/tab_robust_*.tex`) with
  the new experiment numbers, the instruments at the intensities of section 5, and recycled use added. New table for
  the elasticity between the material-service aggregate and other factors. The table on the split of κξ is dropped
  (identical by construction), and so are the two base year figures and the paragraph on why the rebound was smaller
  (1.10 in both base years now). `py/robust_baseyear.py` and `notes/stage5/table_tied.py` no longer feed the paper.
- Metal rebound across checks: virgin/recycled elasticity 2 to 4: 1.12 to 1.07; material groups: 1.09 to 1.12;
  domestic/foreign: 1.10; materials/services 0.35 to 0.95: 1.03 to 1.16 (1.16, not 1.17 as written before); material-service
  aggregate/other factors: 1.09 to 1.10; uniform intensities 1.00; β: 1.10; base year 2020: 1.10; no markups: 1.09.
- Text outside section 5: abstract and introduction (rebound close to one), model section references, appendices on
  shocks (κξ shock, cost deducted from the firm's result, mandate with endogenous subsidy, supply table), benchmark
  (1a 1.10 / 1.06, 1b 3.65 / 1.38, 1c 0.94 / 0.99, 2 0.87 / 0.97), welfare (new table; the check with a higher export
  elasticity is not rerun and its numbers are removed). Alias labels removed from `results.tex`.
- `sections/tab_robust_baseyear.tex` moved to `1_tables/` to match the shared Overleaf project.
- Push to the shared project was refused (four files edited online by Peter on 7 December). Those edits are all in the
  local history (online versions identical to commit fced3b2), so a forced push loses nothing; waiting for the go-ahead.

**Next.** Forced push to shared when confirmed. Open: whether 5% is the rate we want for experiment 6; rerun the
terms-of-trade check for the welfare appendix if we want the numbers back.

### 2026-12-09 (cont. 3): pushed to shared; terms-of-trade check for the welfare appendix

- Experiment 6 stays at 5% (decision). Forced push to the shared Overleaf project done after checking that the online
  edits of 7 December were all in the local history.
- `notes/stage5/welfare_tot.py` (`welfare_tot.csv`): model recalibrated with export demand elasticity 12 and 20, same
  intensities, all solves checked. Welfare change at 6 / 12 / 20: virgin tax +0.006 / +0.004 / +0.002%, waste tax
  +0.003 / -0.003 / -0.007%, metal +0.033 / +0.036 / +0.037%, subsidy -0.043 / -0.040 / -0.039%. Added as a lower
  panel of the welfare table and one sentence.
- Side finding, not in the paper: the export demand elasticity moves the metal rebound rate, 1.10 / 1.15 / 1.19 at
  6 / 12 / 20 (virgin use +0.23 / +0.36 / +0.47%). This is as large as the effect of the materials/services elasticity
  and is not among the checks in 5.3 or the appendix.

- Decision (Rasmus): the export demand elasticity does not go into 5.3 or the robustness appendix. There is no reason
  to expect an elasticity this high; it is only a check of the mechanism in the welfare appendix.

**Next.** Push the welfare appendix to the shared project when asked.

### 2026-12-09 (cont. 4): wrap-up

- Welfare appendix with the export elasticity check pushed to the shared Overleaf project. One wording edit made online
  in the opening of 5.3 ("to some extent") pulled into the local draft. Local folder and shared project are identical.
- The separate `paper` Overleaf project still holds the version from before the rewrite of section 5.

**Next.** Co-author reactions to the new section 5; sync the `paper` project if it is still in use.

### 2026-12-14: plastic rebound rate in the results table; table of material use and recycling in the base year

- `sections/results.tex`: the rebound rate of experiment 1b (plastic), 3.65, is now reported in the technology table,
  with one sentence in the text and the table note (the expected change is close to zero). The robustness tables in
  the appendix still show a dash for 1b.
- New table by material group from the stored baseline (`notes/stage6/baseline_materials.py`, no solve; csv beside it
  -> `1_tables/tab_baseline_materials.tex`): use in tonnes, virgin and recycled shares, source of recycled use (imports,
  internal recycling, solid waste management), internal recycling rate and recycling rate of solid waste management.
  Base year 2019, added as subsection D.3 of `app_calibration.tex` with a short description.
- Choices: domestic recycled use is divided between internal recycling and solid waste management in proportion to
  supply (part of the supply is exported); the internal rate is weighted by generated waste over production sectors;
  the rate of solid waste management is recycled output per tonne received (A/W), not the share sent to recycling
  (R/R-bar, near 100% outside textile).
- Shared Overleaf project: edits made online on 14 December pulled (results, acknowledgments, bibliography) and merged
  with the local changes by a three-way merge. Carried over unchanged from online: a paragraph break after
  "Table 4" in 5.1 (an unfinished edit) and the removal of `Brookes1990` from the bibliography, still cited in the
  introduction (undefined citation).
- Total material use in the baseline falls from 2,905 kt in 2019 to 2,764 kt in 2030; not looked into.

**Next.** Push to the shared project (refused without `--force` because `results.tex` was edited online; the local
file holds all online edits). Reference the new table from the main text if wanted.

### 2026-12-14 (cont.): recycling table in appendix D; why the plastic rebound rate is 3.65

- Shared Overleaf project: Rasmus moved the table of material use into section 5 (pulled). New table of recycling
  rates, share recycled, average and marginal efficiency for internal recycling and solid waste management, 2019
  (`1_tables/tab_baseline_recycling.tex`, same script), as subsection D.3 of `app_calibration.tex`; pushed (forced, the
  local file held the online edits).
- Plastic rebound (`notes/stage6/plastic_rebound.py`, `plastic_rebound_cost.py`, csv files beside them; all solves
  checked; 2030). The rate is 1 + (change in virgin use per extra tonne recycled) / (p_R/p_V), and it does not depend on
  the size of the shock, so "a small change divided by a smaller one" is not the reason.
  Per extra tonne recycled internally, virgin use changes by +0.058 t (metal), +0.38 t (plastic), -0.009 t (paper);
  p_R/p_V is 0.60 / 0.145 / 0.14.
  (1) Benchmark: the low price ratio of plastic and paper magnifies any deviation from one about four times relative
  to metal (one-for-one benchmark: 1.06 / 1.38 / 0.99).
  (2) Where the gain falls: 85% of the extra recycled plastic arises in rubber and plastics manufacturing, which uses
  50% of the virgin and 92% of the recycled plastic; for metal 13% arises in metal manufacturing (71% of virgin
  metal), for paper all of it in other manufacturing (17% of virgin paper).
  (3) Size of the gain: the avoided treatment cost of plastic (0.30) exceeds the price of recycled plastic (0.19), so
  the private gain is 2.6 times the value of the recycled material; metal 1.2, paper 1.6.
  (4) Trade: 95% of the extra recycled plastic is used at home (metal 24%, paper 13%), so substitution is at full
  strength for plastic and the rate is still high: the scale effect is what drives it.
  Check: at break-even (c = 1) the plastic rate is 0.32 (virgin -0.12 kt against -0.18 expected), metal 0.92, paper
  0.84; plastic is one at c of about 0.8.

**Next.** Rewrite the plastic sentence in 5.1 and the table note if the explanation is accepted.

### 2026-12-14 (cont. 2): experiment 2 by material group

- `notes/stage6/rceff_decomp.py` (csv files beside it; solve checked; 2030). Rebound 0.87 overall; by own material:
  plastic 0.45, metal 0.96, paper 1.02, rubber 1.00, textile 1.04. Plastic is 7.9 of the 9.4 kt of additional recycled
  use and -0.69 of the -0.84 kt of virgin use.
- Reasons: (1) the shock (alpha_l + 0.1) raises the average yield by 14% for plastic (lowest yield in the baseline),
  2 to 5% for the others; (2) recycled plastic is hardly traded: solid waste management supplies +8.7 kt plastic and
  +9.2 kt metal, 92% of the plastic stays at home against 11% (metal), 18% (paper), 8% (rubber); the price of recycled
  plastic falls 6.1%, the others below 1%. Metal carries 63% of the expected effect but delivers almost none of it.
- Side observations, not followed up: the share of paper waste sent to recycling falls from 99.9 to 95.9% and the
  price of energy from waste rises 11%.
- Paragraph added to 5.1 in `results.tex` (local, not pushed).
- Later the same day: Rasmus finished editing 5.1 online; the local `results.tex` was overwritten with the version
  from the shared project (no merge), so the paragraph on experiment 2 by material group above is no longer in the
  draft. Local folder and shared project are identical.
- Three small corrections to the new 5.1 pushed to the shared project (forced; the online file was unchanged since
  the pull): two typos; the plastic explanation now refers to where the additional recycling arises (85% in rubber and
  plastic manufacturing; 87% of the metal outside metal manufacturing); experiment 2 now says that the additional
  recycled metal, paper and rubber is mostly exported and that the general waste service becomes slightly cheaper
  (treatment fees rise for four of the five groups).

**Next.** Robustness tables in the appendix still show a dash for the rebound rate of 1b; `Brookes1990` is cited in
the introduction but no longer in the bibliography; nothing from today is committed.
- Robustness appendix: the rebound rate of 1b (plastic) is now reported in all ten tables (`REBOUND` in
  `notes/stage5/robust_tables.py`, regenerated from `robust_runs.csv`, no new runs); table notes and the opening of
  `app_robust.tex` adjusted. Range of the 1b rate: 2.50 (uniform waste intensities) to 4.50 (materials/services
  elasticity 0.95) across the parameter checks, and 37.08 with the tied waste service. Local, not pushed.

### 2026-12-15: arguments and evidence for section 5; supporting tables and figure for 5.1

- Shared Overleaf project pulled twice (bibliography clean-up and `citations.tex` from 14 December; one wording edit in
  5.1 from this morning). `app_robust.tex` was left alone both times: the local file holds the unpushed sentence on the
  plastic rate.
- Went through all six experiments: arguments and supporting numbers, from the stored results only (no solve). Notes
  page `notes/stage6/section5_arguments.html` and a slide deck, both published privately.
- Table 4 (`tab_baseline_materials.tex`, `baseline_materials.py`) is transposed, with material groups as columns, and
  extended with the domestic supply of recycled material, the share from internal recycling and the share exported.
  One sentence added to the opening of section 5.
- Experiment 1: `notes/stage6/sector_shares.py` (baseline 2030, no solve) gives the share of virgin use and of the
  additional internally recycled material by sector. `notes/stage6/sec51_support.py` writes `Scrap_vs_Virgin.pdf`,
  `tab_exp1_sectors.tex` and `tab_exp1_response.tex`, shown in appendix F.1 and referred to from 5.1. New paragraph in
  5.1 on where the additional recycled material goes (24% of the metal and 13% of the paper is used at home, 95% of
  the plastic).
- Experiment 2: `tab_exp2_materials.tex` (same script, from `rceff_decomp.csv`) in appendix F.4; the paragraph in 5.1
  now gives the numbers by material group (plastic 7.9 of 9.4 kt, 92% used at home, rebound 0.45; metal 63% of the
  expected effect).
- The paper compiles; the only undefined reference is `Brookes1990`.
- Found while collecting numbers, not acted on:
  (1) subsidy on recycled inputs: recycled use +0.75% at a rate of 2% and +7.44% at 4% (`check_subsidy_vMain.csv`, both
  marked as solved) against +3.17% at 5% in the paper, so the runs are not monotone;
  (2) waste tax: the fall in recycled use across groups follows waste intensity (paper, metal high; plastic low) and
  not the price ratio that the text uses;
  (3) virgin tax: recycled use +2.9 kt against -23.2 kt virgin, total material use -0.74%;
  (4) the stored price of domestic recycled material rises about 5% under the 5% subsidy, and the domestic virgin
  price falls 0.6 to 1.0% under the virgin tax; whether the stored price is before tax is not confirmed.

**Next.** Discuss 5.2. Push to the shared project when asked. Changes after commit bb29ac6 are not committed.

### 2026-12-15 (cont.): tables 6 and 7; the subsidy runs of experiment 6 checked

- Tables 6 and 7 in `results.tex`: the short description of each instrument is in the experiment column, the
  intensities of table 6 are in its note. Three slips in 5.1 corrected. Pushed to the shared project (forced each time
  after checking that only the edited lines differed from the online file).
- Experiment 6 (`notes/stage6/check_subsidy_grid.py`, `check_subsidy_grid.csv`, `check_subsidy_grid_steps.csv`; vMain,
  2030; solver status checked and the effective subsidy read back from each solution):
  the numbers in the paper at 5% are right (virgin +0.131%, recycled +3.17%, real gross output +0.012%), identical from
  the baseline and from the previous rate.
- The non-monotone numbers came from `notes/stage5/check_subsidy2.py`: its warm start copied the tax rate of the
  previous solution, and the shock was applied on top of it, so the row labelled 4% in `check_subsidy_vMain.csv` is a
  6% subsidy (2 + 4) and the failed row labelled 5% is 11%. `robust_runs.py` resets the rate and is not affected.
- Recycled use by rate, 1 to 8%: +0.36, +0.75, +1.21, +1.85, +3.17, +7.44, +18.3, +42.7% (monotone, strongly convex;
  recycled metal +62% at 8%).
- New: virgin use is not monotone in the rate: +0.028, +0.057, +0.085, +0.112, +0.131, +0.124, +0.071% at 1 to 7%,
  +0.023% at 7.5% and -0.062% at 8%. The sign of the result in 5.2 therefore holds up to about 7.5%.
- The model solves up to 8% when stepped from the previous rate; 8% from the baseline and 8.5% from 8% fail (model
  status 6 and 5). "No solution at 10%" in the footnote of 5.2 is correct but the limit is just above 8%.

**Next.** Decide how 5.2 presents experiment 6 given that virgin use falls at 8%; discuss 5.2.

### 2026-12-15 (cont. 2): read-through of the appendices before resubmission
- Read appendices A to I against the main text, the generated tables and the calibration notes. Nothing edited.
- Main errors found: appendix A (proofs) omits the waste handling cost omega that section 2 now carries (first-order
  condition, the bound on mu, the closed form with psi, the planner problem); definition 2 in appendix C does not
  imply definition 1 without a condition that the marginal yield G is decreasing; `tab_exp1_sectors` has no paper
  manufacturing row and shows 82% of virgin paper under "Rubber and plastic manuf."; the text says xi is 10 points
  below the SWM efficiency but table D.2 has 84.1 against 80.4 for metal; the calibrated beta is 2.54/2.46/0.96/
  1.73/1.00, not the target of 1; the shocks appendix defines the rebound numerator for material m, but the
  reported rates sum virgin use over all material groups.
- Smaller: sigma_z row quoted as 1.10 in all cases (1.09 at the low value), markup cross-reference, paper row sum in
  table D.1 (4.49 against 4.51), `Brookes1990` undefined in main.log.

**Next.** Decide which of the flagged items to fix, then fix appendix A first.

### 2026-12-15 (cont. 3): note on omega in the proofs; the model has no paper manufacturing sector
- `notes/omega_in_proofs/omega_in_proofs.tex` (and .pdf): what the missing omega changes in appendix A, for coauthors.
- Definition 2 of the recycling appendix: agreed to add the condition that G is strictly decreasing (rF(r) strictly
  concave). Smooth counterexample without it: F(r) = 1 - r/2 + r^2/4.
- Sector check: sheet `s2025` of `data/WasteDataMapping.xlsx` (read through `wasteSheet` in `py/loadIO.py`) maps
  170000 (paper) and 220000 (rubber and plastic) to `man_rub_pla`. The model has 9 production sectors plus `Waste`.
  The PSUT tables in the paper come from `writing/.../python/Mapping.py`, which keeps a separate `man_pap`, so the
  paper shows 10.

**Next.** Decide between relabelling to "paper, rubber and plastic manufacturing" with 9 sectors in the text and
tables, or splitting the sector in the model.

### 2026-12-15 (cont. 4): paper sector relabelled
- Decision (Rasmus): keep the model as is and relabel. The sector is "paper, rubber and plastic manufacturing" and
  the paper says 9 production sectors.
- Text: `data.tex` (count, two mentions of the plastic manufacturing sector), `app_data.tex` (count, rule i names
  the three sectors), `results.tex`, `app_shocks.tex`, `app_robust.tex`; "paper sector" is now "paper industry" in
  `intro.tex` and `numerical.tex`, where the 120-industry level is meant.
- Tables: the paper row and the rubber and plastic row are merged by hand in `PSUT_*.tex` and `Balance_*.tex`
  (sums of the printed, rounded cells). `python/Mapping.py` in the writing folder still keeps `man_pap` apart, so
  regenerating those tables from it would undo the merge.
- Label changed in `notes/stage6/sec51_support.py` (tables and figure regenerated) and `py/robust_baseyear.py`.
- `main.tex` compiles; only `Brookes1990` is undefined. Not committed, not pushed to Overleaf.

**Next.** Error 5 (how xi is set), then appendix A with omega, the G condition in appendix C, the calibrated beta.

### 2026-12-15 (cont. 5): why the internal recycling efficiency is not 10 points below the SWM efficiency
- `1_Data.ipynb` cell 184: `internRCEff = (rates['A/R'] - 0.1).clip(bound, 1)` with `bound = Y_R/(W + Y_R)`, the
  observed recycled share. Where that share exceeds A/R - 0.1, xi is the share itself and kappa = 1.
- vMain 2019: the bound binds for metal in Energy, man_tex, other and pub (73.5% of internally recycled metal;
  xi 0.79 to 0.95 against a target of 0.704) and for plastic in man_met (76%; 0.507 against 0.167). Paper: no bound.
  Averages weighted by waste sent to internal recycling give the 84.1 / 34.0 / 71.0 of the recycling table.
- Why these sectors: cells 35 and 41 map the recycled material supplied by "changes in physical assets stock"
  (693.5 kt of recycled metal in the PSUT) to sectors by capital stock, where it counts as internal recycling.
  `other` recycles 490 kt of metal in the model against 0.1 kt in the PSUT. The paper does not say this.
- Results do not depend on it: only kappa*xi enters, and experiment 1 shocks the product.

**Next.** Reword the xi sentence in Section 3.5 and appendix D; decide whether to document the capital stock mapping.

### 2026-12-15 (cont. 6): xi wording, capital stock sentence, and the calibrated beta (errors 5 and 6)
- Error 5 applied: Section 3.5 and appendix D now say xi is 10 points below the SWM average efficiency or at the
  observed recycled share where that is higher (kappa = 1); appendix D gains two sentences on recycled material from
  changes in physical assets being assigned to sectors by capital stock; the note of the recycling table states the
  weights (also in `notes/stage6/baseline_materials.py`).
- Error 6, vMain: beta 2.54/2.46/0.96/1.73/1.00 (Metal/Paper/Plastic/Rubber/Textile). The upper yield is at its bound
  of 1 for metal, paper and rubber; the lower yield is at 0 for plastic. Marginal yield against target
  (`targetRates` in `data/wasteDataFull.xlsx`): 30.4/24.0, 34.2/26.6, 3.2/1.5, 22.5/20.0, 42.9/42.9. The rubber
  target of 0.2 is set by hand in `1_Data.ipynb` cell 152.
- Robustness to the beta target (vRbstC_L/H, targets 0.5 and 1.5): beta moves with the target for plastic (0.48 to
  1.45) and textile, little for metal (2.45 to 2.63), paper (2.35 to 2.57) and rubber (1.67 to 1.78).
- Text: Section 3.5, appendix D ("this is not a problem" replaced by the facts) and appendix I.2 reworded.
- Seen on the way, not changed: `dmin = 0` in cell 65, so landfill is zero, while the text says landfill is fixed
  at its observed level.

**Next.** omega in appendix A; the G condition in appendix C; then the smaller errors.

### 2026-12-15 (cont. 7): the missed marginal yield targets are not from the waste service update
- `data/published_dec2025/vMain2019CGE_db` has the same recycling parameters as the current vMain to four decimals
  (beta 2.5432/2.4598/0.9645/1.7258/1.0000). The calibration (`CalibToGR` in `py/WasteFiles/estTreatCosts.py`) uses
  only A/R, dA/dR and R/W for these parameters; the treatment fee only sets the level of the gammas.
- Cause: with alpha_u <= 1, hitting both yields needs beta >= (1-g)/(1-a) - 1 = 2.87 (metal), 2.86 (paper), 1.81
  (rubber). The weight of 1/100 on (beta - 1)^2 is not small enough, so the optimum gives up part of the marginal
  yield. Reproduced outside GAMS to the printed digits (scratch script, scipy).
- With a weight of 1e-4: metal 24.0, paper 26.6, rubber 20.0, all on target. Plastic cannot reach 1.5% with this
  functional form: the lowest feasible marginal yield is 2.2% (alpha_l = 0, alpha_u = 1, beta = 0.33).

**Next.** Rasmus to choose: keep and describe (done in the text), a robustness variant with the targets matched, or
recalibrate the main version.

### 2026-12-15 (cont. 8): check variant vRbstM, marginal recycling yields matched to their targets
- `1_Data.ipynb` cell 149 takes an optional `parBetaW` (weight on the beta target by material); unset, nothing
  changes. `M1_Data`/`M2_CGE` build `vRbstM` with 1e-4 for metal, paper and rubber. Chain and runs:
  `notes/stage6/match_targets_chain.py`, `match_targets_runs.py` -> `match_targets_runs.csv` (all eight solves ok).
- Calibrated: beta 2.87/2.86/0.96/1.81/1.00; marginal yield 24.1/26.7/3.2/20.0/42.9, on target except plastic.
- 2030, main -> vRbstM: experiment 2 rebound 0.868 -> 0.858, virgin -0.036 -> -0.035%, recycled +2.13 -> +2.12%;
  mandate subsidy 54.5 -> 54.6%; experiments 1a-c, 3, 4 and 6 identical to three decimals.

**Next.** Decide whether the variant goes into the robustness appendix (a row in table RT or a sentence).

### 2026-12-15 (cont. 9): main version switched to matched marginal recycling yields
- Decision (Rasmus): the check variant becomes the main version. `1_Data`, `B1_Data`, `C1_Data` set the weight on the
  beta target to 1e-4 for metal, paper and rubber (`parBeta`; 1/100 for plastic and textile as before). State before
  the switch: commit 52fb8bb; result files from before in `notes/stage6/before_matched`.
- Rebuilt with `notes/stage6/chain6.py`: data and models (vMain, vRbstB, vRbstC_H/L, vRbstT, vTiedExt), `3_Shocks` and
  the B/T/X versions, `5b_RobustMarkup`, `sec5_runs.py` (all tasks), `sec5_other.py`, `robust_runs.py` (152 rows, all
  pass the status check), `robust_tables.py`, `welfare_tot.py`, the stage 6 scripts and `paper_figures.py results robust`.
  `robust_tables.py` needs the base python (f-string syntax), not GAMS46; the chain stops there and is resumed with
  `chain6.py welfare_tot`. Not rebuilt (not in the paper): vRbstA_L/H, vTiedGen, vTiedOth; they still have the old weight.
- Calibrated: beta 2.87/2.86/0.96/1.81/1.00 (metal/paper/plastic/rubber/textile), marginal yield 24.1/26.7/3.2/20.0/42.9.
  Identical in all rebuilt variants except the two beta-target variants, where only plastic and textile move.
- What moved (`notes/stage6/compare_matched.py`), 2030: experiment 2 expected effect -6.4 -> -5.7 kt (one-to-one
  benchmark -24.7 -> -23.1), recycled +2.13 -> +2.12%, rebound 0.87 -> 0.86 (benchmark 0.97 -> 0.96); by material:
  metal 63 -> 61% of the expected effect and a fifth -> a sixth of the fall in virgin use. Mandate subsidy 54.5 -> 54.6%.
  Experiment 2 in the checks: beta target 0.85 to 0.87, tied service 0.88, base year 2020 0.85. Tax rates, experiments
  1a-c, 3, 4, 6, cost, psi and sigma runs, welfare check: unchanged at the printed precision.
- Text: `results.tex` (table and 5.1), `app_benchmark.tex`, `app_shocks.tex`, `numerical.tex`, `app_robust.tex`,
  `app_calibration.tex` (weights, the lower bound on beta where the upper yield is one, new values; plastic cannot go
  below 2.2%). Generated tables and figures rewritten by the chain. Compiles, 91 pages, only `Brookes1990` undefined.
- `vRbstM` and its runner notebooks removed (identical to the new vMain).

**Next.** Commit and push to Overleaf when asked. Still open from the appendix read-through: omega in `app_proof.tex`,
the condition on G in `app_recycling.tex`, the smaller errors, the review deck (not updated for today's decisions).
- `app_recycling.tex`: the definition of constant-distribution-of-quality recycling gains the condition that the marginal
  yield G(r) = F(r) + rF'(r) is strictly decreasing (rF(r) strictly concave), as agreed earlier today; "law of entropy"
  replaced by conservation of mass. Compiles.

### 2026-12-15 (cont. 10): small errors from the appendix read-through, checked against the rebuilt results
- Corrected: "1.10 in all cases" -> "1.09 to 1.10" (`app_robust.tex`; the low elasticity between the material-service
  aggregate and other factors gives 1.090); the markup paragraph now refers to `s:CGE:overview`; `Brookes1990` added to
  the bibliography (Energy Policy 18(2), 199-201, metadata from Crossref). No undefined citations or references.
- Checked and not errors: subsidy "0.9" (0.947 and 0.883 at one decimal); textile "26%" (2030 baseline 26.1; the base
  year is 26.8); "22.9 billion" (25.07 - 2.13 = 22.94); "around 40 DKK per kg" (25.07 bn over 660 kt = 38); markups
  12.7% output and 23% material use (log of `robust_runs.py`); household paper cost sum 4.49 is the data value
  (4489.5 DKK/t in `wasteDataFull.xlsx`), but the two printed components (5.09 and -0.58) add to 4.51 and their source
  is not in the repository.
- Awaiting decision: "1.5 million tonnes not treated at home" in the waste service subsection (the tied service is
  per tonne treated at home, 0.66 Mt; 1.5 Mt is the tracked waste treated abroad); benchmark, recycling and
  calibration appendix items.
- Decisions (Rasmus) applied: waste service subsection now says the 22.9 billion DKK pay for the 0.7 million tonnes
  treated at home; recycling appendix: interval [G(1), G(0)] (two places), "recycling" added; calibration appendix:
  recycled supply "from sector i", W^G in the footnote, the feasibility condition as a sum over the material inputs,
  "third and fourth conditions", subscript on beta in three formulas. Benchmark appendix left as it is. Compiles.

**Next.** Omega in `app_proof.tex`; unclear passages and removal candidates from the deck; the paper cost components in
table D.1 against the source; commit and push to Overleaf when asked.

### 2026-12-15 (cont. 11): household paper cost in table D.1 against the source
- Source (Copenhagen, bilag 5, table 2, read from the pdf at the url in the bibliography): paper 3,755 - 844 = 2,911 and
  cardboard 6,419 - 311 = 6,108 DKK/tonne, average 4,509.5. The printed components (5.09 and -0.58) are right. The
  `pWTD` tab of `data/wasteDataFull.xlsx` has 4,489.5 for paper, 20 DKK/tonne (0.4%) too low. Metal, plastic, rubber
  and textile agree with the source. Not changed; awaiting decision (correct the data and rebuild, or leave).

### 2026-12-15 (cont. 12): paper cost corrected, unclear passages, shorter proofs text, draft of a shorter recycling appendix
- `data/wasteDataFull.xlsx`, tab `pWTD`: paper 4,489.5 -> 4,509.5 (copy of the old file in
  `notes/stage6/before_matched`). State before: commit 0bf6092. `chain6.py` rerun in full (robust_tables now runs on the
  base python inside the chain); results before in `notes/stage6/before_papercost`
  (`compare_matched.py 2e-3 before_papercost`).
- Unclear passages (decisions by Rasmus): welfare appendix says how s* is computed; calibration appendix says the energy
  content per tonne is the same for all groups, household costs are 2023 prices and not deflated, draft wording removed;
  shock appendix: "firm's profit", Denmark's world market share renamed lambda_m (omega is the waste handling cost);
  recycling appendix: "can only go to landfill"; base year check: "all elasticities"; data appendix: footnote line on
  waste fractions removed. Commented-out blocks stay. The paragraph on kappa and xi in the robustness appendix stays.
- `app_proof.tex`: the psi = 0 special case removed and the intuition paragraph shortened (490 -> 166 words) with a
  reference to section 2.7. The shared Overleaf project has the same `app_proof.tex` as before this edit; the coauthor
  is adding omega there, so the two edits must be merged by hand.
- Draft of a shorter recycling appendix: `notes/recycling_appendix_short/app_recycling_short.tex` (1,090 words against
  1,730; one general problem, the special cases in a sentence each) and `paper_with_short_appendix.pdf` (appendix C,
  pages 53 to 55). Not in the paper yet.

## 2026-12-15 (cont. 13)
- Rebuild with the corrected household cost of paper waste (4,509.5 DKK/t in `data/wasteDataFull.xlsx`) finished: `chain6.log` ends DONE, all 152 robustness rows solve.
- Compared with `notes/stage6/before_papercost`: nothing moves beyond 0.2% except the recycled-input subsidy at intensity 0.1 in `sec5_policy.csv`/`sec5_other.csv` (not used in the paper).
- Hand-typed numbers updated: subsidy on recycled material use, recycled use 3.17 -> 3.18 (two tables in `results.tex`); cost table in the calibration appendix, paper household sum 4.49 -> 4.51 and model mean payment 2.14 -> 2.15. Paper compiles (90 pages, 0 undefined).
- Next: decide whether the short recycling appendix replaces the current one; merge the shortened proofs text with the coauthor's omega edit; `dmin = 0` against the text; update the review deck; commit and push to Overleaf when asked.

## 2026-12-16
- The short recycling appendix replaces `sections/app_recycling.tex` (paper now 87 pages, 0 undefined references); commit `51dc80e`.
- No online edits in either Overleaf project since the last syncs (paper: 16 Nov; shared: 15 Dec). Pushed to `paper` (61 files updated). Not pushed to `shared`.
- Next: push to the shared project when asked (the coauthor's omega edit then starts from the shortened proofs text); `dmin = 0` against the text; update the review deck.
- Shared project checked again (no online edits since 15 Dec 13:48) and pushed.

## 2026-12-16 (cont.): coarse review of the current draft
- coarse 1.9.6 (Opus 5.5, high) on the flattened draft at 51dc80e; review in `localcoarse/BergKAndersenNoe2026_material_flows/coarse-output/`. Major revision; 12 overall and 21 detailed comments, about half repeating September referee points. Literature search fell back to arXiv.
- Checked comment by comment against the paper and `notes/stage5`, `notes/stage6`: `notes/reviewResponse_2026-12-16.md`, with three pages for the coauthors (full review, simple fixes, decisions and plan; private claude.ai artifacts, responses export to JSON).
- Found while checking: model SWM intake of plastic 171 kt against 77.6 kt in the PSUT (textile 8.8 against 3.6); subsidy sign reverses at 8%; metal price ratio 0.98 in 2019 against 0.60 in 2020. Nothing changed in the paper.
- Next: the eight decisions on the plan page; verify the SWM intake before any rerun.
- Simple fixes decided (responses in `notes/reviewResponse_2026-12-16.md`): 22 dropped; applied 14 (energy rebound sentence, `intro.tex:11`), 5 (subsidy footnote deleted, `results.tex`), O7 (0.84 -> 0.92 and 0.91 -> 0.94, the c = 1 values). Compiles, 87 pages. Not pushed to Overleaf.
- Pushed to the shared Overleaf project (intro.tex, results.tex); no online edits since the last push.

## 2026-12-16 (cont. 2): text on the two models; price ratio and plastic mandate checks
- Text (commit `7b49e04`): `intro.tex:25` says the numerical model has more features and differs from the analytical model, with the same
  scale and substitution effects; new last paragraph of section 3.1 lists four differences (open economy, several sectors, imperfect
  substitutes, consumption waste and the waste management sector) and says the propositions do not carry over directly; one sentence and
  a footnote after proposition 2 say that without sorting and recycling costs the condition is the one from the energy rebound literature
  (Saunders 1992 and Lemoine 2020 cited from memory; check at the source). Compiles, 87 pages.
- Price ratio for metal, 50% lower and higher (0.30 and 0.90 against 0.60): `1_Data.ipynb` cell 26 takes an optional `priceScale`
  (value of the flows scaled, tonnes kept; unset, nothing changes). Variants `vRbstP_L` (`P1_Data`, `P2_CGE`) and `vRbstP_H` (`Q1_Data`,
  `Q2_CGE`). Runs: `notes/stage7/chain7.py`, `price_mandate_runs.py price` -> `price_runs.csv`, `price_baseline.csv` (27 solves, all ok).
  2030, low / main / high: experiment 1a rebound 1.07 / 1.10 / 1.12, virgin use +1.8 / +5.3 / +9.8 kt, at break-even cost 0.92 in all
  three; experiment 2 0.82 / 0.86 / 0.87; subsidy on recycled inputs +0.06 / +0.13 / +0.21% virgin use; waste tax at the main rate
  -0.85 / -1.00 / -1.14% virgin and -14.3 / -7.7 / -5.2% recycled use; virgin tax -0.96 / -1.00 / -1.05%; textile mandate unchanged.
- Plastic mandate, main version (`price_mandate_runs.py mandate` -> `mandate_plastic.csv`; `mandate_plastic_diag.py`): the rate out of
  recyclable waste is 93.9% in the baseline (textile 26.1%). Targets 95 to 99.5% solve; 100% has no solution (the lower yield is zero) and
  GAMS hangs. The subsidy is 49% of the recycled plastic price at 95%, 213% at 97%, 968% at 99%. Virgin use rises at every target
  (+0.02% at 95%, +0.09% at 97%, +0.42% at 99%). The treatment fee falls (3%, 12%, 34%), imports of plastic waste rise from 3.2 kt by
  0.6, 3.8 and 34.8 kt, and that intake, not the higher rate, supplies the extra recycled plastic (+0.3, +1.7, +14.0 kt).
- In the paper (decisions by Rasmus): new appendix subsection `a:robust:priceratio` with `1_tables/tab_robust_priceratio.tex`, and a sentence
  in the opening paragraph of section 5.3; the plastic mandate as a paragraph and `1_tables/tab_mandate_plastic.tex` (targets 95 to 99.5%)
  in `a:shocks:policy:RCMandate`; one sentence in section 5.2 on why the mandate is applied to textile (baseline rates 94% for plastic,
  above 96% for metal, paper and rubber). Both tables are generated by `notes/stage7/tables7.py`. Compiles, 88 pages, 0 undefined.
- Seen on the way: imports of primary waste respond to the treatment fee (foreign demand for the domestic treatment service), while
  section 3.4 writes them as a given quantity. The metal price ratio is 0.47 to 1.46 over 2016-2024 (`python/PricesByYear.xlsx`), so the
  2018 and 2019 values (1.46, 0.98) lie above the range tested.
- Next: commit and push to Overleaf when asked; decisions Q1 to Q8 from the coarse review; omega in `app_proof.tex`.
- Shared Overleaf project: the coauthor edited online on 16 Dec 13:51 (margins 2 cm in `0_preamble/layout.tex`, `bibliography_CE.bib` with
  renamed keys, a paragraph break in `app_calibration.tex`, `results.tex`). Taken into the local folder; `results.tex` merged three-way
  without conflicts; citation key in `app_data.tex:13` updated to `Kruse-Andersen2020`. Compiles, 84 pages, 0 undefined. Pushed with
  `--force` (asked; the online `results.tex` was the version merged), 9 files; the shared project now matches the local folder. The `paper`
  project is not pushed. Not committed here.

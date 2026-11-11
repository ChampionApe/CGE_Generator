# Presentation review of the draft, 11 November 2026

I read the whole paper from the local copy, which matches the Overleaf push of 11 November. I also
checked some numbers against `results/vMain_shocks`. No file under `writing/` was changed. Line numbers
refer to `sections/*.tex` as of that push.

---

## 1. Main recommendation: organize Section 5 around its findings, not its experiments

### What the section does now

5 Results (13 pages, 8 figures, 3 tables)
- 5.1 Technological shocks: experiment 1 (Fig. 6), experiment 2 (Fig. 7), experiment 3 (Fig. 8)
  - 5.1.1 Costly technological improvements (Table 4)
- 5.2 Policy instruments: experiments 4, 5, 6 and 7 (Figs. 9–12, one single-panel bar chart each)
- 5.3 What makes recycling backfire?
  - 5.3.1 The elasticity of substitution (Fig. 13)
  - 5.3.2 The supply of virgin materials (Table 5)
  - 5.3.3 Other parameters of the production structure (pointer to appendix H)

### Problems with that structure

1. **The structure is a catalogue of experiments, so the main findings get buried.** The abstract
   and conclusion now rest on three results: costless improvements in internal recycling backfire (rate
   2.25); the backfire ends where the improvement pays for itself (c* ≈ 1, whatever σ and ψ); and the
   virgin tax cuts virgin use at about a fifth of the output cost of a waste tax, while subsidy and
   mandate do not cut it. Yet c* sits in a sub-subsection (5.1.1), and the instrument comparison sits in
   appendix G.1.
2. **The mechanism comes after the result.** Why c* ≈ 1 (the avoided treatment cost is a second private
   return that pays for the scale effect) is explained at the end of 5.3.1 (l. 297). The reader first
   meets c* ≈ 1 in Table 4 without that explanation.
3. **The 5.3 introduction promises something the subsections don't deliver.** Line 271 lists three
   features: σ, the private return to recovery, and the virgin supply elasticity. The subsections are σ,
   ψ, and "other parameters"; the private return has no subsection of its own.
4. **The policy figures carry little information for the space they take.** Figures 9–12 are four
   single-panel charts of the same kind. Meanwhile the comparison that matters for the conclusion's
   recommendation (matched intensity, Table 13) is in the appendix. Section 5.2 ends by pointing there.
5. **Several displayed rebound rates are ratios of tiny numbers** (see section 2 below). The text spends
   space explaining them away: plastic at 60.4, experiment 2b at 82.9, the mandate at 1.05, and 200.7 and
   15.1 in Table 17.

### Proposed structure (target about 9 pages)

**5 Results.** Keep the overview table and add an intensity column. Replace the current opening
paragraph with one that states the three findings and their numbers. (The paper overlay asks for a
section to say what it establishes before establishing it.)

**5.1 Costless improvements in recycling**
- Experiment 1 is the central case. Say plainly that it is essentially a metal experiment (section 2).
- Experiment 3 is the contrast: improving recycling technology in waste management does not backfire
  (0.94). Explain why: weaker scale effect, and plastic falls (section 2).
- Experiment 2 shrinks to one sentence plus the appendix. Metal only gives 2.11 against 2.25 for all
  materials, which is the cross-substitution point; plastic only is too small to interpret.
- One table of aggregate results for experiments 1, 2a and 3 (expected effect in kt, change in virgin
  use in kt and %, recycled %, rebound rate, real GDP) can replace Fig. 6(a), Fig. 7 and Fig. 8(a). The
  bar charts then show material composition only (the current panels (b)). Table 11 already has most of
  these numbers.
- Line 51 ("2.37 in 2019 … 2.25 in 2030") becomes a footnote, or moves to the model overview where the
  single-year choice is made.

**5.2 Costly improvements: when recycling pays for itself**
- A full subsection, not 5.1.1: the cost share c, Table 4, the crossing at c ≈ 1, and the output range
  up to c ≈ 1.6.
- Move the mechanism paragraph from 5.3.1 (l. 297) here: the avoided treatment cost is a second private
  return; once the improvement absorbs that return, the scale effect is gone.
- Cut the recap paragraph at l. 155 ("Results from the three first experiments … We also saw …").

**5.3 What sets the size of the rebound, and what sets its sign**
- σ (Fig. 13): size, not sign.
- ψ (Table 5): size, not sign, with c* unchanged by construction.
- Markups and the other parameters: a pointer to appendix H with an accurate summary (section 4 item 3).
- Rewrite the opening (l. 271) so it lists exactly these.

**5.4 Policy instruments**
- Open with one comparison table, instrument × (intensity, Δ virgin kt and %, Δ recycled %, Δ real GDP
  %), plus the matched-intensity row: rate needed and output cost for a 1 % cut. This puts the content
  of Table 13 in the main text.
- Follow with short paragraphs per instrument on the mechanism. Virgin tax: substitution towards recycled
  material. Waste tax: it also taxes recycled material's waste content. Subsidy: scale effect, so virgin
  use is unchanged. Mandate: see section 2.
- Figures 9–12 become one 2×2 figure, or move to an appendix.
- The welfare EV stays in appendix G, consistent with the new positive framing.

On the order: costless → costly → size versus sign → policy keeps the c* thread together, and ends on
the instrument comparison that leads into the conclusion. Putting policy before the robustness
subsection would also work, but it splits the c* thread.

---

## 2. What the numbers behind Section 5 show (checked in `results/vMain_shocks`, 2030)

- **"All materials" is a mass aggregate dominated by metal.** Virgin mass shares are metal 66.6 %,
  plastic 28.8 %, paper 2.1 %, textile 1.6 % and rubber 0.9 %. Say so when the aggregate bar first
  appears.
- **Experiment 1 is in effect a metal shock.** Of the 29.44 kt expected saving, 29.37 kt is metal; paper
  contributes 0.02 kt and plastic 0.05 kt. Internal recycling of paper and plastic is close to zero in
  the data (Table 1 text). So the paper and plastic rates (4.6 and 60.4) divide small responses by
  near-zero benchmarks. It also explains why experiment 1 and 2a have the same expected effect in Table
  11. Suggest dropping the material-specific rates for paper and plastic and reporting kt instead.
- **Experiment 2b (plastic only) has an expected saving of 0.05 kt.** Its aggregate rate, 82.9 in the
  robustness tables and Table 11, is driven by a +3.1 kt response in virgin metal. Its plastic-specific
  rate in Fig. 7(b) is 16.4, so the reader sees two very different "rebound rates" for the same
  experiment. Suggest reporting 2b only in kt, or dropping it from the main text and the robustness
  tables.
- **Experiment 3 has an aggregate rate of 0.94 although four of five materials exceed one.** Virgin
  plastic falls by 0.87 kt, which outweighs the 0.41 kt rise in virgin metal. One sentence in the text
  would resolve the apparent contradiction.
- **Experiment 6 (the mandate) does not reach its target.** The textile recycling rate in waste
  management goes from 26.6 % to 30.8 % in 2030, not to 50 %. The subsidy is computed in partial
  equilibrium and undershoots; appendix E.5 admits this could happen. Every effect is below 0.02 kt,
  and the rate 1.05 is (−0.347 − 0.018)/(−0.347) kt. Experiment 6 says "we impose a mandate to recycle
  50 %", and the matched-intensity rows are labelled 50/75/100 %. Both describe targets, not outcomes.
  Options:
  - (i) Solve the subsidy endogenously so the rate actually reaches 50 %.
  - (ii) Report the rate achieved and relabel.
  - (iii) Either way, explain why the effect is tiny: the domestic stream of textile waste is small
    relative to textile use.

  Until then, "the mandate cannot deliver the cut at any intensity" (abstract, §5, conclusion, G.1) is
  not established.

---

## 3. Framing that does not match the results

1. **Abstract l. 9 and intro l. 7 say circular economy *policies* raise virgin use.** The abstract says
   they are "associated with strong rebound effects, often increasing aggregate virgin material use"; the
   intro says they "may backfire". In the simulations, the backfire comes from costless improvements in
   internal recycling. None of the four policies raises aggregate virgin use by a meaningful amount
   (subsidy +0.02 %, mandate 0.00 %), and the waste and virgin taxes lower it. A reviewer will catch
   this. Suggested reading: improvements in recycling backfire unless they are costly; instruments that
   promote recycling barely move virgin use; a tax on virgin use cuts it.
2. **The conclusion (l. 13) and abstract l. 10 overgeneralize the technology result.** "Improved
   recycling backfires when the improvement is free" holds for internal recycling (experiments 1–2), not
   for waste-management technology (experiment 3, 0.94). Qualify it as internal recycling: recovery of
   scrap by the firms that generate it.
3. **The introduction has no paragraph with the headline numbers** (2.25; c* ≈ 1 across σ and ψ; the
   virgin tax at a fifth of the waste tax's output cost). The abstract and conclusion have them.
4. **The outline (§1.3) calls §5 "policy experiments"**, but it also covers the technology experiments.

---

## 4. Errors and inconsistencies (with locations)

1. **Base year.** `data.tex` l. 5 and `app_calibration.tex` l. 3 say the model is calibrated to 2020.
   The code calibrates to 2019 (`t0 = 2019`, `IO2019_WCGE_GRS`; results start in 2019). `results.tex`
   l. 51 now says "2.37 in 2019". Either the national accounts are 2019 and the PSUTs 2020, which should
   be said, or one of the two is wrong.
2. **Stale numbers in `app_robust.tex` l. 136.** It says "1.42 against 1.74 for experiment 1", which are
   one-for-one benchmark numbers. Table 18 shows 1.70 against 2.25.
3. **The 5.3.3 summary is not accurate (`results.tex` l. 351).** It says results are "largely
   insensitive … the one exception is …". But uniform waste intensities nearly halve the virgin increase
   in experiment 1 (1.59 % to 0.89 %, rate 2.25 to 1.70) and the waste-tax effect (−2.61 % to −1.11 %).
   Both should be named.
4. **Unsourced number at l. 297.** "Avoided treatment cost is two to three times the recycled material
   price for metal (§3.4.3)": §3.4.3 does not contain this number. Put p^{W,ext} next to the prices
   (Table 2 or the F price table) and cite it.
5. **Table 5 header.** The column is labelled "Supply elasticity", but the values are ψ, the inverse
   supply elasticity (ψ = 1/η; ψ = 0 is perfectly elastic). The note defines ψ correctly; the header
   contradicts it.
6. **l. 301:** the import shares list metal, plastic, rubber and paper, but not textile.
7. **Experiment 4 (l. 210)** says the tax lowers "GDP and aggregate consumption", while appendix G
   reports a positive consumption-equivalent change (+0.042 %). Say which measure falls, or note the
   difference (GHH composite, terms of trade).
8. **Experiment 5 (l. 215):** the rate is not stated ("10 % of what?"). In l. 229, "relative market and
   user prices of virgin materials decrease": relative to what?
9. **β_m.** `numerical.tex` l. 257 says "we assume β_m = 1". The note to Table 20 and appendix C say
   β = 1 is a soft target and the calibrated β differs for most materials.
10. **Footnote markers in Tables 18, 19 and 20.** "Scenario" and "2a" both carry \tnote{a}, while the
    notes run a, b, c. The 2a and 2b markers should be b and c.
11. **Table 17 (σ_zym, σ_z jointly at 0.35 and 0.95) duplicates the joint sweep in Fig. 13
    (0.1–1.5).** Keep one, or say that Table 17 adds the other experiments.
12. **Rate undefined for price instruments, stated twice.** l. 193 repeats what §1.2 says (one owner per
    fact); a pointer is enough.
13. **Style (research-style core rules 6 and 8).** "This section presents" (l. 3), "We will return to
    this issue below" (l. 33), "the three first experiments … We also saw" (l. 155), and "above" in
    several places.
14. **5.3.3 title.** "Other parameters of the production structure" now also covers markups. "Other
    parameters" would do.

---

## 5. Beyond Section 5 (lower priority)

- **Section 3 is 12 pages.** The new framing says the model is standard except for its materials block.
  The CET/CES nest algebra, the closed form of waste-management recycling, and most of §3.4 could move
  to the appendix. §3.4.2 and appendix C.1 also describe the waste-intensity procedure twice, in
  slightly different words.
- **The link between theory and model.** 5.3.1 explains c* through a channel the analytical model lacks.
  Once Peter's cost extension is in, 5.3.1 should point to it rather than to the gap.
- **The waste-trade wording in §4 (R2-2, Peter's A1) is still open** and belongs to revision-plan item
  (2).

# Referee comments, ownership, and status

*Is Recycling Wasted? Circular Economy and the Material Rebound Effect* — rejected at *Review of
Economic Studies* 2026-09-08 (R1 positive; R2, R4, R5 negative; no R3).

We are not resubmitting to the same journal, so nothing below is a rebuttal and there is no response
letter to write. The four reports are simply the best available list of what is wrong with the paper,
and this file is our working division of labour for fixing it before submitting elsewhere. Nothing needs
to be tracked as a change relative to the rejected version — the next reader has never seen it.

Comment IDs and clusters are from REVISION_PLAN.md §8, where every referee point has one unique ID. 

Owners: **P** = Peter (drafting) · **R** = Rasmus (code, simulations, some text) · **T** = Thor
(material and waste data). 

---
## 1. Clusters
### C1 — No welfare criterion  *(text = Peter, EV tables = Rasmus)*

Questions related to environmental costs, welfare criterion, and cost-effective design are addressed by:

* Peter sharpening the text: We do not include environmental costs, we discuss what policies deliver cuts in virgin material demand and when rebound effects occur.
* Peter introducing an externality in the analytical model.
* Rasmus adding EV measures in appendix. **DONE**. 
 
This covers IDs [R2-1, R4-1, R1-M4a] (and part of R1-M4c). The remaining comments from this cluster:

| ID  | Comment | Status |
| --- | --- | --- |
| R1-M4b | Instrument intensities are not equivalent across experiments | Rasmus: **DONE**. Added to appendix G1 |  
| R5-8 | "Could it be inefficiencies in markets for recycled materials that drive a wedge between privately and socially optimal behaviour…" | Peter: Ignore? |  


### C2 — Recycling is a free lunch  *(text = Peter, code and figures = Rasmus)*

Questions related to costless technology improvements are addressed by:
* Rasmus adds adhoc cost function and varies parameter to investigate when backfire occurs. Added as subsections in §5 and relevant appendices. **DONE**.
* Peter works in this channel in the analytical model and reads through draft.

This covers IDs [R4-2, R2-4a, R2-5a, R5-2]. The remaining comments from this cluster:

| ID  | Comment | Status |
| --- | --- | --- |
| R2-4b | Firms recover scrap from their own waste and cannot buy it from others, so the scrap market has no independent margin | Unassigned. Text only. |  
| R2-4c | Only the final goods sector generates recyclable scrap, which is never motivated; and the sector names are the wrong way round ("the material goods sector produces no materials in any physical sense") | Unassigned. Motivate the asymmetry, or rename. |  
| R4-2a | Say that the material-goods "sector" is really a materials aggregator, not a conventional production sector | Unassigned. One sentence in §2 |  


### C3 — The benchmark contradicts the calibration  *(Rasmus)*

Redefining the expected effect in shocks to measure marginal rate of substitution between virgin/recycled instead of 1-to-1 substitution:
* Rasmus resolves the simulations with updated definition of expected effect as the main definition. An appendix carries results with 1-to-1 substitution as definition to compare. **DONE**.
* Rasmus addresses smaller comments like title for table 15, sign of expected effect in E.2. **DONE**.

This covers IDs [R1-M2, R2-3, R2-3b, R1-b, R1-a].

### C4 — Contribution relative to the energy-rebound frontier  *(Peter)*

Comments related to (1) insufficient review of related literature from energy-rebound and (2) clearly distinguishing how the material rebound effect differs. Addressed by:
* Peter (more) clearly states how the material-rebound effect differs. 
* Rasmus (and Claude) has already added references to Fullerton and Ta (2020), Lemoine (2020), Dasgupta-Heal, Fullerton-Kinnaman, Gillingham et al., and the Khazzoom-Brookes condition of Saunders (1992). This is done in §1.1 and again in §5 regarding the parameters that determine when we have rebound backfiring. **Mostly done - Peter reviews this in his text pass.**

This covers IDs [R5-1, R4-3, R2-4, R5-7, R5-5].


### C5 — Closure: constant virgin price, fixed labour  *(Rasmus)*

Comments related to "the closure of the model" are addressed by:
* Rasmus simulates model with upward-sloping virgin supply. **DONE** (see §5.3.2).
* Rasmus carries out more sensitivity analyses varying parameters jointly. **DONE** (see §5.3).
* Peter addresses comments on what we are missing in our framework (e.g. R2-4d on missing resource scarcity and resource-security motivation).
* Peter decides if we want to address R5-4 on fixed labour supply in theoretical model --> proposition 1 is about diminishing returns, not substitution.

This covers IDs [R5-6, R5-3, R2-4d, R1-M3, R2-6, R5-4].


### C6 — Theory and quantitative model run in parallel *(Peter, Rasmus?)*

Comments related to the quantitative model (why dynamic, how it's related to GreenREFORM that supplies recycling-frontier targets) and how it's disconnected from theory:
* Peter sees if he can build in one more channel in the analytical model that better aligns it with the quantitative model.
* The text is polished to make sure that the reader understands that the quantitative CGE model is "standard" in most ways except for the material/waste/recycling part. Thus, the dynamics, the monopolistic competition etc. are not worth dwelling on. Emphasize that the GreenREFORM model does not have these things (material/waste/recycling) as we do. *Peter or Rasmus?* 

This covers IDs [R2-5b, R2-5c, R5-9, R4-4, R2-5d]. **Note: Referees point (correctly) to the fact that there are interesting dynamics that we do not have in the model. Waste stock, depreciation, investment in recycling capacity or better technology. I believe our current stance here is that we push this for a next paper - correct?**


### C7 — What "virgin material" actually measures  *(unassigned)*

This likely belongs to Thor (maybe some Peter?), but we did not assign this:

| ID  | Comment | Status |
| --- | --- | --- |
| R1-M1 | Footnote 14: raw materials are 0.26 % of virgin mass, and 86 of 102 commodities are semi-finished, some already containing recycled content — so an increase need not imply more extraction | *Unassigned*. Maybe Thor? |
| R1-M1a | Check abstract and sections §1 and §4 for how we refer to "virgin materials" and "primary natural resources" | *Unassigned*. Maybe Thor or Peter? |  
| R1-M1b | Embodied primary and recycled content sensitivity through | *Unassigned*. Drop? |  


### C8 — Waste-trade accounting and frozen margins  *(unassigned)*

This likely belongs to a combination of all three, but we did not assign this:

| ID  | Comment | Status |
| --- | --- | --- |
| R2-2 | Exported scrap is paid for, not paid to dispose of, yet equations (19)–(20) treat waste export as a purchased foreign service | *Unassigned* - review text. Investigated — **not a defect**; primary waste carries no trade values, foreign treatment is priced as domestic, and the positively-priced scrap R2 cites (HS 3915, 7404, 4707, 4004) is classified as recycled material in our mapping |
| R2-2a | Recycled plastic is priced at 1.96 DKK/kg while primary waste $W$ has no price row: "the same physical material is a good in one flow and a liability in another" | *Unassigned* - review text (explain classification?) |
| R2-2b | The export share and the landfill share are both fixed, so no scenario can move waste between domestic treatment, export and landfill | *Unassigned*. Real question. Investigate extensions and put in appendix somewhere? Drop? |  
| R2-7, R2-7a | §4.2 says we "estimate" a common price — nothing is estimated, it is a construction; and 2020 falls inside the post-2017 reorganisation of European plastic-waste flows | *Thor*. |

---

## 2. What has already been done

| Bullet | Done |
|---|---|
| **Welfare criterion** | Consumption-equivalent EV from lifetime utility (CRRA $\theta = 2$ over the GHH composite), a money metric, and the break-even social cost $s^*$. The terms-of-trade check shows the taxes' positive EV is an Armington artefact, and it is written up that way. Now a dedicated appendix, with a short pointer from the policy section. |
| **Recycling is a free lunch** | The cost of improvement $\gamma_m p_{n^*} = c\,(p_{m,R} + p^{W,ext}_{s,m})$, with the baseline untouched, and a sweep over $c$. Virgin use crosses zero at $c^* = 1.017$ (experiment 1) and $1.008$ (experiment 2a) — **exactly at private break-even**. Linear in $c$, stable from 2030 to 2050, robust across the elasticity. Merged with the old "remarks" subsection so the costly case now closes §5.1 rather than trailing it. |
| **Benchmark contradicts the calibration** | Settled analytically: $\mathrm{Rb} > 1 \iff \Delta Q_V > 0$ for *any* negative benchmark, so the benchmark scales the distance from one but cannot move an experiment across it. The price-ratio benchmark $(p_R/p_V)\,\Delta^{exp}$ is now the definition used throughout the paper, and the one-for-one convention has its own appendix with both sets of rates side by side. R2's direction of concern is wrong, and the paper now says so. |
| **Contribution vs energy efficiency** | §1.1 engages Khazzoom (1980), Saunders (1992), Gillingham et al. (2016), Lemoine (2020), Fullerton and Ta (2020), Fullerton and Kinnaman (1995) and Dasgupta and Heal (1974), with a paragraph on the three differences: joint product, a second private return through avoided disposal, mass balance. |
| **Closure / constant virgin price** | Labour supply *is* endogenous (Frisch 0.1, moves 0.01 %), so R5-4's "labour is fixed" can be answered factually. An upward-sloping supply of virgin materials is now implemented and swept (§5.3.2). |
| **Theory and quantitative model in parallel** | The elasticity sweep over $\sigma \in [0.1, 1.5]$ with recalibration at each value: $c^* \approx 1$ throughout, and $c^*$ is benchmark-invariant since it is the point where $\Delta Q_V = 0$. **The elasticity sets the size of the rebound, the cost share sets its sign.** This now leads a new §5.3, "What makes recycling backfire?", which replaces the old robustness subsection; the old robustness pointer is its closing subsubsection. |
| **What virgin material means** | Nothing. |
| **Waste trade and frozen margins** | The R2-2 investigation above. |

---

## 3. Two experiments added on 2026-09-15

### The supply of virgin materials (C5, R5-6, R5-3, R2-4d) — new §5.3.2

Between 77 % and 100 % of the virgin metal, paper, plastic and rubber used in Denmark is imported at a
price the model holds fixed. The experiment lets that price rise with the quantity used,

$$\frac{p^F_{m,V,t}}{\bar p^F_{m,V}} = \left(\frac{X_{m,t}}{X^{\text{base}}_{m,t}}\right)^{\psi},$$

solved as a damped fixed point. The rule binds with equality along the baseline path, so the baseline is
untouched, nothing is recalibrated, and $\psi = 0$ nests the published model exactly (verified). If
Denmark alone improves its recycling, $\psi = \omega/\eta$ with $\omega$ our share of the world market —
effectively zero; if every country improves at once, $\omega = 1$ and $\psi = 1/\eta$, so
$\psi \in [0.5, 2]$ spans world supply elasticities from 2 down to 0.5.

| $\psi$ | $c=0$ | $c=0.5$ | $c=1$ | $c=1.5$ | Rb at $c=0$ | $c^*$ |
|---|---|---|---|---|---|---|
| 0 | +1.59 % | +0.78 % | +0.02 % | −0.70 % | 2.25 | 1.017 |
| 0.25 | +1.38 % | +0.68 % | +0.02 % | −0.62 % | 2.09 | 1.017 |
| 0.5 | +1.23 % | +0.60 % | +0.02 % | −0.55 % | 1.96 | 1.016 |
| 1 | +1.00 % | +0.49 % | +0.01 % | −0.45 % | 1.79 | 1.016 |
| 2 | +0.74 % | +0.36 % | +0.01 % | −0.34 % | 1.58 | 1.015 |

An upward-sloping supply curve damps the response in both directions — less backfire when the improvement
is free, less saving when it is costly — and **leaves $c^*$ essentially untouched**, moving it by 0.002
over a fourfold change in the supply elasticity. That is not a numerical accident: where virgin use is
unchanged, $X_m = \bar X_m$, so the supply rule returns the baseline price and the feedback vanishes
exactly at the point where the rebound changes sign. The closure R5-6 objects to scales the rebound effect;
it cannot decide whether recycling backfires. Implementation in appendix E.

### Policy instruments at matched intensity (C1, R1-M4b) — new appendix subsection

Each instrument scaled to deliver the same outcome, a 1 % (23.1 kt) cut in virgin material use in 2030,
with the rate for the price instruments solved for:

| Instrument | Intensity needed | Δ recycled | Real GDP | EV |
|---|---|---|---|---|
| Virgin material tax | 1.24 % | +0.45 % | −0.017 % | +0.007 % |
| Waste tax | 3.75 % | −3.19 % | −0.088 % | +0.004 % |
| Textile recycling target | cannot reach it | — | — | — |
| Recycled material subsidy | cannot reach it | — | — | — |

The waste tax costs five times the output of the virgin tax for the same tonnage, and the reason is
visible in the recycled column: the virgin tax meets part of the target by substitution towards recycled
material, while the waste tax taxes recycled material's own waste content and so has to contract
everything. The mandate leaves virgin use marginally *higher* even at a 100 % textile target, and the
subsidy raises it at every rate. The ranking in the welfare appendix is therefore not an artefact of the
intensities the instruments happened to be applied at.

One point excluded: the recycled material subsidy at an intensity of 0.5 returns a lifetime utility
identical to the baseline to machine precision, which is a solver artefact rather than a result. It sits
far outside the range the paper discusses and nothing depends on it; the virgin-use column already rises
monotonically in the subsidy rate without it.


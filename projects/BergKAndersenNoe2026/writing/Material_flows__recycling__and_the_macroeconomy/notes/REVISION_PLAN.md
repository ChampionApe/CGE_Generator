# Revision plan — *Is Recycling Wasted? Circular Economy and the Material Rebound Effect*

**Manuscript:** MS-38546, *Review of Economic Studies*
**Reports received:** R1, R2, R4, R5 (four reports; no R3 in the folder)
**Plan prepared:** 2026-09-14
**Comment IDs:** every referee point carries one unique ID; the full index is §8. `responsibilities.md` references those IDs and adds nothing of its own.

---

> **Status 2026-09-14.** Decision was a reject (no R3). Stage 0 and Stages 2–3 items 1, 2, 5 are done and in the paper;
> see `notes/REVISION_NOTE.md` (findings, results, regeneration recipe) and `RESEARCH_LOG.md`. The mass-balance
> correction of the internal-recycling block (note §3) changed the headline numbers; the plan below is the pre-correction triage.

---

## 1. Where the referees stand

| | Tone | Core demand |
|---|---|---|
| **R1** | **Positive.** "Does a fantastic job… deserves speedy publication" | Four fixable majors; accepts the project as framed |
| **R2** | **Detailed, constructive, damning in places** | The model has no welfare criterion; the headline number may be a definitional artifact |
| **R4** | **Sceptical about fit** | "More like a sophisticated quantitative circular-economy exercise than a sufficiently broad economics contribution for the *Review of Economic Studies*" |
| **R5** | **Reject-leaning.** "Simply does not do enough for me" | Theory sits behind the rebound frontier and does not cite it; rebuild toward Fullerton–Ta and Lemoine |

This is a wide spread, and it is the spread — not any single report — that defines the task. R1 would publish nearly as-is. R5 wants a different theory paper. R2 and R4 sit between, and both land on the same missing ingredient.

**Do not treat this as four independent lists.** Three of the four reports converge on one architectural fact with two faces, and that convergence is what a revision has to answer.

---

## 2. Cross-cutting clusters, ranked

### C1 — There is no welfare criterion *(all four referees)*

> R2-1: "There is no environmental cost anywhere in the model, and the paper's conclusions require one."
> R4-1: "Virgin-material use is not itself a welfare criterion… the equilibrium is efficient."
> R1-M4a: abstract promises cost-effective design; experiments report neither welfare nor equivalent variation.
> R5-8: "could it be inefficiencies in markets for recycled materials that drive a wedge between privately and socially optimal behavior?"

**Verified against the manuscript.** Word counts in the full text:

| term | occurrences |
|---|---|
| `welfare` | **0** |
| `equivalent variation` | **0** |
| `damage` | **0** |
| `social cost` | **0** |
| `externalit*` | 2 |

R2's claim is exactly right, not rhetorical. The consequence R2 draws is the dangerous part: with no damage function, **the virgin-material tax recommended in §6 is a pure distortion**, the GDP and consumption losses in §5.2 are not a "trade-off" but the whole result, and "well-designed" (line 57, line 1549) and "cost-effective" (line 23, abstract) have nothing behind them.

§1.2 pre-empts this — "the material rebound effect does not relate material use to the environmental impact… such assessments are very difficult to make" — and R2 explicitly rejects that defence: *"I do not think this is fixed in section 1.2."*

**The defence will not hold a second time.** Declining to quantify damages is a legitimate scope choice; recommending a tax and calling it cost-effective is not, without one. The two cannot coexist.

### C2 — Recycling is a free lunch, so the scale effect is built in *(R2, R4, R5)*

> R4-2: $R_S = R_V + \varphi R_R$ — "no labor, capital, energy, transportation, or other cost of turning scrap into usable recycled material. Thus an improvement in $\varphi$ essentially makes material services cheaper for free, which naturally generates a scale response."
> R2-4a: "The constraint $R_R = \kappa R$ ties recovery mechanically to the firm's own material purchases, at no cost, so an improvement in sorting is a free lunch and **the scale effect appears by construction**."
> R5-2: "it is important to model how policies to improve efficiency (here recycling) must increase costs (or else they would be nonbinding)."
> R2-5a: the headline experiments shock $\xi_m$, "a parameter with no cost data behind it, set ten percentage points below the external rate by assumption, governing a mechanically determined flow."

**This is the most dangerous cluster, because it threatens the sign of the headline result, not its magnitude.** R2 names the reason: Fullerton and Ta (2020) show that once the cost of achieving an efficiency improvement is accounted for, **rebound can reverse sign** relative to the costless case. R2 is explicit that this "bears on whether the headline result holds at all rather than only on its size."

Both R2 and R4 ask the same concrete question: does backfire survive when recycling requires real resources? Neither will accept an argument in place of a computation.

### C3 — The benchmark contradicts the calibration *(R1 and R2, independently)*

> R1-M2: "Experiments 1–3 and 6 assume that one additional tonne of recycled material displaces one tonne of virgin material. Concurrently, §3.2 states that relative prices can imply several units of recycled material are required to provide the service of one virgin unit. Please fix this discrepancy."
> R2-3: "The model rules this out: virgin and recycled materials are imperfect substitutes in a CES nest… Measuring the model against a counterfactual it has already assumed away builds a gap into the definition, and **a rebound rate above one may be reflecting that inconsistency rather than a genuine response**."

**Verified.** Appendix E.1 defines $\Delta^{exp}_m \equiv -\Delta Y_{m,R}$ — one-for-one displacement — and E.2 and E.3 repeat "displacing virgin materials one-for-one." Meanwhile §3.2 reads the virgin–recycled price ratio as a technical substitution rate well away from unity.

Two referees arriving at this independently, one of them otherwise enthusiastic, makes it the single most citable objection in the file. **A rebound rate of 1.33 against a benchmark the model contradicts is not evidence of backfire.**

R2 adds that Definition (1) is written in absolute changes with implicit sign conventions, is undefined when $\Delta^{exp}_m = 0$, and therefore **exists for only four of seven experiments and is missing for three of the four policy instruments — including the virgin-material tax §6 recommends.**

### C4 — Contribution relative to the energy-rebound frontier *(R2, R4, R5)*

> R2-4: with CES, constant virgin price, fixed labour and CRS, Proposition 2 "is the Jevons paradox in its modern form: the Khazzoom–Brookes condition, derived in a neoclassical growth model by Saunders (1992)… **recycling does not change the condition**."
> R5-1: "it sits well behind the frontier on rebound effects (and does not cite the frontier papers!)" — Fullerton and Ta (2020, JPubE), Lemoine (2020, EER).
> R4-3: missing Dasgupta–Heal, Fullerton–Kinnaman on recycling and waste policy, Gillingham et al. (REEP).

**Verified — the citation gap is real.** Occurrences in the manuscript: `Fullerton` **0**, `Lemoine` **0**, `Khazzoom` **0**, `Gillingham` **0**, `Dasgupta` **0**, `Kinnaman` **0**.

One nuance worth holding onto: the paper *does* cite Jevons (1865) and Saunders — but **Saunders (2014)**, *Ecological Economics*, not the **Saunders (1992)** *Energy Journal* paper R2 points to. So the paper is not unaware of the lineage; it engages a later, more peripheral entry in it. That is a partial defence on awareness, and no defence at all on the substance of R2's objection, which is that Proposition 2 restates a known condition without recycling changing it.

R5-7 frames the same issue as the paper's central unanswered question: *what is qualitatively different about recycling, relative to energy efficiency?* Until that is answered, R4's "not broad enough for ReStud" and R2's "say what is different about that setting" both stand.

### C5 — Closure: constant virgin price, fixed labour *(R1, R2, R5)*

> R5-6: "I do not like that virgin resources are here exogenously supplied at a constant price. That is a severe shortcut in a general equilibrium paper."
> R5-4: "Labor is fixed and there is no leisure choice… The production function is nominally a function of labor and resources, but given that labor is fixed, it is really only a function of resources. In that light, **Proposition 1 is really about diminishing returns to resource use**."
> R2-4d: "A constant virgin price removes resource scarcity from the model, which weakens the resource security motivation."
> R1-M3: Appendix F varies parameters one at a time while retaining the same foreign-price, fiscal, labour-supply and dynamic closures, so "it cannot show which joint assumptions are necessary for backfire."

R5's reading of Proposition 1 is the sharpest single sentence in the four reports: if labour is fixed and there is no leisure margin, the "substitution effect" the paper analyses is not substitution in the sense the rebound literature means. This needs either a correction or a very clear rebuttal.

### C6 — Theory and quantitative model run in parallel *(R2, R4, R5)*

> R2-5b: "I do not understand why the quantitative model needs to be dynamic. There is no investment in recycling capacity, no adoption decision, no stock of materials that returns later as waste, and no resource depletion." R2-5c: monopolistic competition is "introduced in §3.2 and then plays no role."
> R5-9: "I find the numerical model to be disconnected from the theory (eg now we have dynamics?)."
> R4-4: wants *deeper* dynamics — "today's material use creates future scrap, virgin resources can be exhaustible."

**These pull in opposite directions and cannot both be satisfied by the same edit.** R2 offers the cleaner test: *if these features matter, show a case where they change a conclusion; if not, go static.* R4 wants genuine intertemporal structure. The reconciling move is to add a real dynamic mechanism — a material stock that returns as scrap, or exhaustibility — which satisfies R4 and gives R2 the demonstration it asks for. Stripping to static satisfies R2 and forecloses R4's route to "substantially elevate the paper."

**This is a strategic fork, not a technical one.** See §6.

### C7 — What "virgin material" actually measures *(R1 only, but sharp)*

> R1-M1: "Footnote 14 states that raw materials constitute only 0.26% of measured virgin-material mass; almost the entire category consists of semi-finished products, some of which may already contain recycled content. The headline outcome therefore measures commodities classified as non-secondary inputs, not primary extraction, **meaning an increase need not imply greater extraction or geopolitical dependence**."

**Verified, and the problem reaches the abstract.** Footnote 14 reads: *"in 2020, raw materials constituted only 0.26% of the total weight of virgin materials, which we classify as 'virgin' to maintain the distinction between virgin and recycled materials, even though some semi-finished products may already contain some recycled content."* Of 102 virgin-material commodities, 16 are raw materials and **86 are semi-finished products**.

Meanwhile the abstract's first sentence equates the two directly: *"use of virgin materials (primary natural resources)."*

Only one referee raises this, but it is the kind of point that, once made, cannot be un-made — it goes to what the headline number *is*. The resource-security and geopolitical framing in the introduction depends entirely on the equation R1 is rejecting.

R1 offers two exits: **R1-M1a, narrow the terminology and claims**, or **R1-M1b, estimate primary and recycled content embodied in semi-finished products** and show the backfire result survives alternative classifications. The second is far stronger, and there is existing machinery for it — `A_EmbodiedMaterials.ipynb` already computes embodied material intensities as a post-solution routine.

### C8 — Waste-trade accounting and frozen margins *(R2 only)*

> R2-2: exported recyclable plastic and scrap "leave the country at positive unit values, bought by firms abroad as production inputs, so **the exporter is paid rather than paying**" — but equations (19)–(20) treat waste export as a purchased foreign service.
> R2-2a: "Table 2 prices recycled plastic at 1.96 DKK/kg as a positively valued commodity, while primary waste $W$ has no price row at all and appears only as a cost of disposal. The same physical material is a good in one flow and a liability in another."
> R2-2b: the export share $\epsilon^D_m$ and the landfill share are both fixed, so "none of the seven scenarios can move waste between domestic treatment, export, and landfill."
> R2-7 / R2-7a: §4.2 says the authors "estimate" a common price — "Nothing is estimated: the price is a trade-weighted average of unit values across CN8 lines, which is a construction." And a 2020 cross-section "mixes a technical degradation rate with whatever the world waste market happened to be doing that year," with 2020 falling inside the post-2017 reorganisation of European plastic waste flows.

This is one referee, but it is a **correctness** claim about the calibration, not a modelling preference — and the price ratio it concerns is doing structural work (C3). Treat the sign question as a bug to be checked, not an argument to be won.

---

## 3. Triage

**Priority key** — `P0` result-critical, could change the headline · `P1` framing-critical, required for an economics journal · `P2` substantive addition · `P3` cheap correction · `PB` candidate pushback

| ID | Point | Cluster | Pri | Disposition |
|---|---|---|---|---|
| R1-M2 / R2-3 | One-for-one benchmark contradicts CES calibration | C3 | **P0** | Recompute; report both benchmarks |
| R2-4a / R4-2 / R5-2 | Costless recycling builds in the scale effect | C2 | **P0** | Add resource cost; re-run |
| R2-5a | $\xi_m$ shock is costless and has no cost data | C2 | **P0** | Attach a cost; cite Fullerton–Ta |
| R2-2 | Waste export has the transaction sign reversed | C8 | **P0** | Verify as a bug first |
| R1-b | E.2 expected-effect sign | — | **P0** | Verify; may move exp. 3 number |
| R2-1 / R4-1 / R1-M4a | No welfare criterion, no damages | C1 | **P1** | Add social cost over a range |
| R1-M1 | "Virgin" is 99.74% semi-finished, not primary | C7 | **P1** | Estimate embodied primary content |
| R5-1 / R4-3 | Frontier rebound literature uncited | C4 | **P1** | Engage, don't just cite |
| R2-4 | Prop 2 restates Khazzoom–Brookes | C4 | **P1** | Concede + state what differs · partial `PB` |
| R5-4 | Prop 1 is diminishing returns, not substitution | C5 | **P1** | Correct or rebut directly |
| R5-6 / R5-3 / R2-4d | Constant virgin price removes scarcity | C5 | **P1** | Endogenise or justify explicitly |
| R2-7a | Price ratio conflates technology with market conditions | C8 | **P1** | Reword "estimate"; address base year |
| R2-6 | Report elasticity as sufficient statistic, show sign-switch threshold | C4/C5 | **P2** | **Do this — high value, low cost** |
| R1-M3 | Appendix F cannot identify *joint* assumptions | C5 | **P2** | Joint variation over key nest |
| R2-5b / R2-5c / R5-9 | Why dynamic? Monopolistic competition idle | C6 | **P2** | See §6 fork |
| R4-4 | More ambitious question: circularity and growth | C6 | **P2** | See §6 fork |
| R2-2b | Frozen disposition margins; no mismanagement state | C8 | **P2** | Open at least one margin |
| R5-5 | Propositions don't sign effects or give magnitudes | C4 | **P2** | Strengthen or justify |
| R1-M4b | Instrument intensities not equivalent across experiments | C1 | **P2** | Re-run at matched intensity |
| R1-a | Table 15 titled $\beta_m$, varies a target | — | **P3** | Retitle — footnote (a) already says so |

### Where a defence is available

Only three, and none of them is a place to spend much credit:

- **R2-4 (Khazzoom–Brookes).** The paper does cite Saunders and Jevons, so "unaware of the lineage" is wrong. But R2's actual claim — that recycling does not change the condition — is unanswered, and conceding it while stating what *is* different is stronger than defending the derivation.
- **R2-5b (why dynamic).** Legitimate to answer with a demonstration rather than a redesign, on R2's own terms: show one conclusion that changes.
- **§1.2 (declining to quantify damages).** Defensible **only** if the policy recommendations and "cost-effective" language go. Keeping both is not available.

Note the asymmetry: R1's four majors are all addressable within the paper's current architecture. R5's are not. Any response that satisfies R1 and not R5 leaves the manuscript where it started.

---

## 4. Sequencing

The ordering matters more than usual here, because **two cheap computations determine whether the headline survives** — and there is no point reframing a result that may not hold.

### Stage 0 — Does the headline survive? *(do first, before any writing)*

1. **Recompute the rebound rates against a substitution-consistent benchmark** (C3). Replace one-for-one displacement with a benchmark that respects the calibrated CES nest and relative prices. Report both. R2 asks precisely this: *"how much of the backfire effect survives it."*
2. **Re-run the headline experiments with costly recycling** (C2) — a labour or processing-cost requirement in the recycling technology, and a cost attached to the $\xi_m$ shock. Fullerton and Ta (2020) is the stated reason to expect the sign to move.
3. **Check the E.2 sign** (R1-b) and the **waste-export transaction sign** (R2-2). Both are correctness checks, both cheap.

**Stage 0 is a genuine risk to the paper, and that is the reason to run it first rather than last.** If backfire survives both, the paper is much stronger and every later section is written from a secure position. If it does not, the contribution changes shape — and that must be known before a single paragraph of response is drafted.

### Stage 1 — Decide the paper's identity

Resolve the §6 fork below. Everything in Stages 2–3 depends on it.

### Stage 2 — Framing and scope

4. Welfare and damages (C1) — results over a range of assumed social costs, per R4's explicit suggestion. This also repairs R1-M4a and R1-M4b, and gives §6 its missing foundation.
5. Virgin-material definition (C7) — embodied-content estimate via the existing routine, plus terminology correction in the abstract and §1.
6. Literature engagement (C4) — Fullerton–Ta, Lemoine, Fullerton–Kinnaman, Dasgupta–Heal, Gillingham et al. Framed around what recycling adds, not as a citation patch.

### Stage 3 — Theory and identification

7. Closure (C5) — endogenous virgin price and/or a labour margin, or an explicit defence of their absence. Address R5's reading of Proposition 1 head-on.
8. **Elasticity as sufficient statistic (R2-6)** — report the calibrated counterpart of the Proposition 2 elasticity, present the main result as a function of it, and show where the sign switches and how far the calibrated value sits from that threshold. *This is the best value-for-effort item in the whole file:* it answers R2-6 and R1-M3, ties §5 back to §2, and directly addresses R5's "theory and quantitative model are disconnected."
9. Disposition margins (C8) — open export/landfill/domestic-treatment substitution in at least one scenario.

### Stage 4 — Response letter and manuscript sync

10. Draft the letter (skeleton in §5), then verify every promised change exists in the manuscript, verbatim, with no orphans in either direction.

---

## 5. Response letter skeleton

Structure per comment — six beats, stopping at the artifact:

1. **Thank and validate** — name what is right about the comment, specifically
2. **Concede** — take the actionable point first, before any explanation
3. **Clarify intent** — design rationale, or correct a misreading
4. **State the change precisely** — "added §X.Y", "Table N recomputed", not "we have revised"
5. **Show the artifact** — quote the revised text or the new number, with a varied lead-in
6. **Stop** — no closing thanks on every item; once per referee is enough

Open with a **1–2 page overview letter** ahead of the per-referee sections, covering:

- what Stage 0 found, stated plainly, including any result that moved;
- the welfare criterion now in the model, and what it does to the §6 recommendations;
- the answer to R5's and R4's question — *what is qualitatively different about recycling relative to energy efficiency* — in one paragraph, near the top;
- the terminology correction on "virgin materials," volunteered rather than buried.

Handle the shared clusters **once in the overview** and cross-reference from each referee's section. Answering C1 four times in four different voices invites four different readings of what you did.

### Two rules worth holding to

- **Verify every number against the recomputed tables before it enters the letter.** Blue text — anything you quote as a change — receives the harshest scrutiny in the next round. Where unsure, weaken or omit.
- **Never announce a non-change.** If a section is unchanged, say nothing about it.

---

## 6. Decisions for the coauthors

These are yours, not mine, and Stages 2–4 cannot be written until they are settled.

1. **The C6 fork — richer or simpler?** R2 wants the dynamics justified or dropped; R4 wants them deepened into exhaustibility and scrap stocks. R4's route is the one that answers "not broad enough for *ReStud*"; R2's is far cheaper and would satisfy R2 alone. These are different papers.
2. **How far to follow R5?** R5 asks for a rebuild toward Fullerton–Ta and Lemoine, with endogenous resource markets and costly efficiency improvement. Following it fully is close to a new theory section. Not following it at all leaves the most negative report unanswered. The editor's letter should decide this — which is why it is needed first.
3. **Welfare: full damages, or a range?** R4 offers the cheaper exit explicitly — *"or at least show results over a range of assumed social costs."* Taking it preserves the §1.2 scope argument while restoring a basis for §6.
4. **If Stage 0 moves the headline, what is the paper?** Worth agreeing in advance, while the answer is still hypothetical, rather than under time pressure after the fact.

---

## 7. One-line summary

Three of four referees say the same thing in different registers: **the model has no welfare criterion and recycling costs nothing, so the scale effect is assumed rather than found** — and two referees, independently, say the headline rebound rate is measured against a benchmark the model itself rules out. Establish whether backfire survives a substitution-consistent benchmark and a costly recycling technology before writing anything else.

---

## 8. Comment index

Every distinct referee point, in the order it appears in its report, with the cluster that owns it.
These IDs are the ones `responsibilities.md` cites; nothing outside this table is a valid reference.

Letters are sub-points of a numbered point. They are historical rather than alphabetical in three
places — `R2-2`/`R2-2a`/`R2-2b`, `R2-3`/`R2-3b` and `R2-5a`–`R2-5d` were lettered as the points were
first triaged, not in report order — and they are kept that way so that earlier references stay valid.

Five points — R1-M4c, R2-4b, R2-4c, R2-5d and R4-2a — were picked up late and are listed in their
cluster in `responsibilities.md` without an owner.

### R1 — MAJOR [1]–[4], MINOR [a], [b]

| ID | Point | Cluster |
|---|---|---|
| R1-M1 | §1 and §4 equate virgin materials with primary natural resources, but footnote 14 puts raw materials at 0.26 % of virgin mass | C7 |
| R1-M1a | First exit offered: narrow the terminology and the claims | C7 |
| R1-M1b | Second exit offered: estimate primary and recycled content embodied in semi-finished products, and show backfire survives | C7 |
| R1-M2 | Experiments 1–3 and 6 assume one-for-one displacement while §3.2 says relative prices imply otherwise | C3 |
| R1-M3 | Appendix F varies parameters one at a time under unchanged closures, so it cannot identify the *joint* assumptions behind backfire | C5 |
| R1-M4a | Neither welfare nor equivalent variation is reported, though the abstract promises cost-effective design | C1 |
| R1-M4b | The experiments compare non-equivalent instrument intensities | C1 |
| R1-M4c | Nor is fiscal incidence or resource-security outcome reported | C1 |
| R1-a | Table 15 claims to vary $\beta_m$ but varies a target | C3 |
| R1-b | The expected effect in experiment 3 has the wrong sign in E.2 | C3 |

### R2 — points 1–7

| ID | Point | Cluster |
|---|---|---|
| R2-1 | There is no environmental cost, damage function or welfare criterion anywhere in the model; the §1.2 defence is explicitly rejected, and a virgin-material tax is therefore a pure distortion | C1 |
| R2-2 | Waste export is modelled as a purchased foreign service, but recyclable scrap leaves at positive unit values — the exporter is paid rather than paying | C8 |
| R2-2a | Recycled plastic is priced at 1.96 DKK/kg while primary waste $W$ has no price row: the same material is a good in one flow and a liability in another | C8 |
| R2-2b | Export and landfill shares are both fixed, so no scenario can move waste between domestic treatment, export and landfill; no mismanagement margin, no capacity-constrained destination | C8 |
| R2-3 | The expected effect assumes one-for-one displacement, which the CES nest and the calibrated prices rule out; report the rate against a benchmark that respects the substitution rate | C3 |
| R2-3b | Definition (1) is in absolute changes with implicit signs, undefined at zero, and so missing for three of the four policy instruments | C3 |
| R2-4 | Proposition 2 is the Khazzoom–Brookes condition of Saunders (1992) and recycling does not change it; say what is different about this setting | C4 |
| R2-4a | $R_R = \kappa R$ ties recovery mechanically to the firm's own purchases at no cost, so the scale effect appears by construction | C2 |
| R2-4b | Firms cannot buy scrap from others or use their own at a cost, so the scrap market has no independent margin | C2 |
| R2-4c | Only the final goods sector generates recyclable scrap, unmotivated; and the sector names are the wrong way round | C2 |
| R2-4d | A constant virgin price removes resource scarcity, which weakens the resource-security motivation | C5 |
| R2-5a | The headline shock is to $\xi_m$, a parameter with no cost data behind it; Fullerton and Ta (2020) show a costly improvement can reverse the sign | C2 |
| R2-5b | Why does the quantitative model need to be dynamic? No investment in recycling capacity, no adoption decision, no material stock, no depletion | C6 |
| R2-5c | Monopolistic competition is introduced in §3.2 and then plays no role | C6 |
| R2-5d | Say plainly what the eleven-sector model does that GreenREFORM, which supplies its targets, cannot | C6 |
| R2-6 | Report the calibrated counterpart of the Proposition 2 elasticity and present the results as a function of it, showing where the sign switches | C5 |
| R2-7 | §4.2 says the price is "estimated"; it is a trade-weighted average of CN8 unit values, i.e. a construction | C8 |
| R2-7a | A price ratio from one cross-section mixes a technical degradation rate with world-market conditions, and 2020 sits inside the post-2017 reorganisation of European plastic-waste flows | C8 |

### R4 — comments 1–4

| ID | Point | Cluster |
|---|---|---|
| R4-1 | Virgin-material use is not itself a welfare criterion and the equilibrium is efficient; value the external costs, "or at least show results over a range of assumed social costs" | C1 |
| R4-2 | $R_S = R_V + \varphi R_R$ carries no labour, capital, energy or transport cost, so improving $\varphi$ makes material services cheaper for free | C2 |
| R4-2a | Say that this "sector" is a materials aggregator rather than a conventional production sector | C2 |
| R4-3 | Engage the literature, not just cite it: Dasgupta–Heal, Fullerton–Kinnaman, Gillingham et al. | C4 |
| R4-4 | A more ambitious question: today's material use creates future scrap, virgin resources can be exhaustible — connect circularity to growth and scarcity | C6 |

### R5 — unnumbered; numbered here by order of appearance in the report

| ID | Point | Cluster |
|---|---|---|
| R5-1 | The theory sits well behind the frontier on rebound effects and does not cite it: Fullerton and Ta (2020), Lemoine (2020) | C4 |
| R5-2 | Policies to improve efficiency must increase costs, or else they would be nonbinding | C2 |
| R5-3 | Model the underlying markets — in the virgin resource, and in other inputs such as labour | C5 |
| R5-4 | Labour is fixed with no leisure choice, so there is no real substitution and Proposition 1 is about diminishing returns | C5 |
| R5-5 | The two propositions do not sign key effects, speak only to whether backfire happens rather than to the magnitude of rebound, and teach little about mechanisms | C4 |
| R5-6 | Virgin resources are exogenously supplied at a constant price — a severe shortcut in a general equilibrium paper | C5 |
| R5-7 | Consider what is qualitatively different about this application, relative to energy efficiency | C4 |
| R5-8 | Could inefficiencies in markets for recycled materials drive a wedge between privately and socially optimal behaviour, even given corrected resource prices? | C1 |
| R5-9 | The numerical model is disconnected from the theory ("now we have dynamics?") and the experiments are not especially enlightening | C6 |

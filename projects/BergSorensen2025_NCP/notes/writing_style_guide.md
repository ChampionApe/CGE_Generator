# Writing style guide — Berg & Sørensen, "The National Carbon Price and Welfare on Alternative Paths to Net Zero Emissions"

Derived from the draft in `local/NCP_0909_0826` (main text ≈ 10,000 words, appendices ≈ 11,500).
Purpose: let anyone drafting or revising text for this paper (and its appendices, response letters,
and presentations) match the existing voice and conventions without re-reading the whole paper.

Part 1 describes the voice as it is. Part 2 fixes the conventions to apply going forward, choosing
one option wherever the current draft is split. Part 3 is a pre-flight checklist.

---

## Part 1 — Voice and structure

### 1.1 Register

Classical public-economics exposition in the Sørensen tradition: formal but conversational,
first-person plural throughout, every equation followed by a plain-English reading of its terms.
The paper speaks *to* the reader and tells them where they are.

- **Person.** Always "we"/"our". Never "I", never passive "it is shown that" when "we show" works.
  Density is high (roughly one "we" per 100 words) and that is fine; it is the house style.
- **Tense.** Present tense for describing the model, the calibration, and what figures show
  ("Figure 5.1 shows", "the firm chooses"). Past tense is reserved for the conclusion's summary of
  what was done ("We investigated three climate policies") and for data description
  ("Denmark had a differentiated carbon tax in 2019").
- **Hedging is deliberate and calibrated.** Quantitative claims carry a hedge proportional to
  their robustness: "appears to be modest", "seems negligible", "may be explained by",
  "could be", "suggestive rather than conclusive". Theoretical results are stated flatly
  ("we show", "yields", "delivers"). Do not strip the hedges from the empirical claims, and
  do not add hedges to the theory.
- **Magnitude vocabulary** for the headline result, in descending strength: "minuscule",
  "negligible", "minimal", "modest", "small". "Minuscule" already appears three times in §5–6;
  do not add more.
- **Signposting.** Sections open with a purpose sentence and close with a hand-off.
  Stock phrases in use: "To pave the way for…", "As a guide to understanding…",
  "We now turn to…", "This completes our description of…", "We are now ready to…",
  "The key question is:". Reuse these rather than inventing new ones.
- **Reader-facing intuition markers.** "This may be explained as follows:", "Intuitively,",
  "Note that", "We see that", "Thus", "In other words". One per paragraph at most.

### 1.2 Sentence and paragraph shape

- Sentences are long but linear: one main clause, qualifications attached with "since",
  "whereas", "so that", "which". Semicolons are rare; colons introduce lists and explanations.
- Enumerations inside prose use "(i) … (ii) … (iii)" for scenarios and
  "First, … Second, … Third, …" (or "Fourth and finally,") for arguments and findings.
  Both patterns are established; do not switch to bullet lists in the main text.
- Paragraph pattern for a modelling block:
  1. one sentence stating what the agent does or what the assumption is,
  2. the equation with `\label`,
  3. "where …" listing every new symbol,
  4. one to three sentences of economic interpretation,
  5. optionally a footnote with the technical caveat or the appendix pointer.
- Paragraph pattern for a result:
  1. name the figure/table,
  2. "We see that …" with the observation,
  3. the mechanism from §2 that explains it,
  4. where relevant, cross-reference the sensitivity run that confirms the mechanism.
- Theory is organised as **cases** ("Case A: A Hotelling benchmark.", "Case B: …") each opened
  with "Suppose first that …" / "Now let …" / "Finally, we consider …", each shutting down all
  but one channel, and each ending on a named result ("delivers the modified Hotelling rule").
  Equations carry `\underbrace{...}_{\text{smoothing}}` labels for the economic forces.
- Footnotes carry: institutional facts (US and Paris), modelling caveats that would derail the
  paragraph, appendix pointers, and data-access notes. They do not carry results.

### 1.3 How the argument is framed

- The unit of analysis is the **country**; the object is the **national carbon price**, defined
  once in §1 as "the marginal social cost of achieving the planned emission cut".
- Three policy rules, always in this order and always with these labels:
  (i) the **linear emissions reduction path**, (ii) the **Hotelling rule** (with a carbon budget),
  (iii) the **optimal time path** (with the same carbon budget). Short forms in figures and
  tables: *Linear reduction*, *Hotelling (CB)*, *Optimal (CB)*.
- Two mechanisms drive deviations from Hotelling, always named in this order:
  **credit constraints** (smoothing motive vs. redistribution motive) and
  **terms-of-trade effects**. Imperfect competition and pre-existing taxes are mentioned as
  additional distortions but are not given a mechanism paragraph.
- The headline is stated the same way everywhere (abstract, §1, §5, §6): the *average*
  household loses little from the simple rules, *but* the optimal path is more favourable to
  hand-to-mouth consumers. Keep both halves whenever the result is summarised.
- Welfare is always qualified as "(non-environmental)" the first time it appears in a section,
  and the reason (equal carbon budgets hold climate benefits constant) is given in §5 and §6.
- Limitations are listed explicitly and numbered (§6: uncertainty, then three further ones).

---

## Part 2 — Conventions (decisions)

Where the draft is split, the first option is the one to use; the count shows the current state.

### 2.1 Spelling: Oxford (British with -ize)

| Use | Not | Current draft |
|---|---|---|
| labour | labor | 15 vs 4 (all four "labor" in §3) |
| favour, behaviour | favor, behavior | 8/1 vs 0/1 |
| modelling, modelled | modeling | 6 vs 1 |
| analyse, summarise | analyze, summarize | 3/2 vs 1/0 |
| maximize, optimize, characterize, minimize | maximise … | 12/2/3/1 vs 1/0/0/0 |

So: **-our**, **-ll-**, **-yse/-ise for analyse and summarise**, but **-ize** for the
maximize/optimize/characterize family. This is Oxford spelling and matches the dominant usage.
Also: "programme" only if it ever appears; "per cent" is not used, see 2.5.

### 2.2 Punctuation and typography

- Quotes: LaTeX ``` ``…'' ``` only. The introduction currently contains 14 Unicode curly quotes
  and apostrophes pasted from Word and there are 4 straight `"` pairs in the main text
  (plus 8 in Appendix C). Under T1 encoding a straight `"` prints as a closing quote.
- Dashes: spaced en-dash written as ` -- ` for parenthetical asides. The introduction currently
  has 5 Unicode "–" characters; §2 uses ` -- `. Hyphen `-` for compounds and ranges in prose
  ("1990-2019" is acceptable as written; `--` is typographically correct for ranges but the draft
  does not use it and the difference is invisible to referees).
- Scare quotes on coined terms once, at first use, then plain: ``hand-to-mouth'', ``toy'' model,
  ``Hotelling rule'', ``front-loading'', ``end-of-pipe''. Subsequent uses without quotes.
- Italics via `\emph{}` for emphasis of a contrasted word (*pre-abatement* vs *post-abatement*,
  *any*, *absent*, *front loading* vs *back loading*). Never bold in running text; bold is for
  `\smalltitle` and table headers only.
- Parentheses for brief asides and symbol introductions: "capital (\textit{K})", "(indexed $c$)".
  Symbols introduced in prose go in math mode `$K$`, not `\textit{K}` (§2 has three `\textit{}`
  symbol introductions; the rest of the paper uses math mode).

### 2.3 Terminology (canonical forms)

| Canonical | Avoid | Notes |
|---|---|---|
| net zero (noun, adjective) | net-zero, Net Zero | "net zero emissions", "towards net zero" |
| hand-to-mouth consumers, H2M | H2M households (mixed) | "consumers" and "households" are both used; "consumer" when talking welfare/utility, "household" when talking the sector. Introduce as "credit-constrained ``hand-to-mouth'' (H2M) consumers" once per section, then H2M |
| consumption smoothers | forward-looking consumers, Ricardian | "forward-looking consumers" is acceptable as a descriptive first mention |
| credit-constrained | liquidity-constrained, borrowing-constrained | Appendix A uses "liquidity constrained" once; align to credit-constrained |
| terms-of-trade effect (adj.), terms of trade (noun) | terms-of-trade as noun | "improve the terms of trade", "the terms-of-trade motive" |
| front-loading, front-loaded; back-loading | front loading, front loaded | §2 uses `\emph{front loading}` unhyphenated for emphasis; hyphenate everywhere |
| Hotelling rule | Hotelling Rule | Lower-case "rule" except in the abstract keyword list; one "Hotelling Rule" in §5 to fix |
| linear emissions reduction path | linear reduction path | Short form acceptable after first use in a section |
| carbon budget | emission(s) budget, cumulative emission constraint | Theory section may say "cumulative carbon budget" |
| carbon tax (rate) | emission tax, CO2 tax | Figure captions say "emission taxes"; body says carbon tax. Prefer carbon tax; "national carbon price" for the concept |
| abatement technology / abatement technology good | abatement good, technology good | $U_j$ is the "abatement technology good" |
| end-of-pipe (adj.) | technological abatement | §4 uses "technological end-of-pipe technologies", redundant; say "end-of-pipe technologies" |
| emission intensity | emissions intensity | singular "emission" as modifier |
| GHG emissions | greenhouse gas emissions | Expand "greenhouse gas (GHG)" once in §1, then GHG. "CO2" only when the statistic is CO2-specific |
| CO$_2$e | CO2e, CO2-eq | Use `\CO{2}e` or `CO\textsubscript{2}e`; the draft currently has bare "CO2e" in §4 |
| welfare cost / welfare loss | welfare effect (when sign known) | "welfare cost" for the level, "welfare loss" for the differential |
| baseline (scenario, year, calibration) | benchmark | "benchmark" is used only for the Hotelling *theoretical* benchmark (Case A) and for the uniform-tax assumption in §1 |
| the model / our CGE model | the simulation model, the framework | §2 says "our simulation model" once; acceptable but prefer "the CGE model" when contrasting with the "toy"/"simple" model |
| simple model / toy model | analytical model | §1 says ``toy'' model, §2 says "simple model" throughout. Use "simple model" in text; the quoted ``toy'' once in §1 is fine |

### 2.4 Notation

- Sector index $s$, time $t$, technology $j$, input $i$; household type superscript $i\in\{c,s\}$
  in the theory section and superscript $H2M$ in the CGE section. Indices are dropped
  "whenever possible" and the paper says so once (§3).
- Population share of H2M consumers is $\lambda$ in both §2 and §3 (was $\alpha$ in an earlier
  draft; $\alpha$ is now the capital share only).
- Carbon tax: $\tau_t$ in §2, $\tau^{\CO2}$ in §3. Emissions $E_t$ in §2, $M$ in §3 (with
  $M^0$ pre-abatement). Do not harmonise; the two models are deliberately separate and each is
  internally consistent.
- Welfare: $CV_{t-1}$ (smoothers), $CV^{H2M}_{t-1}$, $CV^{av}_{t-1}$; positive = loss.
- Discount factor $\beta$, interest rate $r$, growth $g$, depreciation $\delta_j$,
  adjustment-cost parameter $\gamma_j$, IES $1/\epsilon$ (note $\epsilon$ is *also* the export
  demand elasticity in §2; the theory and CGE sections never appear on the same page so this is
  tolerated, but do not introduce a third $\epsilon$).
- Equations: `\begin{align}` with `\label{eq:<section>:<name>}`; reference with `\eqref{}`.
  Multi-part with `subequations`. Text inside math via `\text{}`; `\underbrace` labels in
  `\text{}`.
- Vectors/matrices in bold (`\bm{}`) appear only in Appendix A.

### 2.5 Numbers, units, references

- In prose: "1 percent", "2 percent" (spelled out). In tables and figure notes: "1.25 \%".
  Never "per cent". The draft is consistent on this; keep it.
- Currency: "€/ton" (no space in tables: `47.2 €/ton`). Mass: "MT\CO2" (megatonnes), "kton".
- Years as ranges: "2019-2050", "between 2025-2050" (accept; do not rewrite to "from … to").
- Cross-references: lower-case "section \ref{}", "figure \ref{}", "table \ref{}" in §3–4;
  §5 capitalises "Figure \ref{}" and "Table \ref{}". **Decision: lower-case throughout**
  ("section", "figure", "table", "appendix"), which matches the majority. Use a non-breaking
  tilde: `section~\ref{}`. Two hard-coded references remain ("Table 2" in §5, "section 5" in §4)
  and must become `\ref{}`.
- Appendix references: "online Appendix~\ref{app:…}" at first mention in a section, then
  "Appendix~\ref{}". The appendix is titled "Online Appendix" in its header; check the target
  journal wants that wording before submission.
- Citations: biblatex. `\textcite{}` when the author is the grammatical subject
  ("\textcite{ZHANG1998101} argued that"), `\parencite{}` otherwise, and
  `\parencite[see e.g.][]{}` for illustrative pointers. Lists of citations in running text are
  comma-separated `\textcite{}` calls ending with ", and \textcite{}".

### 2.6 Floats

- Figures: `\begin{figure}[!htb] \centering \caption{…} \label{fig:…} \begin{threeparttable}
  \includegraphics … \begin{tablenotes}\footnotesize \item \textit{Note:} …`. Caption **above**
  the graphic, note below, note begins with `\textit{Note:}` (one instance uses plain "Note:";
  fix). Figure legends are restated in the note in italics: *Linear reduction*, *Hotelling (CB)*,
  *Optimal (CB)*.
- Tables: `threeparttable` + `tabularx`, `\tnote{a}`, `\tnote{b}` letter notes, bold column-group
  headers, `\arraystretch{1.5}`, wrapped in `{\small …}`. The `{\small ...}` wrapper triggers a
  recoverable `\TX@endtabularx` error; known, harmless.
- Captions are short noun phrases, no terminal period: "Emissions and emission taxes with
  different climate policy rules".

### 2.7 Section furniture

- `\section{Title}\label{sec:…}`; titles in sentence case with a colon allowed
  ("Optimal national carbon pricing: Theory").
- `\smalltitle{Run-in heading.}` for sub-blocks; the period goes **inside** the braces and
  the heading is a short noun phrase or "Case X: Description."
- No `\subsubsection`. `\subsection` only in §3 (Production, Households, Government) and the
  appendices.

---

## Part 3 — Pre-flight checklist for any new or revised passage

1. Oxford spelling: -our, -ll-, analyse/summarise, but maximize/optimize/characterize.
2. No Unicode quotes, apostrophes, or dashes; no straight `"`.
3. Every equation: `\label`, "where" clause for every new symbol, one sentence of interpretation.
4. Every empirical claim points at a figure or table with `\ref{}`, lower-case "figure"/"table".
5. Every result paragraph names the mechanism (credit constraints or terms of trade) that §2 set
   up, in that order if both apply.
6. Hedge quantitative findings ("appears", "seems", "roughly"); state theory flatly.
7. The headline result always has both halves: negligible for the average household, more
   favourable to H2M consumers.
8. "(non-environmental)" attached to "welfare cost" at first use in the section.
9. Policy rules in order (i) linear, (ii) Hotelling, (iii) optimal, with canonical names.
10. No hard-coded section/table numbers.
11. Paragraph opens with what it does and closes by handing off to the next.
12. Footnotes for caveats and pointers, not for results.

### Known lapses in the current draft (for the hygiene pass, not yet fixed)

- §1: Unicode curly quotes and en-dashes throughout (paste artefacts).
- §2: `hard "d"` straight quotes; "the the"; `\textit{Y}`, `\textit{K}`, `\textit{L}` should be
  math mode; "front loading"/"back loading" unhyphenated.
- §3: four "labor"; stray "costs." fragment after the adjustment-cost sentence in the abatement
  technology block; "analyze"; "modeling"; "behavior".
- §4: "section 5" hard-coded; "CO2e" bare; "technological end-of-pipe technologies";
  figure 4.2 note lacks `\textit{}` on "Note:".
- §5: "Table 2" hard-coded; "Figure"/"Table" capitalised before `\ref`; "Hotelling Rule";
  "polices" typo in the last sensitivity paragraph; "the relative welfare impacts … is".
- §6: one straight `"` pair around "optimal".
- Appendix A: "liquidity constrained" vs body's "credit-constrained"; "per-capital" typo.
- Appendix C: thirteen straight `"` pairs.

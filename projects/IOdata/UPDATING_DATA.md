# Updating the IOdata datasets

How to move the IOdata pipeline to a new base year or a new data vintage.
This guide was started while updating the base year from 2019 to 2020 using the GreenREFORM IO batch "efterår 2025".
It is a working draft: fill in each section as its step gets automated or checked.

## 1. Pipeline overview

The databases built on the GreenREFORM split depend on each other like this:

```
RAW (manual / API)                         NOTEBOOK                      OUTPUT (data/processedData/)
---------------------------------------    --------------------------    ----------------------------
rawData69/InputOutput_<t>.xlsx  ─┐
NABK69 (durables)                ├──────►  IO1990_2020.ipynb  ────────►  IO69 (1990..tE)
DRIVHUS, MRS1, MRO2 (emissions)  ┘                │
GRmappingNew.xlsx (s69tos146, s146tosGR) ──►  EmissionTrends.ipynb ────►  emissionTrends (gCO2_s146, ...)

IO<t>_v.xlsx (GreenREFORM 148-ind. IO) ─┐
NABK69 (durables)                       ├─►  IO<t>_s146.ipynb  ────────►  IO<t>_s146_dur7
DRIVHUS, MRS1, MRO2 (emissions)         │
GR<t>_mappings.xlsx (s69tos146)         ┘   (2020: GR2020_mappings.xlsx)

IO<t>_s146_dur7 + emissionTrends
  + GRmappingNew.xlsx / GR<t>_mappings.xlsx (s146tosGR)
  + emissions_GSR_ag.gdx (t0 = 2019) or rawGR emissions (t0 ≥ 2020)
                                       ──►  AggIO_NCPGR*.ipynb  ────────►  IO<t>_NCPGR, _CleanDirty, _CD_BM, Agg
  + GRAggMap (pickle)                       AggIO_WasteCGE_GR(S).ipynb ►  IO<t>_WCGE_GR, IO<t>_WCGE_GRS
  + wasteDataMapping.xlsx                   AggIO_OPT / _SimpleCGE / _NCP / _NCPL
GR_EOS.xlsx  ───────────────────────────►  GreenREFORM_EOS*.ipynb ────►  GR_EOS, GR_EOS_CleanDirty
```

The model projects (BergKAndersenNoe2026, BergSorensen2025_NCP, NationalClimatePolicy, Documentation) read the
`IO{t0}_*` databases from `data/processedData`. They hard-code `t0 = 2019`.

## 2. Raw data inventory

| Data | Content | Source | How to get it | Status |
|---|---|---|---|---|
| `IO<t>_v.xlsx` | GreenREFORM IO, 148 industries, current prices (sheet `IO`) | DST "Datagrundlag til GreenREFORM" → *Input-Output (zip)* | Manual zip. Identical to `gr_io_<batch>/matrice format/gr_io_<t>.xlsx` | 2014–2024 (batch efterår 2025) |
| `gr_io_<batch>/` | Full GreenREFORM IO delivery: matrix and long format, metadata, documentation | same zip | same | 2014–2024 |
| Durables | Fixed-asset stock, investment and depreciation, 69 industries, current prices | Statbank **NABK69** | **API**: `python projects/IOdata/fetchDST.py` → `data/rawDST/` | automated |
| Emissions | GHG by industry (DRIVHUS), environmental taxes (MRS1), bridge to the territorial total (MRO2) | Statbank **DRIVHUS**, **MRS1**, **MRO2** | **API**, as above | automated |
| 69-industry IO tables | Domestic/imported supply × use (NAIO1F), other foreign transactions (NAIO2F), taxes/wages/surplus (NAIO3F); NAIO4F for checks | Statbank **NAIO1F–4F** | **API** (`fetchDST.py`); `IO69_Statbank.ipynb` → `IO69_v<vintage>`. The old Excel files `rawData69/InputOutput_<t>.xlsx` (1986–2021, old vintage) are kept for `IO69` | automated |
| `GR2019_mappings.xlsx`, `GRmappingNew.xlsx` | `s69tos146`, `s146tosGR`, `inv7toinvGR`, `dist69toGR` on the 146-industry split | Hand-made | Kept unchanged for the 2019 databases | — |
| `GR2020_mappings.xlsx` | The same sheets on the 148-industry split (copy of `GRmappingNew.xlsx`, see §4) | Hand-made | Used when `t0 = 2020` | — |
| `wasteDataMapping.xlsx` | s146 → s121 / sGR / sGRS (sheets `s`, `s2025`; `s2025_148` for the 148-industry split) | Hand-made | Edit by hand | — |
| `GRAggMap` | Pickled mapping sGR → aggregates | Hand-made (k-means) | Sectors not in the map (e.g. cement `23003`) stay as their own aggregate | — |
| `emissions_GSR_ag.gdx` | Emissions by GR sector × source, 2017–2099 | **Simulation from the GreenREFORM model** | Cannot be automated; costly to rerun. Used only for `t0 = 2019` (see §5) | not updated |
| `rawGR/Emissioner-(zip)-2019-2022-(februar-2026)/` | Emission accounts on the 148 GR industries, by gas and fuel (DST) | DST "Datagrundlag til GreenREFORM" → *Emissioner (zip)* | **Script**: `python projects/IOdata/fetchGR.py "Emissioner-\(zip\)-2019-2022"` | 2019–2022; used from `t0 = 2020` |
| `GR_EOS.xlsx` | GreenREFORM elasticities | GreenREFORM model | Not year-specific | — |

The old manual exports (`rawData69/Durables.xlsx`, `rawData69/Emissions.xlsx`) are kept so the 2019 databases can be reproduced.
They are not used for 2020.

**What is in git.** Raw data that the scripts can download again is gitignored: `rawDST/*.csv`, everything in `rawGR/` except `_source.json`, `gr_io_2025/`, and `IO2020_v.xlsx` (a copy from the IO zip).
The provenance files (`rawDST/*.json`, `rawGR/*/_source.json`) are tracked, so git records which vintage or release each database was built from.
Caveat: the Statbank API only serves the *latest* version of a table. Once DST updates a table, an ignored snapshot cannot be downloaded again.
To keep a vintage permanently (e.g. the one behind a published paper), force-add it: `git add -f projects/IOdata/data/rawDST/<TABLE>_<date>.csv`.
The old manual exports (`rawData69/`, `IO2018_*`, `IO2019_v.xlsx`) can no longer be downloaded in that vintage, so they stay tracked.

### Statbank snapshots (`data/rawDST/`)

- `py/statbank.py` is a generic client for `https://api.statbank.dk/v1` (no key needed): `tableinfo`, `fetch`, `snapshot`, `load`.
- `py/loadIO.py` holds the IOdata-specific queries (`statbankQueries`) and readers.
  `getDurablesStatbank(folder)` and `emissionsReadStatbank(folder)` are drop-in replacements for `getDurables(...)` and `emissionsReadData(...)`: they return the same objects.
- `python projects/IOdata/fetchDST.py [TABLE ...]` downloads snapshots named `<TABLE>_<date DST updated the table>.csv`, each with a `.json` holding the query and provenance.
  Re-running only creates new files when DST publishes a new version, so older vintages stay reproducible.
- Readers load the latest snapshot by default. Pin one with `vintages = {'NABK69': '20260630', ...}`.
- To add a table: add its query to `statbankQueries`, then write a reader. Check the variable codes with `statbank.tableinfo('<TABLE>')`.
### GreenREFORM page downloads (`data/rawGR/`)

- `py/grData.py` finds and downloads files from DST's "Datagrundlag til GreenREFORM" page.
  Links are matched by their name, because the URL id changes with every release.
  Zips are extracted into `data/rawGR/<name>/`, with Danish file names repaired and paths checked, plus a `_source.json` recording the URL and download time.
- `python projects/IOdata/fetchGR.py --list` shows every file on the page.
  `python projects/IOdata/fetchGR.py "<regex>"` downloads the newest match; `--all` downloads every match.
- The IO zip can be fetched the same way (`"Input-Output-\(zip\)"`). The current IO data in `data/gr_io_2025/` was downloaded by hand.

### Verification

- Verified (2026-11-12): running `IO2019_s146.ipynb` with the Statbank readers reproduces every symbol and index set of `IO2019_s146_dur7`.
  The IO values are identical; durables, emissions and the energy-tax part of `vTax` differ only by the DST revisions.
  Notebooks run under the `gams46` kernel; the base `python3` kernel fails on a `gmsPython` import.
- Verified (2026-11-12): `IO2020_s146_dur7` has the same symbols as 2019, and supply = use for every industry (max gap 9e-11 mio DKK).
  The 69 → 148 split preserves the totals of `vD_inv`, `vD_dur`, `vD_depr`, `qCO2` and `τ`. Main 2020 vs. 2019 changes: output −0.3%, exports −3.6%, investment +4.8%, `qCO2` −7%.
  Note that `M1990` (the 1990 emission level used as the unit of `qCO2`) is 78.49 Mt in the new vintage against 78.00 in the old.
- Verified (2026-11-12): `IO69_v20260630` (`IO69_Statbank.ipynb`, `readIO69Statbank` in `py/IOfunctions_withoutDurables.py`) has the same symbols, sets and index keys as `IO69`.
  Supply = use for every industry and year (max gap 0.015 mio DKK; Statbank rounding).
  In overlapping years the IO values differ by <1% and capital stocks by ~2% (revisions).
  Like the Excel version, exports contain only domestic goods: re-exports of imported goods (219 bn DKK in 2019) and other foreign transactions to exports are left out.
  Emissions use A3, so 2019 shares change a lot (shipping 50.0% → 1.9%, dwellings 0% → 18.0%, agriculture 15.4% → 29.6%), and so will the emission trends.
- Verified (2026-11-12): with the emission-source switch, the four `AggIO_NCPGR*` notebooks at `t0 = 2019` reproduce the stored `IO2019_NCPGR`, `_CleanDirty` and `_CD_BM` exactly.
  The stored `IO2019_NCPGRAgg` (March 2025) is older than `IO2019_s146_dur7` (June 2025) and differs from a fresh run of the notebook, both before and after the change. It just needs rebuilding.

## 3. Checklist for a new base year / vintage

1. **Download the GreenREFORM IO zip** into `data/gr_io_<batch>/` and copy `matrice format/gr_io_<t>.xlsx` to `data/IO<t>_v.xlsx`.
   Note which release you used: DST re-publishes corrected zips under the same batch (e.g. "rettet januar 2026").
2. **Diff the industry list** against the previous year using the `brancher` sheet in `Grøn Reform IO metadata.xlsx`.
   Update every hand-made mapping that is keyed on s146 (see §4).
3. **Diff the row/column markers** in sheet `IO`. `readIO` in `py/IOfunctions_withoutDurables.py` finds blocks by exact header text.
4. **Refresh the downloads:** `python projects/IOdata/fetchDST.py` (Statbank) and `python projects/IOdata/fetchGR.py "Emissioner-\(zip\)"` (emissions on GR industries; check that the release covers `t`).
   If a new emission release is used, update its folder name in the emission cell of the `AggIO_NCPGR*` notebooks.
   They must come from the same national-accounts vintage as the GreenREFORM IO.
   Check that year `t` has investment (`vD_inv`) and emissions: DST lists years that are not yet published as `..`, and the old Excel reader turned these into zeros.
5. Run `IO69_Statbank.ipynb` (69 industries, 1990–`tE`, from Statbank) → `processedData/IO69_v<NAIO1F vintage>`, then `EmissionTrends.ipynb` on it. `gCO2_s146` must contain year `t`.
   Done 2026-11-12: `IO69_v20260630`, 1990–2023. The old `IO1990_2020.ipynb` → `IO69` (Excel, old vintage, to 2019) is kept for the 2019 databases.
6. Run `IO<t>_s146.ipynb` (copy of the previous year's notebook with `t` updated and the Statbank readers).
   For `t >= 2020` this is one notebook, `IO_s146.ipynb` (default `t = 2020`; formerly `IO2020_s146.ipynb`) → `processedData/IO<t>_s146_dur7`. Notebooks are gitignored (`*.ipynb`), so commit with `git add -f`.
7. Set `t0` in `EmissionTrends` (`t0Base`), `GreenREFORM_EOS*` and all `AggIO_*` notebooks that build on `IO<t>_s146_dur7`, then run them.
   All base-year-dependent names (mapping file, `IO69`, `emissionTrends`, waste sheet, emission source, `GR_EOS` names) come from `ioDataVersion(t0)` in `py/loadIO.py`; extend it for a new vintage.
   Done for 2020 (2026-11-12): see §8.
8. Sanity checks: compare totals (output, GVA, imports, exports, investment, CO2) with the previous year. Also check that the RAS converges.
9. Update `t0` (and database names, e.g. `GR_EOS_CleanDirty_s148`) in the downstream model projects. *Not done yet for 2020.*

## 4. Known changes, 2019 → 2020 (batch efterår 2025)

- **Industry split 146 → 148 (kept).** `230020` *Betonindustri og teglværker* is split into
  `230021` Cementfremstilling, `230022` Beton, fibercement, mørtel mv., and `230023` Asfalt, tegl, gips mv.
  We keep all 148 industries.
  **Consistency with 2019 requires aggregation:** to compare with, or splice onto, the 2019 data, aggregate `230021`–`230023` back to `230020`.
  The names `s146` / `*_s146_*` are kept for continuity, even though there are now 148 industries.
  **Cement gets its own GreenREFORM sector, `23003`** (`230021 → 23003`); `230022` and `230023` map to `23002` as before.
  Cement is the most CO2-intensive industry (2.4 Mt CO2 in 2020, about 5.5% of territorial GHG), so this makes cement policy visible in the model.
  These are implemented as new files, so the 2019 inputs stay unchanged:
  - `GR2020_mappings.xlsx`: `s146tosGR` with `23003`, and `s69tos146` with `23000 → 230010, 230021, 230022, 230023`.
  - `wasteDataMapping.xlsx`: new sheet `s2025_148` (all three map to `man_oth` in sGRS).
  - The `AggIO_NCPGR*` notebooks read `GRmappingNew.xlsx` when `t0 = 2019` and `GR{t0}_mappings.xlsx` otherwise.
  - `GRAggMap` has no entry for `23003`, so `AggIO_NCPGRAgg` keeps cement as its own aggregate. Re-do the clustering if cement should be grouped.
  - `DistrKeys/dist69toGR` is keyed on the 69-grouping and is unchanged.
  - The gdx has no `23003` sector, which is one more reason the gdx is only used for 2019.
- **Column header renamed:** `Privat forbrug (Transaktions-kode 3110)` → `Husholdningers forbrug (Transaktions-kode 3110)`.
  This breaks the `'C'` column marker in `readIO.stdColMarkers_v`.
- **Government consumption categories** now use new COICOP/COFOG codes and more columns (affects `gc`, `vC`, `vC_tax` only; the GR aggregations drop these).
- `readIO` (`py/IOfunctions_withoutDurables.py`) now accepts a list of alternative header texts per marker, and `'C'` lists both names.
  The older `py/IOfunctions.py` (2018 notebook only) is unchanged.
- The investment columns (5110…5179, 5300, 5200, 6000) and the row markers are unchanged.
- **2023:** the IO table reports other production taxes and subsidies only net (`Andre produktionsskatter, netto`).
  `readIO` reads it as `Andre produktionsskatter`, so `Andre produktionssubsidier` is empty for 2023.
  Code that treats subsidies separately (e.g. BergSorensen2025_NCP's `margTaxes_xM`) sees them netted into the tax.
  2021 and 2022 have the same layout as 2020. Rows have shifted position, but the markers are matched by text, so this is fine.
- **New data vintage for the DST tables.** The old Excel exports predate the current national accounts and emission accounts. Two examples:
  - Old `Durables.xlsx` has **zero investment in 2020–2021** (not yet published at download).
  - DRIVHUS emissions for 2019 are revised from 80.3 to 85.0 Mt (agriculture +12%). The industry shares of emissions move by 8–9 percentage points in total.
- **2020 is a COVID year.** Transport (aviation, shipping, land transport), tourism and some services are atypical, and so are emissions and energy demand.
  Keep this in mind when 2020 is the calibration year: both the IO structure and the emission intensities behind the shocks/baselines are affected.

## 5. Emissions by sector in the base year: gdx (2019) vs. DST accounts (2020+)

**What it is used for.** In the `AggIO_NCPGR*` notebooks, the emission source only sets the *distribution* of `qCO2` across sectors in year `t0`:
`qCO2 = (total qCO2 from DST) × share_s(t0)`.
The level comes from DST (DRIVHUS, rescaled to the territorial total incl. LULUCF from MRO2). The emission trends (`gCO2`) come from `EmissionTrends` (DST data).
The switch is `emissionSource = 'gdx' if t0 == 2019 else 'DST'` in the emission cell.

**`'gdx'`: `emissions_GSR_ag.gdx`** (GreenREFORM simulation; cannot be automated and is costly to rerun). Kept for 2019 so those databases stay reproducible.
Why it is not used for 2020:
- Its 2020 shares break sharply from 2019 (sum of |share change| = 23 percentage points; e.g. `35011` 14.6% → 7.6%, `38393` doubles, `23002` ×3.5). This looks partly like classification changes.
- It is built on an older data vintage than the 2025 IO.
- It has no cement sector (`23003`).

**`'DST'`: DST's emission accounts on the 148 GreenREFORM industries** (*Emissioner (zip) 2019-2022 (februar 2026)*, `data/rawGR/`).
Read with `emissionsGR(folder, years)` in `py/loadIO.py`, then mapped to sectors with `emissionsToSectors(e, m)` using the same `s146tosGR` mapping `m` as the IO data.
- Gases: CO2 excl. biomass, CH4 and N2O come from the `Brancheemission_<gas><year>.xlsx` matrices (rows = industries and household uses, columns = fuel, plus `_TEMA` for non-energy emissions). F-gases (HFC, PFC, SF6, already in t CO2e) come from `TotalEmissionerNY.xlsx`.
  The result is GHG in 1000 t CO2e with AR5 GWP100 (CH4 28, N2O 265; argument `gwp`).
  Check against Statbank DRIVHUS 2020: F-gases 364 kt (DRIVHUS FGAS 364) and household CO2 6,735 kt (DRIVHUS 6,746).
- Territorial definition (`territorial = True`, the default): the bunker columns are removed (`col14` jet fuel, `col17` diesel and `col19` fuel oil bought abroad; together 38.9 Mt CO2 in 2020, matching DST's bridge table at 38.7 Mt). This is closest to the gdx definition.
  The GreenREFORM "abroad" industries (`490039`, `500009`, `510009`) keep only small residuals.
- Households' direct emissions (heating, cars; 7.0 Mt CO2e in 2020) are assigned to `680024`, which maps to sGR `68203` (dwellings), as in the GreenREFORM model.
  This reproduces the gdx convention: 68203 is 16.3% in DST against 17.5% in the gdx for 2020. `households = None` drops them.
- 2020 result: 43.1 Mt CO2e. Main differences from the gdx: Energy 10.7% vs 7.6%, cement+concrete 6.7% vs 3.0%, waste incineration 3.3% vs 7.4%.
- **Do not use the DST 2019 matrices:** they contain no diesel for road freight (`490031`: 0 in 2019 against about 1.4 Mt CO2 in 2020–2022).
  This is one more reason the gdx stays the 2019 source.
- Remaining differences from the old gdx approach:
  - `AndenTrans` (other transport/border-trade corrections, −0.3 Mt) is not allocated.
  - Bunker CO2 from the matrices (38.9 Mt) differs slightly from the bridge table (38.7 Mt).
  - Both only matter through the shares.

## 6. Which base years are possible (checked 2026-11-12)

| Input | Years available | Binding? |
|---|---|---|
| GreenREFORM IO (batch efterår 2025) | 2014–2024 | |
| NABK69 investment by industry (P51G) | to 2023 | **yes** |
| NABK69 stocks and depreciation | to 2025 | |
| DRIVHUS / MRS1 / MRO2 | to 2024 / 2025 / 2024 | |
| Emissions on GR industries (DST) | 2019–2022 (*Emissioner (zip) 2019-2022*) and 2023 (*Emissioner 2023 (oktober 2026)*, same format) | **yes** |
| 69-industry IO for `IO69` / emission trends | `rawData69/` to 2021 (old vintage); Statbank NAIO1F to 2025 | if not rebuilt from NAIO1F |

So the **latest possible base year is 2023**, provided `IO69` is rebuilt from Statbank (NAIO\*F) and the 2023 emission release is downloaded.
2024 needs NABK69 investment by industry and GR emissions for 2024, which are not published yet.
Data caveats:
- 2020–2021 are COVID years, and 2022–2023 have the energy-price shock.
- The most recent IO years are the least final in the national accounts.

## 7. Notes on methods

- **Emissions within a 69-industry (fixed for 2020).** `IO2019_s146.ipynb` splits DRIVHUS emissions (69 industries) to the finer split with economic weights (0.9 × residual income + 0.1 × size).
  `IO_s146.ipynb` (2020+) instead uses DST's emission accounts on the GR industries for year `t` (`emissionWeights` in `py/loadIO.py`), on the same definition as the 69-industry emissions (GHG excl. biomass CO2; territorial with households in dwellings, see A3 below).
  Within every 69-industry the shares then equal DST's accounts exactly; industries with no emissions in the accounts fall back to the economic weights (2020: only `97000`). Energy taxes `τ` keep the economic weights.
  Effect for 2020 (with A3 below): cement (`230021`) 0.73% → 5.5% of `qCO2`.
- **Bunkers and households in `qCO2`: option A3 (decided 2026-11-12).** DRIVHUS is on the "Danish economy" basis.
  In 2020, 39.0 of its 75.0 Mt from industries are emissions from fuel bought abroad (almost all shipping abroad, `500009`).
  The old method scaled all industries uniformly to the territorial total (factor 0.59). That gave shipping abroad 50.7% of `qCO2` and understated every other industry by 41%.
  Because the bunker share grew from 9.5 Mt (1990) to 47 Mt (2019), it also biased the emission *trends*.
  Options considered:
  - B: status quo.
  - C: "Danish economy" basis without rescaling (total 75 Mt; inconsistent with the territorial target).
  - D: zero the abroad industries (crude).
  - A: remove bunkers by industry, with three sub-options for households' direct emissions: A1 spread over all industries, A2 left out of `qCO2`, A3 assigned to dwellings.

  **A3 is implemented:** `emissionsReadStatbank(..., bunkers = statbankBunkers, households = '68204')`.
  - It subtracts each year's MRO2 bunkers (ships from `50000`, planes from `51000`, vehicles from `49000`; at least 360 kt always remains) and adds DRIVHUS household emissions to owner-occupied dwellings `68204`.
  - The remaining gap to TOTLULU (LULUCF, other transport corrections; factor 1.01–1.05) is distributed proportionally.
  - The split within the 69-industries uses the territorial GR accounts with households in `680024`.
  - 2020 result: dwellings 16.3%, cement 5.5%, shipping abroad 0.5%. This is the same definition as the `AggIO_NCPGR*` shares (§5), so all 2020 databases share one emissions definition.
  - Trade-off: a CO2 tax on dwellings stands in for a tax on household fuels.
  - The defaults (no options) reproduce the old definition. **The 2019 databases still have the old distortion** wherever `qCO2` is used directly (e.g. `IO2019_WCGE_GRS`).

- **RAS feasibility (`py/RAS.py`, `simpleRAS`, fixed 2026-11-12).** RAS fixes entries below `threshold` at zero (`vBar`).
  It used to re-open an entry only when a row or column *total* was zero. When all entries of a row or column were below the threshold (but the total was not zero), nothing was left to scale and RAS divided by zero.
  This happened for `AggIO_NCPL` in 2021 (25 k-means clusters). Now the largest entry is re-opened in that case too, and a message is printed.
  Runs that worked before are unaffected (verified on the 2019 `NCPL`, `NCPGR_CleanDirty` and `WCGE_GRS`).
- `AggIO_NCPGRAgg`, cells "Adjust growth rates for CO2 emissions": `v = adjMultiIndex.applyMult(db('qCO2'), m)` uses `m`, which at that point is the *neutral* mapping on GR sectors, not `mapAgain`.
  So `gCO2` is summed rather than CO2-weighted in the second aggregation. This is probably unintended; both emission sources keep that behaviour.

## 8. Status of the 2020 databases (2026-11-12)

All notebooks on the GreenREFORM split now default to `t0 = 2020` (`t0Base = 2020` in `EmissionTrends`) and have been run.
Set `t0 = 2019` to rebuild the 2019 versions.

**Other years (2021–2023):** `python projects/IOdata/runYears.py 2021 2022 2023`.
- The year-dependent notebooks read the base year from the environment variable `IODATA_T0` (default 2020): `IO_s146` and all `AggIO_*` on `IO<t>_s146_dur7`.
- The script copies `IO<t>_v.xlsx` from the IO delivery, runs the notebooks in order, and saves the executed copies in `runs/<t>/` (gitignored).
- Outputs are named like the 2020 ones with `<t>` in place of 2020 (`NCP3S_<t>`, `IO<t>_OPTdb`).
- `IO69_v20260630`, `emissionTrends_v20260630` and `GR_EOS*_s148` are shared by all years of this vintage.
- 2021 and 2022 use the *Emissioner (zip) 2019-2022* release; 2023 uses *Emissioner 2023 (oktober 2026)* (`fetchGR.py '^Emissioner-2023'`).

**Data vintage (`ioDataVersion(t0, vintage)`).** Two vintages exist:
- `'v2019'`: the original inputs; default for `t0 <= 2019`.
- `'v2026'`: the new Statbank vintage, GreenREFORM batch efterår 2025, 148 industries; default for `t0 >= 2020`.

The environment variable `IODATA_VINTAGE` (or `runYears.py --vintage`) overrides the default.
Names use a tag: `IO<t0>_...` for the default vintage, and `IO<t0>v26_...` for `t0 <= 2019` on `'v2026'`.
- Built (2026-11-12): `IO2019v26_s146_dur7` and `IO2019v26_WCGE_GRS` (`runYears.py 2019 --vintage v2026 --notebooks IO_s146 AggIO_WasteCGE_GRS`), for BergKAndersenNoe2026.
  Compared with `IO2019_WCGE_GRS`: same sets; total use +0.06%, capital stock −0.6%, taxes +3.5%; large entries change by a median of 0.3% (10th–90th percentile −2.8% to +6.3%).
  BergKAndersenNoe2026 uses `IO2019v26_WCGE_GRS` for its main results since 2026-11-12. The paper's results change by at most about 0.02 p.p. (`5c_RobustDataVersions.ipynb`). Its 2020 robustness check (`vRbstT`) uses `IO2020_WCGE_GRS`.
- For 2019, DST's emission matrices lack road-freight diesel, so the split by industry uses the 2020 shares (`grEmissionsYear`).
- With `'v2026'` the IO table is read directly from `gr_io_2025/matrice format/gr_io_<t>.xlsx` (`ioFile`), so `IO<t>_v.xlsx` copies are no longer needed.

| Notebook | 2020 output (`processedData/`) | 2019 output (kept) |
|---|---|---|
| `IO69_Statbank` | `IO69_v20260630` (1990–2023) | `IO69` (from `IO1990_2020`) |
| `EmissionTrends` | `emissionTrends_v20260630` | `emissionTrends` |
| `IO_s146` | `IO2020_s146_dur7` | `IO2019_s146_dur7` (from `IO2019_s146`) |
| `GreenREFORM_EOS`, `_CleanDirty` | `GR_EOS_s148`, `GR_EOS_CleanDirty_s148` (cement `23003` = `23002`) | `GR_EOS`, `GR_EOS_CleanDirty` |
| `AggIO_NCPGR`, `_CleanDirty`, `_CD_BM`, `NCPGRAgg` | `IO2020_NCPGR`, `IO2020_NCPGR_CleanDirty`, `IO2020_NCPGR_CD_BM`, `IO2020_NCPGRAgg` | `IO2019_…` |
| `AggIO_NCP` | `IO2020_NCP`, `NCP3S_2020` | `IO2019_NCP`, `NCP3S` |
| `AggIO_NCPL`, `AggIO_SimpleCGE` | `IO2020_NCPL`, `IO2020_OTP_Simple` | `IO2019_…` |
| `AggIO_OPT` | `IO2020_OPTdb` (same industry grouping by code as 2019) | `IO_OPTdb` (used by the OPT project) |
| `AggIO_WasteCGE_GR`, `_GRS` | `IO2020_WCGE_GR`, `IO2020_WCGE_GRS` (sheet `s2025_148`) | `IO2019_…` |

Checks:
- **Regression:** with `t0 = 2019`, every edited notebook reproduces the stored 2019 database, or (where that is stale) a fresh run of the unmodified notebook from git `HEAD`.
- **Stale stored 2019 databases** (older than their inputs; a fresh run differs before and after the changes): `IO2019_NCPGRAgg`, `IO2019_NCPL`, `IO2019_WCGE_GR`, and the `sGR` symbols of `emissionTrends`.
  The ones the papers use (`IO2019_NCPGR_CleanDirty`, `IO2019_WCGE_GRS`, `GR_EOS_CleanDirty`) reproduce exactly.
- **2020 vs. 2019:**
  - Same symbols in every database. Cement `23003` is a new sector in the GR-sector databases; the clustered ones (`NCP`, `NCPL`, `NCPGRAgg`) and `WCGE_GRS` keep their number of sectors.
  - Goods markets clear exactly (`qS` = Σ `qD`) in all databases.
  - Values +1.7% (current prices); `qCO2` 0.608 → 0.565 (1990 = 1).
  - The mean emission-intensity trend `gCO2` is less negative (e.g. −5.2% → −3.7% per year in `IO2020_NCPGR`), because of the new vintage and the territorial definition (A3).
- `AggIO_NCP` clusters with k-means without a seed, so its sectors differ between runs (also for 2019). `AggIO_NCPL` uses `seed = 42`.


"""
Mapping.py aggregates PSUTs (by m × s) for calibrating our WasteCGE model (MEEW).

Functions:
- CollapseIndex: Collapses multiindex to single index for DataFrames.
- DSTscraper: Collects value and quantity of commodity trade from Statistics Denmark API.
- DSTprice: Calculates weighted mean prices of materials based on trade and throughput.

Output:
- Mapping.xlsx: Comprises the quantities/values of supply/use for 120 industries, household, government, changes in physical assets stock (storage and capital stock), as well as foreign trade (by material group m × source s).
- Prices.xlsx: Weighted mean price (by material group m × source s).
- PricesByHS.xlsx: Commodity prices sorted in descending order (by m × s × HS).
- PricesByKN.xlsx: Commodity prices sorted in descending order (by m × s × KN).
- PSUTsByMaterialGroup.xlsm: Physical supply-use tables aggregated by material group m.
- Scrap.xlsx: Recycling intensity and waste output (by industry i × material group m).
- SMU.xlsx: Secondary material use (SMU) rates for each material group m.

Prerequisites:
- KeyCommodities.xlsx: Key mapping detailed EU Combined Nomenclature (KN) codes (used for trade at StatBank.dk/KN8Y) → Harmonized System (HS) codes (used for PSUTs20.xlsm).
- KeyIndustries.xlsx: Sheet "Key_120" maps 120 industry codes → 11 production sectors.
- KeySources.xlsx: Statistics Denmark's classification of HS commodities as services, raw materials, semi-finished, or final products.
- PSUTs20.xlsm: Statistics Denmark's detailed physical supply-use tables for 2020.
- PSUTsByMaterialGroup_template.xlsx: Template for organizing material flow data by group.
- stdPlotting.py: Standard plotting settings that must be loaded from working directory.
- PyDST (Python package): Scraper to access the Statistics Denmark API.
- timer (Python package): Timer to track elapsed time for running script.
"""

########################################################################################
#   0. SETUP
########################################################################################
# Imports
import os
import shutil

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import PyDST  # for Statistics Denmark API https://github.com/KristianOlesenLarsen/PyDST
from openpyxl import load_workbook
from timer import Timer  # track time https://PyPi.org/project/timer-for-python

# Set the default display format for floating-point numbers to zero decimal places
# pd.options.display.float_format = "{:.0f}".format
# pd.reset_option("display.float_format")

# Specify working directory (wd) and its parent folder
parent = "C:/Users/au687527/GitHub/MaterialFlows/"  #  parent folder
os.chdir(parent + "python")  #  set working directory
from stdPlotting import *  # import standard plotting settings from working directory

# Overview of files (required inputs and created outputs)
key_h = "KeyCommodities.xlsx"  #  key (KN commodity codes → HS codes)
key_i = "KeyIndustries.xlsx"  #  key (120 industry codes → 11 sectors)
key_s = "KeySources.xlsx"  #  key (HS commodity codes → service/raw/semi-finished/final)
mapping = "Mapping.xlsx"  #  mapping (will be replaced if the file already exists)
prices = "Prices.xlsx"  #  prices by m × s (replaces scraping if exists)
pricesHS = "PricesByHS.xlsx"  #  prices by HS (Harmonized System)
pricesKN = "PricesByKN.xlsx"  #  prices by KN (Combined Nomenclature)
PSUTs = "PSUTs20.xlsm"  #  physical supply-use tables (currently 2020)
PSUTs_m = "PSUTsByMaterialGroup.xlsm"  #  PSUTs by m (will be replaced if it exists)
PSUTs_m_temp = "PSUTsByMaterialGroup_template.xlsm"  #  existing template (with macro)
SMU = "SMU.xlsx"  #  secondary material use rate (will be replaced if it exists)
scrap = "Scrap.xlsx"  #  path for scrap by m (will be replaced if it exists)

# Paths for LaTeX tables and figures (pushed to Overleaf document via GitHub)
tables = parent + "1_tables/"  #  path for LaTeX tables
figures = parent + "1_figures/"  #  path for figures

# Key for mapping detailed EU Combined Nomenclature (KN) → overall commodity number (HS)
KN = pd.read_excel(key_h, index_col=0, dtype=str).dropna()  #  1035 rows without HS code

# Key for mapping 120 industry codes → the 11 production sectors of our MEEW model
k120 = pd.read_excel(key_i, sheet_name="Key_120", dtype=str)  #  sheet by 120 industries

# Classification (services, raw materials, semi-finished products, or final products)
VT = pd.read_excel(key_s, index_col=0, header=[0, 1, 2])  #  match PSUTs' 3-level header

# MANUALLY DELETE "Prices.xlsx" BEFORE RUN TO SCRAPE AND RECALCULATE PRICES FROM SCRATCH
if os.path.exists(prices):
    reuse = True  #  reuse prices from previous run (by material group m × source s)
    dfp = pd.read_excel(prices, index_col=0, sheet_name="p (DKK per kg)")  #  p (m × s)
else:
    reuse = False  #  if Prices.xlsx doesn't exist, scrape prices anew and save to file
    dfp = pd.DataFrame()  #  create empty DataFrame to store scraped prices (by m × s)
    d_pHS = {}  #  create empty dictionary to store scraped prices (by m × s × HS)
    d_pKN = {}  #  create empty dictionary to store scraped prices (by m × s × KN)

# Read detailed material flow accounts (physical supply-use table)
PSUTs = pd.read_excel(
    PSUTs,
    index_col=1,
    skiprows=[0, 1, 4, 6, 7],
    header=[0, 1, 2],
    sheet_name="Alle NRNR",
)

# Specify year for scraping trade data
year = "2020"  #  year matching the material flow accounts

# Dictionary to map column names (row 3 in PSUT) → the sectors of our model
col_names = {
    "Indenlandsk omsætning": "S prod",  #  supply from domestic production
    "Residualer fra privat forbrug": "S hh",  #  residuals from private consumption
    "Forbrug f. NPISH'er, residualer": "S hh",  #  residuals from private consumption
    "Indiv.forbrug, markedsm.prod., residualer": "S public",  # residuals government c
    "Indiv.forbrug, ikke-markedsm.pr., residualer": "S public",  # residuals governm. c
    "Kollektivt forbrug, residualer": "S public",  #  residuals government consumption
    "Residualer fra indenlandsk endelig anvendelse": "S residual",  #  total residual
    "Ressourceindvinding mv.": "S nature",  #  resource extraction (0 for materials ∈ M)
    "Import": "Import",  #  supply from abroad (foreign trade)
    "Forbrug i produktionen": "U prod",  #  use in domestic production
    "Privat forbrug": "U hh",  #  private consumption
    "Forbrug f. NPISH'er": "U hh",  #  private consumption
    "Indiv.forbrug, markedsm.prod.": "U public",  #  government consumption
    "Indiv.forbrug, ikke-markedsm.pr": "U public",  #  government consumption
    "Kollektivt forbrug": "U public",  #  government consumption
    "Indenlandsk endelig anvendelse": "U residual",  # total use except production firms
    "Residualer til natur": "U nature",  #  nature as a sink (0 for materials ∈ M)
    "Eksport": "Export",  #  use abroad (foreign trade)
}

# Dictionary of Danish and English names for material groups m ∈ M (column C in PSUT)
material_groups = {
    # "Animalske og vegetabilske produkter": "Biological",  #  broad: too heterogeneous
    # "Kemiske": "Chemical",  #  only one recycled material, of which 99.9% is imported
    # "Bygge og anlæg": "Construction",  #  no keys to link to EU Combined Nomenclature
    # "Elektrisk og elektronik": "Electrical",  #  no virgin or recycled materials
    # "Energi": "Energy",  #  no keys to link energy waste to EU Combined Nomenclature
    # "Glas": "Glass",  #  no raw materials or semi-finished products
    "Jern og metal": "Metal",
    # "Olie": "Oil",  #  no recycled materials or waste fractions
    # "Diverse": "Other",  #  broad: unrealistic to literally substitute garbage for gems
    "Papir": "Paper",
    "Plast": "Plastic",
    "Gummi": "Rubber",
    "Tekstil og beklædning": "Textile",
    # "Træ": "Wood",  #  no keys to link wood waste to EU Combined Nomenclature
}

# Dictionary of sector codes and names for our MEEW model
sectors = {
    "man_met": "Manufacture of metals and metal products",
    "man_pap": "Manufacture of paper and paper products",
    "man_rub_pla": "Manufacture of rubber and plastic products",
    "man_tex": "Manufacture of textiles",
    "man_oth": "Other manufacturing",
    "energy": "Electricity and heating supply and transmission",
    "swm": "Solid waste management",
    "constr": "Construction",
    "sale": "Retail and wholesale and repair of motor vehicles etc.",
    "pub": "Public services",
    "prod_oth": "Other production",
    "consum": "Consumption",  #  private and government consumption
    "assets": "Changes in physical assets stock",  #  storage and capital stock
    "foreign": "Foreign trade",  #  imports and exports
}


########################################################################################
#   1. FUNCTIONS FOR SCRAPING AND PROCESSING SCRAPED DATA
########################################################################################
def CollapseIndex(index):
    """Collapse multiindex to single index for pandas.DataFrame"""
    if index[0] in ("S prod", "U prod"):
        return next(i for i in reversed(index) if i)  #  last level of multiindex
    return index[0]  #  first level of multiindex


def DSTscraper(k, H=None, in_out=["1", "2"], unit=["98", "99"], t="2020", timeout=10):
    """Function to get value/quantity of imports/exports from Statistics Denmark (DST)

    Args:
        k (string): Detailed EU Combined Nomenclature (KN) for commodity
        H (df): Key: detailed EU Combined Nomenclature (KN) → overall commodity code (HS)
        in_out (string): "1" for imports, "2" for exports (default is both)
        unit (string): "98" for quantity in kg, "99" for value in DKK (default is both)
        t (string/list of strings): Year(s) for trade data from DST (default is 2020)
        timeout (int): Number of seconds to wait before retrying (default is 10 seconds)

    Rqmts:
        PyDST (Python package): Import PyDST to call API for Statistics Denmark
    """
    try:
        data = PyDST.get_data(
            table_id="KN8Y",
            variables={
                "INDUD": in_out,
                "VARE": k,
                "LAND": "TOT",
                "ENHED": unit,
                "Tid": t,
            },
        )
    except (PyDST.errors.DSTApiError, ConnectionError, TimeoutError):
        sleep(timeout)  #  wait before retrying
        try:
            data = PyDST.get_data(
                table_id="KN8Y",
                variables={
                    "INDUD": in_out,
                    "VARE": k,
                    "LAND": "TOT",
                    "ENHED": unit,
                    "Tid": t,
                },
            )
        except (PyDST.errors.DSTApiError, ConnectionError, TimeoutError) as e:
            print(f"\nAPI error for {k} {H[H['vare'] == k]['hstxt'].values[0]}:\n{e}")
            return np.nan, np.nan  #  return NaN scalars for v_kn, q_kn

    try:
        df = PyDST.utils.to_dataframe(data)  #  convert scraped data to pandas.DataFrame
        df["INDHOLD"] = pd.to_numeric(df["INDHOLD"], errors="coerce")  #  string → NaN
        v_kn = df[df["ENHED"] == "DKK"]["INDHOLD"].sum()  #  traded value of KN (DKK)
        q_kn = df[df["ENHED"] == "Kg"]["INDHOLD"].sum()  #  traded quantity of KN (kg)
        return v_kn, q_kn  #  return integer scalars for v_kn, q_kn
    except Exception as e:
        print(f"\nData error for {k} {H[H['vare'] == k]['hstxt'].values[0]}:\n{e}")
        return np.nan, np.nan  #  return NaN scalars for v_kn, q_kn


def DSTprice(H, q, t="2020"):
    """Function for weighted mean price of each commodity h based on imports+exports and
       mean price for material group m weighted by quantity of total throughput of h

    Args:
        H (df): Key: detailed EU Combined Nomenclature (KN) → overall commodity code (HS)
        q (df): Total throughput by HS (Harmonized Commodity Description & Coding System)
        t (string/list of strings): Year(s) for trade data from DST (default is 2020)

    Rqmts:
        DSTdf (function): Get value/quantity of imports/exports from Statistics Denmark
        PyDST (Python package): Import PyDST to call API for Statistics Denmark
    """
    q.columns = ["q"]  #  rename column for total throughput quantity q by commodity h
    pHS = q.loc[H.index.unique()].copy()  #  subset to each h with a key mapping KN → HS
    pHS = pHS[pHS.iloc[:, 0] > 0]  #  subset to commodities h with positive throughput q
    pKN = pd.DataFrame()  #  empty df to store traded quantity and price by KN commodity

    # Loop over all commodities h (HS commodity code) in material group m of source s
    for h in H.index.unique():
        # List of detailed EU Combined Nomenclature (KN) under overall commodity h (HS)
        if type(H.loc[h, "vare"]) is str:
            kn = [H.loc[h, "vare"]]
        else:
            kn = H.loc[h, "vare"].tolist()
        p = pd.DataFrame(index=kn)  #  empty df to store traded quantity q and value v
        for k in kn:
            p.loc[k, "v"], p.loc[k, "q"] = DSTscraper(k, H, t=t)
        p = p[p["q"] > 0].dropna()  # drop commodities where traded quantity is 0 or NaN

        # Mean price (DKK/kg) of imports and exports of each KN commodity ∈ h (HS)
        p["p"] = p.apply(lambda r: r["v"] / r["q"] if r["q"] > 0 else np.nan, axis=1)

        # Mean price (DKK/kg) of h (HS) weighted by traded quantity of each KN ∈ h (HS)
        p["weight"] = p["q"] / p["q"].sum() if p["q"].sum() > 0 else np.nan
        pHS.loc[h, "p"] = (p["p"] * p["weight"]).sum() if p["q"].sum() > 0 else np.nan

        # Quantity (tons) of total throughput of h (HS) distributed on each KN ∈ h (HS)
        p["q"] = p["weight"] * pHS.loc[h, "q"] if p["q"].sum() > 0 else np.nan

        # Add price and assumed throughput to pKN for all KN commodities ∈ m of source s
        pKN = pd.concat([pKN, p[["q", "p"]]], axis=0)

    pHS.dropna(inplace=True)  #  drop commodities h (HS) with 0 imports and exports

    # Rearrange df before loop from highest to lowest price while omitting higher prices
    for df in [pHS, pKN]:
        df.sort_values("p", ascending=False, inplace=True)  # sort p in descending order

    # Mean price (DKK/kg) weighted by total throughput q of each KN ∈ h ∈ m of source s
    qm = pHS["q"].sum()  #  total throughput quantity q of all h (HS) ∈ m of source s
    pm = (pHS["p"] * pHS["q"]).sum() / qm  #  weights: total throughput q of h (HS)

    # For each row, recalculate qm and pm while omitting previous rows
    for i, row in pHS.iterrows():
        pHS.loc[i, "qm"] = pHS.loc[i:, "q"].sum()  # total throughput of m of source s
        pHS.loc[i, "pm"] = (pHS.loc[i:, "p"] * pHS.loc[i:, "q"]).sum() / pHS.loc[
            i:, "q"  #  weights: total throughput q of h (HS)
        ].sum()

    # Statistics for heuristic identification of outliers in price data
    pHS["Δ qm (%)"] = -100 * (1 - pHS["qm"] / qm)  #  accumulated reduction in qm
    pHS["Δ pm (%)"] = -100 * (1 - pHS["pm"] / pm)  #  accumulated reduction in pm
    pHS["factor"] = pHS["p"] / pHS["pm"]  #  factor that the price of h (HS exceeds pm

    # df with all commodities h, including those without a key mapping KN → HS
    ph = pd.concat([pHS, q[~q.index.isin(pHS.index)]])  #  add remaining h at the bottom

    # Cumulative distribution function (CDF) for throughput q of KN commodities of m × s
    for i, row in pKN.iterrows():
        pKN.loc[i, "CDF"] = pKN.loc[:i, "q"].sum() / pKN["q"].sum()  #  from high to low

    return pm, ph, pKN


timer = Timer()  #  function to track elapsed time during loop over material groups


########################################################################################
#   2. CLASSIFY SOURCES AS VIRGIN MATERIALS V, RECYCLED MATERIALS R, OR WASTE W
########################################################################################
# Merge physical supply-use table with classification of services and commodities
c = VT[["V_T1", "V"]].merge(PSUTs, how="right", left_index=True, right_index=True)

# Rename columns in PSUT to match the sectors of our model
for old_name, new_name in col_names.items():
    c.columns = pd.MultiIndex.from_tuples(
        [(col[0].replace(old_name, new_name), col[1], col[2]) for col in c.columns]
    )
# c.columns.get_level_values(0).unique()  #  check unique column names are as intended

# Classify source s as virgin materials V (raw materials/semi-finished products)
V = c[
    (c.loc[:, c.columns.get_level_values(0) == "V"].eq("RAWPROD").any(axis=1))
    | (c.loc[:, c.columns.get_level_values(0) == "V"].eq("SEMIPROD").any(axis=1))
    & ~(c.index.str.startswith("V710600", na=False))  #  silver
    & ~(c.index.str.startswith("V710800", na=False))  #  gold
    & ~(c.index.str.startswith("V711000", na=False))  #  platinum
].copy()

# Recycled materials R except scrap of noble metals (gold, platinum, silver, mercury)
R = c[
    (c.index.str.startswith("W", na=False))  #  waste commodities, excluding:
    & ~(c.index.str.startswith("W711200", na=False))  #  scrap of noble metals
    & ~(c.index.str.startswith("WAE", na=False))  #  waste fuels for energy recovery
    & ~(c.index.str.startswith("WAI", na=False))  #  W for solid waste management (SWM)
    & ~(c.index.str.startswith("WAZ", na=False))  #  balance accounts for waste
    # & ~(c.index.str.startswith("WR", na=False))  #  scrapping of capital stock (metal)
    & ~(c.index.str.startswith("WU", na=False))  #  emissions
].copy()
W = c[c.index.str.startswith("WAI", na=False)].copy()  #  waste for SWM

# Rename recycled commodity code (HS) to match mapping for EU Combined Nomenclature (KN)
R.rename(index=lambda i: i.replace("W", "V"), inplace=True)

########################################################################################
#   3. LOOP OVER MATERIAL GROUPS
########################################################################################
# Create empty DataFrames to store quantity/value (q/v) of supply/use (S/U) during loop
qS, vS, qU, vU = pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

# Create empty DataFrames to store number of commodities during loop over m × s
s_index = ["V", "R", "W"]  #  index for df structure to store counts in integer format
nh = pd.DataFrame(0, index=s_index, columns=list(material_groups.values()), dtype=int)
nHS, nKN = nh.copy(), nh.copy()  #  empty DataFrames for number of HS/KN commodities

# da, en, material_groups = "Jern og metal", "Metal", {"Jern og metal": "Metal"}
# da, en, material_groups = "Papir", "Paper", {"Papir": "Paper"}  #  use for debugging!
# da, en, material_groups = "Plast", "Plastic", {"Plast": "Plastic"}
# da, en, material_groups = "Gummi", "Rubber", {"Gummi": "Rubber"}

timer.start(decimals=0)  #  takes ~15 minutes to scrape prices for all 5 material groups

for da, en in material_groups.items():
    # Material flow account by source s for material group m
    sources = {
        "V": [V[V.iloc[:, 3] == da].copy()],  #  Virgin materials
        "R": [R[R.iloc[:, 3] == da].copy()],  #  Recycled materials
        "W": [W[W.iloc[:, 3] == da].copy()],  #  Waste for SWM
    }
    # s = "V"  #  debugging only
    # s = "R"  #  for debugging only
    # s = "W"  #  for debugging only
    # l = sources[s]  #  for debugging only

    for s, l in sources.items():  # noqa: E741
        # Map EU Combined Nomenclature (KN) to overall HS commodity code by source s
        H = KN.loc[KN.index.intersection(l[0].index)].copy()

        # Add number of commodities to DataFrames for each material group m × source s
        nh.loc[s, en] = len(sources[s][0])  #  number of all commodities h (for m × s)
        print(f"\n{nh.loc[s, en]} HS commodities for {s} {en} with key to KN for:")
        nHS.loc[s, en] = len(H.index.unique())  #  number of HS commod. with key to KN
        nKN.loc[s, en] = len(H)  #  number of KN commodities with key to HS (for m × s)

        # Dictionary to hold supply/use (S/U) by industries, trade, and nature
        d = {
            "S": ["S prod", "S hh", "S public", "S residual", "S nature", "Import"],
            "U": ["U prod", "U hh", "U public", "U residual", "U nature", "Export"],
        }
        # a = "S"  #  for debugging only
        # b = d[a]  #  for debugging only

        if s == "W":
            pm = 0  #  assume price is zero for source s = W (waste entering SWM)

        elif reuse is True:
            pm = dfp.loc[s, en]  #  reuse price from previous run for source s ∈ {V, R}

        else:
            # Quantity of total throughput by h commod. using Harmonized System (HS)
            q = l[0].loc[:, l[0].columns.get_level_values(0) == "Tilgang i alt"]

            # Throughput-weighted price of imports + exports (StatBank.dk/KN8Y)
            pm, pmh, pmKN = DSTprice(H, q, year)  #  mean price (by HS/KN commodity)

            # Add text column with commodity names to DataFrames used for robustness
            for df, series_text in zip(
                [pmh, pmKN],  #  quantity and price by h (HS) and KN commodity
                [l[0].iloc[:, 2], H.reset_index().set_index("vare")["hstxt"]],
            ):
                for i, row in df.iterrows():
                    df.loc[i, "text"] = series_text[i]  #  name each commodity

            if s == "R":
                # Rename recycled commodity code (HS) back to match the PSUT
                pmh.rename(index=lambda i: i.replace("V", "W"), inplace=True)

            # Store in dict for each combination of material group m and source s
            for dict, df in zip([d_pHS, d_pKN], [pmh, pmKN]):
                dict[en + " " + s] = df  #  add item for m × s (V/R respectively)

            dfp.loc[s, en] = pm  #  add price to dfp (by m × s) for s ∈ {V, R}

        # pd.Series for quantity q of use/supply of m by domestic/foreign origin
        for a, b in d.items():
            prod = l[0].loc[:, l[0].columns.get_level_values(0) == b[0]].sum()
            burn = (b[0], "Indsamling af affald til forbrænding", "383901")
            treat = (b[0], "Behandling og genanvendelse mv. af affald", "383902")
            hh = pd.Series(
                [l[0].loc[:, l[0].columns.get_level_values(0) == b[1]].sum().sum()],
                index=pd.MultiIndex.from_tuples([("Household", "", "")]),
            )
            G = pd.Series(
                [l[0].loc[:, l[0].columns.get_level_values(0) == b[2]].sum().sum()],
                index=pd.MultiIndex.from_tuples([("Government", "", "")]),
            )

            # Identify tangible assets (current and long-term assets) from S/U residual
            assets = pd.Series(
                l[0].loc[:, l[0].columns.get_level_values(0) == b[3]].sum().iloc[0]
                - hh.iloc[0]  #  subtracting residuals from private consumption
                - G.iloc[0],  #  subtracting residuals from government consumption
                index=pd.MultiIndex.from_tuples([("Assets", "", "")]),
            )
            nat = l[0].loc[:, l[0].columns.get_level_values(0) == b[4]].sum()
            foreign = l[0].loc[:, l[0].columns.get_level_values(0) == b[5]].sum()

            if a == "S":
                q = pd.concat([prod, hh, G, assets, nat, foreign[:1]], axis=0)

            else:
                if s == "W":
                    # Distribute net storage to SWM firm (preserving proportionality)
                    SWM = prod.loc[burn] + prod.loc[treat]  #  total use by SWM firm
                    sb = prod.loc[burn] / SWM  #  share collected for incineration
                    st = 1 - sb  #  share collected for treatment and recycling
                    prod.loc[burn] = prod.loc[burn] + sb * assets.iloc[0].copy()
                    prod.loc[treat] = prod.loc[treat] + st * assets.iloc[0].copy()
                    assets.iloc[0] = 0  #  assume only the SWM firm receives waste
                q = pd.concat([prod[1:], hh, G, assets, nat[:1], foreign], axis=0)

            q = q[q > 0]  # drop industries with 0 supply/use of m of source s

            # Multiindex → single index (using industry numbers i)
            q.index = q.index.map(CollapseIndex)

            # pd.Series: value of supply/use of m (in 1,000 DKK)
            v = pm * q  #  value v = mean price of m (DKK/kg) * quantity of m (tons)

            # df for quantity/value by material group m, source s, and origin o
            dfq = pd.DataFrame().rename_axis("i")  #  empty DataFrame for quantity q
            dfv = pd.DataFrame().rename_axis("i")  #  empty DataFrame for value v

            for df, name, series in zip([dfq, dfv], ["q", "v"], [q, v]):
                df[name] = series  #  specify column for quantity q of supply/use
                df["m"] = en  #  record material group m
                df["s"] = s  #  set source s to virgin V, recycled R or waste W
                df["o"] = "d"  #  set origin o to domestic d as default
                if d[a][5] in df.index:  #  if import/export > 0
                    df.loc[d[a][5], "o"] = "f"  # origin o = foreign f

            # Supply/use of quantity/value of virgin/waste material m to DataFrames
            if a == "S":
                qS, vS = pd.concat([qS, dfq]), pd.concat([vS, dfv[dfv["v"] > 0]])

            else:
                qU, vU = pd.concat([qU, dfq]), pd.concat([vU, dfv[dfv["v"] > 0]])

        if nHS.loc[s, en] > 0:
            print(
                "{0} HS commodities for {1} {2}: {3:.2f} DKK/kg based on trade with \n{4}".format(
                    nHS.loc[s, en], s, en, pm, ". ".join(H["nrtxt"].unique())
                )
            )

        else:
            print(f"0 HS commodities for {s} {en}: {pm:.2f} DKK/kg assumed for waste.")

timer.stop()  #  stop and print elapsed time (~2 seconds if reusing "Prices.xlsx")

# Set up key for mapping PSUTs (using 120 industry codes) → to 11 production sectors
k120 = k120[["IO120", "MEEW"]].set_index("IO120")  #  set index to 120 industry codes
k120.columns = ["sector"]  #  set column name to "sector" for merging
non_prod_sectors = pd.DataFrame(
    {
        "IO120": ["Household", "Government", "Assets", "Import", "Export"],
        "sector": ["consum", "consum", "assets", "foreign", "foreign"],
    }
).set_index("IO120")
key = pd.concat([k120[["sector"]], non_prod_sectors], axis=0)

# Merge supply and use DataFrames with key (for production and non-production sectors)
qS = qS.merge(key, how="left", left_index=True, right_index=True)
vS = vS.merge(key, how="left", left_index=True, right_index=True)
qU = qU.merge(key, how="left", left_index=True, right_index=True)
vU = vU.merge(key, how="left", left_index=True, right_index=True)

# Calculate total number of commodities (h, HS, and KN respectively) by m/s respectively
for df in [nh, nKN, nHS]:
    df.loc["Σ_s", :] = df.sum()  #  total number of commodities by material group m
    df["Σ_m"] = df.sum(axis=1)  #  total number of commodities by source s
    for col in df.columns:
        df[col] = df[col].astype(int)  #  convert all columns to integer type
for s in ["V", "R", "W", "Σ_s"]:
    print(
        "\n{0}: Of {1} commodities h, {2} HS commodities are mapped to {3} KN commod.".format(
            s, nh.loc[s, "Σ_m"], nHS.loc[s, "Σ_m"], nKN.loc[s, "Σ_m"]
        )
    )

# Inspect output
qS
vS
qU
vU
dfp
nh
nHS
nKN

# Save quantity/value of supply/use as four separate sheets of Mapping.xlsx
with pd.ExcelWriter(mapping) as writer_mapping:  #  overwrites Excel file if exists
    for name, df in zip(["qS", "vS", "qU", "vU"], [qS, vS, qU, vU]):
        df.to_excel(writer_mapping, sheet_name=name)  #  add sheet to new file

if reuse is False:
    # If Prices.xlsx doesn't exist, save dfp to file (by material group m × source s)
    with pd.ExcelWriter(prices) as writer_p:  #  create four sheets (each one by m × s)
        dfp.to_excel(writer_p, sheet_name="p (DKK per kg)")  #  material prices (DKK/kg)
        nh.to_excel(writer_p, sheet_name="n (all commodities h)")  #  n of commodities h
        nHS.to_excel(writer_p, sheet_name="n (HS commod. mapped to KN)")  #  n of HS
        nKN.to_excel(writer_p, sheet_name="n (KN commod. mapped to HS)")  #  n of KN

    # Save dfp as a LaTeX file with values rounded to 2 decimal places
    dfp.to_latex(f"{tables}Prices.tex", float_format="%.2f")  #  save as LaTeX file

    # Save PricesByHS.xlsx/PricesByKN.xlsx (by material group m × source s × commodity)
    for path, dict in zip([pricesHS, pricesKN], [d_pHS, d_pKN]):
        with pd.ExcelWriter(path) as writer:  #  overwrites Excel file if exists
            for name, df in dict.items():  #  loop over material group m × source V/R
                df.to_excel(writer, sheet_name=name)  #  add sheet to new file

    # Plot CDF of price distribution of KN commodities by material group m and source s
    largeFont()
    dfp.index = ["Virgin", "Recycled"]  #  write out index names to match d_pKN
    for m in material_groups.values():
        sources = {
            "Virgin": d_pKN[f"{m} V"],  #  Virgin materials of material group m
            "Recycled": d_pKN[f"{m} R"],  #  Recycled materials of material group m
        }
        fig, ax = plt.subplots(1, 1)
        for s, p_descending in sources.items():
            # Begin the df with a dummy row to ensure that the step function starts at 0
            p_highest = p_descending.iloc[0].copy()  #  use the highest prices
            p_highest["CDF"] = 0  #  but set the CDF to start at 0
            df = pd.concat([p_highest.to_frame().T, p_descending])  #  KN commod. prices

            # Plot the Cumulative Distribution Function (CDF) as a step function
            linestyle = "-" if s == "Virgin" else "--"  #  dashed line for Recycled
            ax.step(df["CDF"], df["p"], label=s + " " + m, ls=linestyle, lw=3)

            # Add a dotted horizontal line at weighted mean price for each source s
            ax.axhline(y=dfp.loc[s, m], color="gray", ls=":", lw=3)
        ax.set_ylabel("Price (DKK/kg), log scale")
        ax.set_yscale("log")  #  make y-axis logarithmic to visualize price distribution
        ax.legend(bbox_to_anchor=(0.5, 1.2), ncols=2)  #  legend above plot (by 20%)
        fig.tight_layout()
        fig.savefig(f"{figures}CDF_{m}.pdf", edgecolor="k")  #  save plot as PDF

########################################################################################
#   4. CREATE PSUTs BY MATERIAL GROUP m (FOR EXCEL & LaTeX)
########################################################################################
# Subset quantity (in tons) of material supply/use by source s
SV = qS[qS["s"] == "V"]  #  supply of V (output of virgin materials)
SR = qS[qS["s"] == "R"]  #  supply of R (output of recycled materials)
SW = qS[qS["s"] == "W"]  #  supply of W (output of waste for SWM)
UV = qU[qU["s"] == "V"]  #  use of V (input of virgin materials)
UR = qU[qU["s"] == "R"]  #  use of R (input of recycled materials)
UW = qU[qU["s"] == "W"]  #  use of W (input of waste entering SWM)

# Create new overview file based on the template, replacing existing overview file
shutil.copyfile(PSUTs_m_temp, PSUTs_m)  #  copy and overwrite the overview file
wb = load_workbook(filename=PSUTs_m, keep_vba=True)  #  load workbook but keep macros

# Note the number of production sectors in the existing sheet "ReadMe"
readme_sheet = wb["ReadMe"]
readme_sheet["B1"] = len(k120["sector"].unique())

for m in material_groups.values():  #  loop over material groups m ∈ M
    # Subset DataFrames by source s to material group m (in dictionaries for supply/use)
    Sm = {"V": SV[SV["m"] == m], "R": SR[SR["m"] == m], "W": SW[SW["m"] == m]}
    Um = {"V": UV[UV["m"] == m], "R": UR[UR["m"] == m], "W": UW[UW["m"] == m]}

    # Create empty DataFrame with MultiIndex columns matching (name, s) format
    columns = pd.MultiIndex.from_product([["Supply", "Use"], ["V", "R", "W"]])
    index = list(sectors.keys())  #  use sector codes as index
    PSUT = pd.DataFrame(0, index=index, columns=columns, dtype=float)

    # Fill PSUT DataFrame with supply/use data by sector × source s
    for name, dict in zip(["Supply", "Use"], [Sm, Um]):  #  loop over supply/use dicts
        for s, df in dict.items():  #  loop over sources s ∈ {V, R, W}
            for code, sector in sectors.items():  #  loop over MEEW sectors
                PSUT.loc[code, (name, s)] = df["q"][df["sector"] == code].sum()
    PSUT = PSUT.replace(0, None) / 1000  #  replace 0 with NaN; convert from tons to kt

    # Save to Excel file
    sheet = wb.create_sheet(title=m)  #  create a new sheet for material group m
    for c_idx, col in enumerate(PSUT.columns, start=2):  #  add column names to sheet
        sheet.cell(row=1, column=c_idx, value=col[0])  #  add first level of MultiIndex
        sheet.cell(row=2, column=c_idx, value=col[1])  #  add second level of MultiIndex
    for r_idx, row in enumerate(PSUT.itertuples(), start=3):  #  add data rows
        for c_idx, value in enumerate(row, start=1):
            sheet.cell(row=r_idx, column=c_idx, value=value)

    # Prepare table for LaTeX with elaborated sector names and a single decimal place
    PSUT.index = list(sectors.values())  #  use sector names as index instead of codes
    PSUT.loc["Total"] = PSUT.sum()  #  add Total row at the bottom (to show S|U balance)
    table = PSUT.to_latex(na_rep="", float_format="%.1f", column_format="lrrr|rrr")
    table = table.replace(
        "multicolumn{3}{r}{Supply}", "multicolumn{3}{l|}{Supply}"  #  left align & line
    ).replace(
        "multicolumn{3}{r}{Use}", "multicolumn{3}{l}{Use}"  #  left align
    )

    # Add \midrule before the Total row
    lines = table.split("\n")
    for i, line in enumerate(lines):
        if line.startswith("Total"):
            lines.insert(i, "\\midrule")
            break
    table = "\n".join(lines)

    with open(f"{tables}PSUT_{m}.tex", "w") as f:
        f.write(table)  #  save the modified table as a LaTeX file

# Save and close the overview file after the loop
wb.save(PSUTs_m)  #  save the workbook
wb.close()  #  close the workbook

########################################################################################
#   5. SECONDARY MATERIAL USE (SMU) RATES
########################################################################################
# Subset quantity of domestic use (in tons) by source s ∈ {V, R}
UVd = UV[UV["o"] == "d"]  #  domestic use of V (input of virgin materials)
URd = UR[UR["o"] == "d"]  #  domestic use of R (input of recycled materials)

# Aggregate by material m
UVdm = UVd.groupby("m")["q"].sum()  #  domestic use of V (virgin materials) by m
URdm = URd.groupby("m")["q"].sum()  #  domestic use of R (recycled materials) by m
qUdm = pd.concat([UVdm, URdm], axis=1, keys=["V", "R"]).T / 1000  #  kilotonnes (kt)
qUdm.loc["M"] = qUdm.sum()  #  domestic material use (M=V+R) by material group m (in kt)

# Total domestic use of virgin (V) and recycled (R) materials across all materials m ∈ M
qUdm["Total"] = qUdm.sum(axis=1)  #  total domestic use of V and R (in kt)

# Domestic secondary material use (SMU) rates as R's share of total domestic use of VR
qUdm.loc["SMU"] = 100 * qUdm.loc["R"] / qUdm.loc["M"]  #  R as share of M (in %)

# Save as Excel and LaTeX file
qUdm.to_excel(SMU, sheet_name="SMU rate (%)")  #  save as Excel file (without units)

# Set up LaTeX format: thousands separator for domestic use in kt, 1 decimal for SMU row
qUdm.index = ("$V^D$ (in kt)", "$R^D$ (in kt)", "$M^D$ (in kt)", "$SMU$ (in \%)")
qUdm.iloc[:3] = qUdm.iloc[:3].apply(lambda x: x.apply(lambda y: f"{y:,.0f}"))  #  1,000
qUdm.iloc[3] = qUdm.iloc[3].apply(lambda x: f"{x:.1f}")  #  1 decimal place for SMU rate
qUdm_formatted = qUdm.to_latex(escape=False, column_format="lrrrrrr")  #  formatting

# Add \midrule before and after the $M^D row
lines = qUdm_formatted.split("\n")
for i, line in enumerate(lines):
    if line.startswith("$M"):
        lines.insert(i + 1, "\\midrule")  #  insert after the row $M^D (in kt)$
        lines.insert(i, "\\midrule")  #  insert before the row $M^D (in kt)$
        break
qUdm_table = "\n".join(lines)

with open(f"{tables}/SMU.tex", "w") as f:
    f.write(qUdm_table)  #  save the modified table as a LaTeX file

########################################################################################
#   6. RECYCLING INTENSITIES (μ^R)
########################################################################################
# Subset to supply by domestic production industries (material output quantity in tons)
not_domestic_production = ["383902", "Household", "Government", "Assets", "Import"]
SRd = SR.drop([i for i in not_domestic_production if i in SR.index], errors="ignore")
SWd = SW.drop([i for i in not_domestic_production if i in SW.index], errors="ignore")

# Shared arguments for merging DataFrames
kwargs = {"how": "outer", "left_index": True, "right_index": True}  #  use as **kwargs

with pd.ExcelWriter(scrap) as writer_scrap:  #  overwrites Excel file if exists
    for m in material_groups.values():
        # Subset to supply of material group m by domestic production industries
        SRdm = SRd[SRd["m"] == m]  #  supply of recycled materials of material group m
        SWdm = SWd[SWd["m"] == m]  #  supply of waste materials of material group m

        # Create DataFrame for output of scrap of material m by source s ∈ {R, W}
        SRWdm = pd.DataFrame(SRdm["q"]).merge(
            pd.DataFrame(SWdm["q"]), suffixes=("_m^R", "_m^W"), **kwargs
        )

        # Total scrap material output q_m^WR as sum of waste and recycled materials
        SRWdm["q_m^WR"] = SRWdm.sum(axis=1)  #  total scrap of material m

        # Recycling intensity (μ^R) as share of recycled outputs relative to total scrap
        SRWdm["μ_m^R"] = SRWdm["q_m^R"] / SRWdm["q_m^WR"]  #  recycling intensity of m

        # Print overview of recyclers, i.e., industries with recycling intensity μ_m^R>0
        if not SRWdm["μ_m^R"].isna().all():
            recyclers = SRWdm[SRWdm["μ_m^R"].notna()]
            print(f"\n{len(recyclers)} industries supply recycled {m}:\n", recyclers)

        else:
            print(f"\nNo industries supply recycled {m}.")

        # Save total scrap material output and recycling intensities to Excel file
        SRWdm.to_excel(writer_scrap, sheet_name=m)  #  add sheet to new Excel file

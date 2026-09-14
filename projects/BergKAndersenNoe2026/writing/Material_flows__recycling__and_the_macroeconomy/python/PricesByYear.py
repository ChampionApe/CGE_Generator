"""
PricesByYear.py calculates time series for material prices based on trade data.

Functions:
- DSTscraper: Collects value and quantity of commodity trade from Statistics Denmark API.
- DSTprice: Calculates weighted mean prices of materials based on trade and throughput.

Output:
- PricesByYear.xlsx: Time series for virgin/recycled material prices by material group.
- Price_[m].pdf: Price trend plots for each material group m as PDF files.
- Price_[m].png: Price trend plot for a material m (plastic) as PNG file.

Prerequisites:
- KeyCommodities.xlsx: Key mapping detailed EU Combined Nomenclature (KN) codes (used for trade at StatBank.dk/KN8Y) → Harmonized System (HS) codes (used for PSUTs20.xlsm).
- KeySources.xlsx: Statistics Denmark's classification of HS commodities as services, raw materials, semi-finished, or final products.
- PSUTs20.xlsm: Statistics Denmark's detailed physical supply-use tables for 2020.
- stdPlotting.py: Standard plotting settings that must be loaded from working directory.
- PyDST (Python package): Scraper to access the Statistics Denmark API.
- timer (Python package): Timer to track elapsed time for running script.
- tqdm (Python package): Progress bar for tracking scraping progress.
"""

########################################################################################
#   0. SETUP
########################################################################################
# Imports
import os
from time import sleep

import numpy as np
import pandas as pd
import PyDST  # for Statistics Denmark API GitHub.com/KristianOlesenLarsen/PyDST
import seaborn as sns
import tqdm  # progress bar GitHub.com/tqdm/tqdm
from timer import Timer  # track elapsed time PyPi.org/project/timer-for-python

# Specify working directory (wd) and its parent folder
parent = "C:/Users/au687527/GitHub/MaterialFlows/"  #  parent folder
os.chdir(parent + "python")  #  set working directory
from stdPlotting import *  # import standard plotting settings from working directory

# Overview of files (required inputs and created outputs)
key_h = "KeyCommodities.xlsx"  #  key (KN commodity codes → HS codes)
key_s = "KeySources.xlsx"  #  key (HS commodity codes → service/raw/semi-finished/final)
PSUTs = "PSUTs20.xlsm"  #  physical supply-use tables (currently 2020)
pricesYear = "PricesByYear.xlsx"  #  time series for prices by t (reused if it exists)

# Paths for figures (pushed to Overleaf document via GitHub)
figures = parent + "1_figures/"  #  path for figures

# Key for mapping detailed EU Combined Nomenclature (KN) → overall commodity number (HS)
KN = pd.read_excel(key_h, index_col=0, dtype=str).dropna()  #  1035 rows without HS code

# Classification (services, raw materials, semi-finished products, or finished products)
VT = pd.read_excel(key_s, index_col=0, header=[0, 1, 2])  #  match PSUTs' 3-level header

# Read detailed material flow accounts (physical supply-use tables)
PSUT = pd.read_excel(
    PSUTs,
    index_col=1,
    skiprows=[0, 1, 4, 6, 7],
    header=[0, 1, 2],
    sheet_name="Alle NRNR",
)

# MANUALLY DELETE "PricesByYear.xlsx" BEFORE RUN TO SCRAPE AND RECALCULATE PRICES ANEW
if os.path.exists(pricesYear):
    reuse = True  #  reuse from previous run (by material group m × source s × year t)
    prices_by_year = {
        "Metal": pd.read_excel(pricesYear, index_col=0, sheet_name="Metal"),
        "Paper": pd.read_excel(pricesYear, index_col=0, sheet_name="Paper"),
        "Plastic": pd.read_excel(pricesYear, index_col=0, sheet_name="Plastic"),
        "Rubber": pd.read_excel(pricesYear, index_col=0, sheet_name="Rubber"),
        "Textile": pd.read_excel(pricesYear, index_col=0, sheet_name="Textile"),
    }
else:
    reuse = False  #  if PricesByYear.xlsx doesn't exist, scrape prices anew
    prices_by_year = {}  #  empty dictionary to store scraped prices (by m × s × t)

# Specify years
base_year = "2020"  #  year matching the material flow accounts
years = [str(year) for year in range(2016, 2024 + 1)]  #  years to scrape trade data for

# Dictionary of Danish and English names for material groups (column C in PSUT)
material_groups = {
    # "Animalske og vegetabilske produkter": "Biological",
    # "Kemiske": "Chemical",  #  only one waste group, of which 99.9% is imported
    # "Bygge og anlæg": "Construction",  #  no keys to link to EU Combined Nomenclature
    # "Elektrisk og elektronik": "Electrical",  #  no raw materials/semi-finished prod.
    # "Energi": "Energy",  #  no keys to link energy waste to EU Combined Nomenclature
    # "Glas": "Glass",  #  no raw materials or semi-finished products
    "Jern og metal": "Metal",
    # "Olie": "Oil",  #  no waste commodities
    # "Diverse": "Other",  #  broad: unrealistic to literally substitute garbage for gems
    "Papir": "Paper",
    "Plast": "Plastic",
    "Gummi": "Rubber",
    "Tekstil og beklædning": "Textile",
    # "Træ": "Wood",  #  no keys to link wood waste to EU Combined Nomenclature
}


########################################################################################
#   1. FUNCTIONS FOR SCRAPING AND PROCESSING SCRAPED DATA
########################################################################################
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
            return np.nan, np.nan  # return NaN scalars for v_kn, q_kn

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

    pHS.dropna(inplace=True)  #  drop commodities h (HS) with 0 imports and exports

    # Mean price (DKK/kg) weighted by total throughput q of each h (HS) ∈ m of source s
    qm = pHS["q"].sum()  #  total throughput quantity q of all h ∈ m of source s
    pm = (pHS["p"] * pHS["q"]).sum() / qm  #  weights: total throughput q of h

    return pm


timer = Timer()  #  function to track elapsed time during loop over material groups


########################################################################################
#   2. LOOP OVER MATERIAL GROUPS
########################################################################################
# Merge physical supply-use table with classification of services and commodities
c = VT[["V_T1", "V"]].merge(PSUT, how="right", left_index=True, right_index=True)

# Classify source s as virgin V (raw materials/semi-finished) or recycled R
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

# Rename recycled commodity code (HS) to match mapping for EU Combined Nomenclature (KN)
R.rename(index=lambda i: i.replace("W", "V"), inplace=True)

# da, en, material_groups = "Jern og metal", "Metal", {"Jern og metal": "Metal"}
# da, en, material_groups = "Papir", "Paper", {"Papir": "Paper"}  #  use for debugging!
# da, en, material_groups = "Plast", "Plastic", {"Plast": "Plastic"}
# da, en, material_groups = "Gummi", "Rubber", {"Gummi": "Rubber"}

timer.start(decimals=0)  #  took 2h 22m 2s to loop over all 5 material groups

# Save mean price by m, s, and t in PricesByYear.xlsx (creates new file if unexisting)
with pd.ExcelWriter(pricesYear) as writerYear:
    for da, en in material_groups.items():
        # Material flow account by source s for material group m
        sources = {
            "Virgin": [V[V.iloc[:, 3] == da].copy()],  #  Virgin materials
            "Recycled": [R[R.iloc[:, 3] == da].copy()],  #  Recycled materials
        }

        if reuse is True:  #  reuse prices from previous run
            pm = prices_by_year[en]  #  prices for m (by s × t)
            pm.index = pm.index.astype(str)  #  convert year index t to string

        else:
            # Create empty df to store price by source s for material group m during loop
            pm = pd.DataFrame(index=years)

            for s, l in sources.items():  # noqa: E741
                col_name = s + " " + en  #  column name by source s and material group m

                # Map EU Combined Nomenclature (KN) to overall HS commodity code (by s)
                H = KN.loc[KN.index.intersection(l[0].index)].copy()

                for t in tqdm.tqdm(years, desc=f"{s} {en}, {years[0]}-{years[-1]}"):
                    # Total throughput by h commodities using the Harmonized System (HS)
                    q = l[0].loc[:, l[0].columns.get_level_values(0) == "Tilgang i alt"]

                    # Throughput-weighted price of imports + exports (StatBank.dk/KN8Y)
                    pm.loc[t, col_name] = DSTprice(H, q, t)  #  by source s and year t

            prices_by_year[en] = pm  #  store prices for m (by s × t) in dictionary

        # Save prices of virgin/recycled in a separate sheet for each material group m
        pm.to_excel(writerYear, sheet_name=en)  #  overwrites any existing sheet

        # Plot the development over time for the price of material group m by source s
        largeFont()
        fig, ax = plt.subplots(1, 1)
        sns.lineplot(data=pm, lw=3, ax=ax)
        for s in pm.columns:  #  dotted horizontal line at 2020 value for each source s
            ax.axhline(y=pm.loc[base_year, s], color="gray", ls=":", lw=3)
        ax.set_xticks(ax.get_xticks()[::2])  #  show every second year
        ax.set_ylabel("Price (nominal DKK/kg)")
        ax.set_ylim(bottom=0)  # set the y-axis to start at 0
        ax.legend(bbox_to_anchor=(0.5, 1.2), ncols=2)  #  legend above plot (by 20%)
        fig.tight_layout()
        fig.savefig(f"{figures}Price_{en}.pdf", edgecolor="k")  #  save plot as PDF
        if en == "Plastic":
            fig.savefig(f"Price_{en}.png", edgecolor="k")  #  save plot as PNG

timer.stop()  #  stop and print elapsed time (~2 seconds if reusing "PricesByYear.xlsx")

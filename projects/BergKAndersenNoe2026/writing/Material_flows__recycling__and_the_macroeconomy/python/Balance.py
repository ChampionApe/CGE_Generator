"""
Balance.py aggregates PSUTs (by m × s) for showing the material balance at 2020 baseline.

Functions:
- CollapseIndex: Collapses multiindex to single index for DataFrames.

Output:
- FinalPSUTsByMaterialGroup.xlsm: Physical supply-use tables aggregated by material group

Prerequisites:
- KeyIndustries.xlsx: Sheet "Key_120" maps 120 industry codes → 11 production sectors.
- KeySources.xlsx: Statistics Denmark's classification of HS commodities as services, raw materials, semi-finished, or final products.
- PSUTs20.xlsm: Statistics Denmark's detailed physical supply-use tables for 2020.
- PSUTsByMaterialGroup_template.xlsx: Template → organizing material flow data by group.
"""

########################################################################################
#   0. SETUP
########################################################################################
# Imports
import os
import shutil

import pandas as pd
from openpyxl import load_workbook

# Set the default display format for floating-point numbers to zero decimal places
# pd.options.display.float_format = "{:.0f}".format
# pd.reset_option("display.float_format")

# Specify working directory (wd) and its parent folder
parent = "C:/Users/au687527/GitHub/MaterialFlows/"  #  parent folder
os.chdir(parent + "python")  #  set working directory

# Overview of files (required inputs and created outputs)
key_i = "KeyIndustries.xlsx"  #  key (120 industry codes → 11 sectors)
key_s = "KeySources.xlsx"  #  key (HS commodity codes → service/raw/semi-finished/final)
mapping = "Balance_mapping.xlsx"  #  mapping (will be replaced if file already exists)
PSUTs = "PSUTs20.xlsm"  #  physical supply-use tables (currently 2020)
PSUTs_m = "PSUTsByMaterialGroup_balance.xlsm"  #  PSUTs by m (replaced if file exists)
PSUTs_m_temp = "PSUTsByMaterialGroup_template.xlsm"  #  existing template (with macro)

# Paths for LaTeX tables (pushed to Overleaf document via GitHub)
tables = parent + "1_tables/"  #  path for LaTeX tables

# Key for mapping 120 industry codes → the 11 production sectors of our MEEW model
k120 = pd.read_excel(key_i, sheet_name="Key_120", dtype=str)  #  sheet by 120 industries

# Classification (services, raw materials, semi-finished products, or final products)
VT = pd.read_excel(key_s, index_col=0, header=[0, 1, 2])  #  match PSUTs' 3-level header

# Read detailed material flow accounts (physical supply-use table)
PSUTs = pd.read_excel(
    PSUTs,
    index_col=1,
    skiprows=[0, 1, 4, 6, 7],
    header=[0, 1, 2],
    sheet_name="Alle NRNR",
)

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


########################################################################################
#   2. CLASSIFY SOURCES AS FINAL F, VIRGIN V, RECYCLED R, OR WASTE W
########################################################################################
# Merge physical supply-use table with classification of services and commodities
c = VT[["V_T1", "V"]].merge(PSUTs, how="right", left_index=True, right_index=True)

# Rename columns in PSUT to match the sectors of our model
for old_name, new_name in col_names.items():
    c.columns = pd.MultiIndex.from_tuples(
        [(col[0].replace(old_name, new_name), col[1], col[2]) for col in c.columns]
    )
# c.columns.get_level_values(0).unique()  #  check unique column names are as intended

# Final goods F (finished products and services)
F = c[c.loc[:, c.columns.get_level_values(0) == "V"].eq("FINIPROD").any(axis=1)]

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
# Create empty DataFrames to store quantity (q) of supply/use (S/U) during loop
qS, qU = pd.DataFrame(), pd.DataFrame()  # including final goods F

# da, en, material_groups = "Jern og metal", "Metal", {"Jern og metal": "Metal"}
# da, en, material_groups = "Papir", "Paper", {"Papir": "Paper"}  #  use for debugging!
# da, en, material_groups = "Plast", "Plastic", {"Plast": "Plastic"}
# da, en, material_groups = "Gummi", "Rubber", {"Gummi": "Rubber"}

for da, en in material_groups.items():
    # Material flow account by source s for material group m
    sources = {
        "F": [F[F.iloc[:, 3] == da].copy()],  #  Final goods
        "V": [V[V.iloc[:, 3] == da].copy()],  #  Virgin materials
        "R": [R[R.iloc[:, 3] == da].copy()],  #  Recycled materials
        "W": [W[W.iloc[:, 3] == da].copy()],  #  Waste for SWM
    }
    # s = "F"  #  debugging only
    # s = "V"  #  debugging only
    # s = "R"  #  for debugging only
    # s = "W"  #  for debugging only
    # l = sources[s]  #  for debugging only

    for s, l in sources.items():  # noqa: E741
        # Dictionary to hold supply/use (S/U) by industries, trade, and nature
        d = {
            "S": ["S prod", "S hh", "S public", "S residual", "S nature", "Import"],
            "U": ["U prod", "U hh", "U public", "U residual", "U nature", "Export"],
        }
        # a = "S"  #  for debugging only
        # b = d[a]  #  for debugging only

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

            # DataFrame for quantity by material group m, source s, and origin o
            dfq = pd.DataFrame().rename_axis("i")  #  empty DataFrame for quantity q
            dfq["q"] = q  #  specify column for quantity q of supply/use
            dfq["m"] = en  #  record material group m
            dfq["s"] = s  #  set source s to virgin V, recycled R or waste W
            dfq["o"] = "d"  #  set origin o to domestic d as default
            if d[a][5] in dfq.index:  #  if import/export > 0
                dfq.loc[d[a][5], "o"] = "f"  # origin o = foreign f

            # Supply/use of quantity of final goods/virgin/waste material m to DataFrame
            if a == "S":
                qS = pd.concat([qS, dfq])

            else:
                qU = pd.concat([qU, dfq])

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
qU = qU.merge(key, how="left", left_index=True, right_index=True)

# Inspect output
qS
qU

# Save quantity/value of supply/use as four separate sheets of Mapping.xlsx
with pd.ExcelWriter(mapping) as writer_mapping:  #  overwrites Excel file if exists
    for name, df in zip(["qS", "qU"], [qS, qU]):
        df.to_excel(writer_mapping, sheet_name=name)  #  add sheet to new file

########################################################################################
#   4. CREATE PSUTs BY MATERIAL GROUP m (FOR EXCEL & LaTeX)
########################################################################################
# Subset quantity (in tons) of material supply/use by source s
SF = qS[qS["s"] == "F"]  #  supply of F (output of final goods)
SV = qS[qS["s"] == "V"]  #  supply of V (output of virgin materials)
SR = qS[qS["s"] == "R"]  #  supply of R (output of recycled materials)
SW = qS[qS["s"] == "W"]  #  supply of W (output of waste for SWM)
UF = qU[qU["s"] == "F"]  #  use of F (input of final goods)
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
    Sm = {
        "F": SF[SF["m"] == m],
        "V": SV[SV["m"] == m],
        "R": SR[SR["m"] == m],
        "W": SW[SW["m"] == m],
    }
    Um = {
        "F": UF[UF["m"] == m],
        "V": UV[UV["m"] == m],
        "R": UR[UR["m"] == m],
        "W": UW[UW["m"] == m],
    }

    # Create empty DataFrame with MultiIndex columns matching (name, s) format
    columns = pd.MultiIndex.from_product(
        [["Supply", "Use"], ["F", "V", "R", "W", "Balance"]]
    )
    index = list(sectors.keys())  #  use sector codes as index
    PSUT = pd.DataFrame(0, index=index, columns=columns, dtype=float)
    PSUT = PSUT.iloc[:, :-1]  #  only Balance column on supply side

    # Fill PSUT DataFrame with supply/use data by sector × source s
    for name, dict in zip(["Supply", "Use"], [Sm, Um]):  #  loop over supply/use dicts
        for s, df in dict.items():  #  loop over sources s ∈ {F, V, R, W}
            for code, sector in sectors.items():  #  loop over MEEW sectors
                PSUT.loc[code, (name, s)] = df["q"][df["sector"] == code].sum()
    PSUT = PSUT.replace(0, None) / 1000  #  replace 0 with NaN; convert from tons to kt

    # Add balance (use minus supply) column and total row to show balance at all levels
    PSUT[("Supply", "Balance")] = PSUT["Use"].sum(axis=1) - PSUT["Supply"].sum(axis=1)
    PSUT.loc["Total"] = PSUT.sum()  #  add Total row at the bottom (to show S|U balance)

    # Save to Excel file
    sheet = wb.create_sheet(title=m)  #  create a new sheet for material group m
    for c_idx, col in enumerate(PSUT.columns, start=2):  #  add column names to sheet
        sheet.cell(row=1, column=c_idx, value=col[0])  #  add first level of MultiIndex
        sheet.cell(row=2, column=c_idx, value=col[1])  #  add second level of MultiIndex
    for r_idx, row in enumerate(PSUT.itertuples(), start=3):  #  add data rows
        for c_idx, value in enumerate(row, start=1):
            sheet.cell(row=r_idx, column=c_idx, value=value)

    # Prepare table for LaTeX with elaborated sector names and a single decimal place
    PSUT.index = list(sectors.values()) + ["Total"]  #  index: use sector names + Total
    table = PSUT.to_latex(na_rep="", float_format="%.1f", column_format="lrrrrr|rrrr")
    table = table.replace(
        "multicolumn{5}{r}{Supply}", "multicolumn{5}{l|}{Supply}"  #  left align & line
    ).replace(
        "multicolumn{4}{r}{Use}", "multicolumn{4}{l}{Use}"  #  left align
    )

    # Add \midrule before the Total row
    lines = table.split("\n")
    for i, line in enumerate(lines):
        if line.startswith("Total"):
            lines.insert(i, "\\midrule")
            break
    table = "\n".join(lines)

    with open(f"{tables}Balance_{m}.tex", "w") as f:
        f.write(table)  #  save the modified table as a LaTeX file

# Save and close the overview file after the loop
wb.save(PSUTs_m)  #  save the workbook
wb.close()  #  close the workbook

"""
Identification.py identifies sector mapping based on material use and waste generation.

Functions:
- map_MEEW_codes: Maps industries to MEEW sectors based on use of each material group.

Output:
- Identification.xlsm: For each material group m, shows each sector's (and individual industry's) share of total supply/use of VR (virgin and recycled materials)—and share of total supply of W (waste for SWM)—by domestic industries.
- KeyIndustries.xlsx: New sheets map industries (146/120 respectively) → 11 MEEW sectors.

Prerequisites:
- Identification_template.xlsm: Template for Identification.xlsm, containing a ReadMe sheet and macro for formatting.
- KeyIndustries.xlsx: Mapping of 146 industries → 120 → 56 (GreenREFORM) → 9 (MAKRO).
- KeySources.xlsx: Statistics Denmark's classification of HS commodities as services, raw materials, semi-finished, or final products.
- PSUTs20.xlsm: Statistics Denmark's detailed physical supply-use tables for 2020.
"""

########################################################################################
#   0. SETUP
########################################################################################
# Imports
import os
import shutil 

import pandas as pd
from openpyxl import load_workbook

# Set the default display format for floating-point numbers
pd.options.display.float_format = "{:.2f}".format
# pd.reset_option("display.float_format")

# Specify working directory (wd)
os.chdir(r"C:\Users\au687527\GitHub\MaterialFlows\Python")  #  set working directory

# Overview of files (required inputs and created outputs)
ident = "Identification.xlsm"  #  identification (will be replaced if it exists)
key_i = "KeyIndustries.xlsx"  #  key (146 industry codes → 120 → 56 → 9)
key_s = "KeySources.xlsx"  #  key (HS commodity codes → service/raw/semi-finished/final)
PSUTs = "PSUTs20.xlsm"  #  physical supply-use tables (currently 2020)
template = "Identification_template.xlsm"  #  existing template (with ReadMe & macro)

# Key for mapping 146 industry codes → 120 industry codes → 56 (GreenREFORM) → 9 (MAKRO)
k146 = pd.read_excel(key_i, header=[0, 1], dtype=str)  #  full key by 146 industry codes

# Classification (services, raw materials, semi-finished products, or final products)
VT = pd.read_excel(key_s, index_col=0, header=[0, 1, 2])  #  match PSUTs' 3-level header

# Read detailed material flow accounts (physical supply-use table)
PSUT_full = pd.read_excel(
    PSUTs,
    index_col=1,
    skiprows=[0, 1, 4, 6, 7],
    header=[0, 1, 2],
    sheet_name="Alle NRNR",
)

# Threshold for material group specific manufacturing ("Other manufacturing" ≤ threshold)
threshold = 20  #  pct. of total use of each material group m ∈ M by domestic industries

material_groups = {
    # "Biological": "Animalske og vegetabilske produkter",  #  broad: too heterogeneous
    # "Chemical": "Kemiske",  #  only one recycled material, of which 99.9% is imported
    # "Construction": "Bygge og anlæg",
    # "Electrical": "Elektrisk og elektronik",  #  no virgin or recycled materials
    # "Energy": "Energi",
    # "Glass": "Glas",  #  no raw materials or semi-finished products
    "Metal": "Jern og metal",
    # "Oil": "Olie",  #  no recycled materials or waste fractions
    # "Other": "Diverse",  #  broad: unrealistic to literally substitute garbage for gems
    "Paper": "Papir",
    "Plastic": "Plast",
    "Rubber": "Gummi",
    "Textile": "Tekstil og beklædning",
    # "Wood": "Træ",
}

# Dictionary of production sector codes and names for our MEEW model
prod_sectors = {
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
}

########################################################################################
#   1 CREATE IDENTIFICATION OF SUPPLY AND USE OF EACH MATERIAL
########################################################################################
# Subset full table to the 5 material groups of our analysis on (column C in PSUT)
PSUT = PSUT_full[PSUT_full.iloc[:, 1].isin(material_groups.values())].copy()
# PSUT = PSUT_full.copy()  #  all material groups

# Merge physical supply-use table with classification of services and commodities
c = VT[["V_T1", "V"]].merge(PSUT, how="right", left_index=True, right_index=True)

# Rename "Indenlandsk omsætning" to "Tilgang fra brancher" (supply from production)
c.columns = pd.MultiIndex.from_tuples(
    [
        (
            col[0].replace("Indenlandsk omsætning", "Tilgang fra brancher"),
            col[1],
            col[2],
        )
        for col in c.columns
    ]
)

# Classify: Subset as services, raw, semi-finished, final, other, or not available
SERVICE = c[c.loc[:, c.columns.get_level_values(0) == "V_T1"].eq("T").any(axis=1)]
RAW = c[c.loc[:, c.columns.get_level_values(0) == "V"].eq("RAWPROD").any(axis=1)]
SEMI = c[
    (c.loc[:, c.columns.get_level_values(0) == "V"].eq("SEMIPROD").any(axis=1))
    & ~(c.index.str.startswith("V710600", na=False))  #  silver
    & ~(c.index.str.startswith("V710800", na=False))  #  gold
    & ~(c.index.str.startswith("V711000", na=False))  #  platinum
].copy()
FINAL = c[c.loc[:, c.columns.get_level_values(0) == "V"].eq("FINIPROD").any(axis=1)]
OTHER = c[c.loc[:, c.columns.get_level_values(0) == "V"].eq("YY").any(axis=1)]
NA = c[c.loc[:, c.columns.get_level_values(0) == "V"].isna().any(axis=1)]

# Classify source s as virgin V (raw materials/semi-finished), recycled R, or waste W
V = pd.concat([RAW, SEMI])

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
W = c[
    (c.index.str.startswith("WA", na=False))  #  waste for solid waste management (SWM)
    & ~(c.index.str.startswith("WAS", na=False))  #  secondary waste from SWM
    & ~(c.index.str.startswith("WAZ", na=False))  #  balance accounts for waste
].copy()

# Total supply quantity by material state s
print(
    f"\n{len(V) + len(R) + len(W)} commodities, comprised by {len(V)} virgin material commodities V (of which {len(RAW)} are raw material commodities and {len(SEMI)} are semi-finished products), {len(R)} recycled material commodities R, and {len(W)} waste fractions W for solid waste management (SWM).",
    "Raw materials only make up {0} pct. of the total weight of virgin materials. The magnitude of recycled materials and waste for SWM equates to {1} and {2} pct. of the total weight of virgin products for the material groups {3}.\n".format(
        round(
            100
            * RAW.loc[:, RAW.columns.get_level_values(0) == "Tilgang i alt"]
            .sum()
            .iloc[0]
            / V.loc[:, V.columns.get_level_values(0) == "Tilgang i alt"].sum().iloc[0],
            2,
        ),
        round(
            100
            * R.loc[:, R.columns.get_level_values(0) == "Tilgang i alt"].sum().iloc[0]
            / V.loc[:, V.columns.get_level_values(0) == "Tilgang i alt"].sum().iloc[0],
            1,
        ),
        round(
            100
            * W.loc[:, W.columns.get_level_values(0) == "Tilgang i alt"].sum().iloc[0]
            / V.loc[:, V.columns.get_level_values(0) == "Tilgang i alt"].sum().iloc[0],
            1,
        ),
        ", ".join(material_groups),
    ),
)


########################################################################################
#   2 CREATE NEW KEY FOR AGGREGATING INDUSTRIES
########################################################################################
# Materials aggregate of virgin V (raw materials/semi-finished) and recycled materials R
VR = pd.concat([V, R])  #  all commodities of virgin and recycled materials

# Dictionary of use & supply by domestic industries
dict = {
    "VR_out": "Tilgang fra brancher",
    "W_out": "Tilgang fra brancher",
    "VR_in": "Forbrug i produktionen",
}

# Sector identification by share of total use of VR and
for key, val in dict.items():
    shares = pd.DataFrame()  #  empty df for supply/use of VR/W by domestic industries

    for English, Danish in material_groups.items():  #  loop over material groups m ∈ M
        if key == "W_out":  #  supply of waste for solid waste management (SWM)
            qm = W[W.iloc[:, 3].eq(Danish)].copy()  #  subset W by material group m
        else:  #  supply/use of virgin and recycled materials
            qm = VR[VR.iloc[:, 3].eq(Danish)].copy()  #  subset VR by material group m
        qmi = qm.loc[:, qm.columns.get_level_values(0) == val].sum()  #  industries
        qmi = qmi[val]  #  3-level MultiIndex → 2-level MultiIndex (by industry)

        # Convert from tons to share of total supply/use of VR/W by domestic industries
        shares[English] = 100 * qmi.iloc[1:].div(qmi.iloc[0])  #  in pct.

    if key == "VR_in":
        # For industry i, find the m with largest share of total use of each material
        shares["Largest"] = shares.apply(
            lambda row: row.idxmax() if (row.max() > row.nlargest(2).iloc[-1]) else "",
            axis=1,
        )

    dict[key] = shares.replace(0, None)  #  replace zeros with None and store in dict

# Create DataFrame with supply and use of 5 material groups by 120 domestic industries
SU = pd.concat(dict, axis=1).rename_axis(("Industry", "i"))  #  rename index to i
SU.index = SU.index.droplevel(0)  #  drop Danish names for 120 industry codes

# Subset key to 120 industry codes (i.e., dropping 146 industry codes)
k120 = k146[k146[("IO120", "Code")].notna()].copy().ffill()  #  fill NaN
k120.index = k120[("IO120", "Code")]  #  set index to IO120 code for merging
k120 = k120.iloc[:, 2:].rename_axis("i")  #  drop IO146 columns and rename index to i

# Fill NaN in key for mapping 146 industry codes → 120 → 56 (GreenREFORM) → 9 (MAKRO)
k146 = k146.copy().ffill()  #  fill NaN values by propagating last valid observation

# Create "Other manufacturing" as default code for the manufacturing sector in MAKRO (9)
kwargs = {"left_index": True, "right_index": True}  #  shared arguments for merge on i
SUman = SU.merge(k120[k120[("MAKRO", "Code")] == "man"][("MAKRO", "Code")], **kwargs)


def map_MEEW_codes(df, man=SUman, t=threshold):
    """
    Map MEEW codes and industries to the input DataFrame based on criteria.

    Args:
        df (pd.DataFrame): Input DataFrame to modify (e.g., k146 or k120).
        man (pd.DataFrame): df indicating which m has largest share of total use.
        t (integer): Threshold for industry's share of total use of m (%).

    Returns:
        df (pd.DataFrame): Modified DataFrame with new MEEW codes and industry names.
    """
    # Create "other" as default code for mapping of 146 industry codes → MEEW sectors
    df[[("MEEW", "Code"), ("MEEW", "Industry")]] = ("prod_oth", "Other production")

    # Apply general criteria for renaming MEEW codes and industries
    for criterion, code, industry in [
        (df[("IO120", "Code")].isin(man.index), "man_oth", "Other manufacturing"),
        (
            df[("GreenREFORM", "Code")] == "35011",
            "energy",
            "Electricity and heating supply and transmission",
        ),
        (df[("IO117", "Code")] == "383900", "swm", "Solid waste management"),
        (df[("GreenREFORM", "Code")] == "41430", "constr", "Construction"),
        (
            df[("GreenREFORM", "Code")].isin(["45000", "46000", "47000"]),
            "sale",
            "Retail and wholesale and repair of motor vehicles etc.",
        ),
        (df[("GreenREFORM", "Code")] == "Off", "pub", "Public services"),
    ]:
        df.loc[criterion, [("MEEW", "Code"), ("MEEW", "Industry")]] = code, industry

        # Rename if m use is largest share of total use of 4 materials and > threshold
        if code == "man_oth":  #  the manufacturing sector (in MAKRO)
            for m, c, i in [
                ("Metal", "man_met", "Manufacture of metals and metal products"),
                ("Paper", "man_pap", "Manufacture of paper and paper products"),
                (
                    "Plastic",
                    "man_rub_pla",
                    "Manufacture of rubber and plastic products",
                ),
                ("Textile", "man_tex", "Manufacture of textiles"),
            ]:  #  loop over 4 tuples of material groups m, codes, and industry names
                man_m = man[man[("VR_in", "Largest")] == m].copy()  #  if largest share
                man_m_t = man_m[man_m[("VR_in", m)] > t].copy()  #  if m use > threshold
                criterion_m_t = df[("IO120", "Code")].isin(man_m_t.index)
                df.loc[criterion_m_t, [("MEEW", "Code"), ("MEEW", "Industry")]] = (c, i)

    return df


# Call the function to add MEEW codes and industries to the key (k146/k120 respectively)
k146, k120 = map_MEEW_codes(k146), map_MEEW_codes(k120)

########################################################################################
#   3 ADD MEEW CODES TO NEW SHEETS IN THE EXISTING "KeyIndustries.xlsx" FILE
########################################################################################
wb = load_workbook(filename=key_i)  #  load wb from existing "KeyIndustries.xlsx" file

# Create new sheets for codes to map industries (146/120 respectively) → 11 MEEW sectors
for k, sheet_name in zip([k146, k120], ["Key_146", "Key_120"]):  #  loop over DataFrames
    df = k.loc[:, k.columns.get_level_values(1) == "Code"]  #  drop "Industry" names
    df.columns = df.columns.droplevel(1)  #  MultiIndex is redundant w/o "Industry" cols
    if sheet_name in wb.sheetnames:
        del wb[sheet_name]  #  delete the sheet if it already exists
    sheet = wb.create_sheet(title=sheet_name)  #  create a new sheet for the key
    for c_idx, col in enumerate(df.columns, start=1):  #  add column names to sheet
        sheet.cell(row=1, column=c_idx, value=col)
    for r_idx, row in enumerate(df.values, start=2):  #  df.values ignores the index
        for c_idx, value in enumerate(row, start=1):  #  add data for each row
            sheet.cell(row=r_idx, column=c_idx, value=value)

wb.save(key_i)  #  save the workbook, overwriting the existing "KeyIndustries.xlsx" file
wb.close()  #  close the workbook

########################################################################################
#  4 USE NEW KEY TO AGGREGATE SUPPLY/USE OF INDUSTRIES BY MEEW SECTORS
########################################################################################
# Merge supply & use for 120 industry codes → MEEW sectors
SU120 = SU.merge(k120[["IO120", "MEEW"]], **kwargs)
VRin = SU120[["VR_in", "MEEW"]].copy()  #  supply/use of virgin and recycled materials
len(VRin.loc[VRin[("MEEW", "Code")] == "man_oth"])

# Inspect final mapping of production sectors in MEEW model
for code, industry in prod_sectors.items():
    print(f"\n{industry} ('{code}'):\n")
    SU120.loc[SU120[("MEEW", "Code")] == code]

# Aggregate supply & use by production sectors (and replace zeros with None)
df_sectors = pd.DataFrame(prod_sectors.values(), index=prod_sectors.keys())  #  new df
df_sectors.columns = pd.MultiIndex.from_tuples([("MEEW", "Sector")])  #  set MultiIndex
agg = (
    df_sectors.merge(
        SU120.loc[:, ["VR_out", "W_out", "VR_in", "MEEW"]]
        .groupby(("MEEW", "Code"))
        .sum(),
        **kwargs,
    )
    .iloc[:, :-2]
    .replace(0, None)
)

########################################################################################
#   5 CREATE "Identification.xlsm" FILE BASED ON THE TEMPLATE AND THE "SU120" DF
########################################################################################
# Create sector identification file based on the template, replacing any existing file
shutil.copyfile(template, ident)  #  copy template and overwrite identification file
wb = load_workbook(filename=ident, keep_vba=True)  #  load with macros

# Note the threshold and number of production sectors in the existing sheet "ReadMe"
readme_sheet = wb["ReadMe"]
readme_sheet["B1"] = threshold
readme_sheet["B3"] = len(prod_sectors)

# Create sheet for supply & use for all industries
sheet_all = wb.create_sheet(title="All")  #  create a new sheet for all industries
for c_idx, col in enumerate(SU120.columns, start=2):  #  add column names to sheet_all
    sheet_all.cell(row=1, column=c_idx, value=col[0])  #  add first level of MultiIndex
    sheet_all.cell(row=2, column=c_idx, value=col[1])  #  add second level of MultiIndex
for r_idx, row in enumerate(SU120.itertuples(), start=3):  #  add data rows
    for c_idx, value in enumerate(row, start=1):
        sheet_all.cell(row=r_idx, column=c_idx, value=value)

# Create sheet for aggregate supply & use by sectors
sheet_agg = wb.create_sheet(title="Aggregated")  #  new sheet for all sectors
for c_idx, col in enumerate(agg.columns, start=2):  #  add column names to sheet_agg
    sheet_agg.cell(row=1, column=c_idx, value=col[0])  #  add first level of MultiIndex
    sheet_agg.cell(row=2, column=c_idx, value=col[1])  #  add second level of MultiIndex
for r_idx, row in enumerate(agg.itertuples(), start=3):  #  add data rows
    for c_idx, value in enumerate(row, start=1):
        sheet_agg.cell(row=r_idx, column=c_idx, value=value)

# Create a separate sheet for each MEEW sector
for code, industry in prod_sectors.items():  #  loop over MEEW sectors
    df = SU120.loc[SU120[("MEEW", "Code")] == code].copy()  #  subset by MEEW code

    # Add a new row "Σ" containing the sum of each column (and replace zeros with None)
    df.loc["Σ", :] = df.apply(
        lambda col: (
            pd.to_numeric(col, errors="coerce").sum()
            if col.name[1] in material_groups.keys()
            else ""
        )
    ).replace(0, None)

    sheet = wb.create_sheet(title=code)  #  create a new sheet for the MEEW sector
    for c_idx, col in enumerate(df.columns, start=2):  #  add column names to sheet
        sheet.cell(row=1, column=c_idx, value=col[0])  #  add first level of MultiIndex
        sheet.cell(row=2, column=c_idx, value=col[1])  #  add second level of MultiIndex
    for r_idx, row in enumerate(df.itertuples(), start=3):  #  add data rows
        for c_idx, value in enumerate(row, start=1):
            sheet.cell(row=r_idx, column=c_idx, value=value)

# Save and close the sector identification file after the loop
wb.save(ident)  #  save the workbook
wb.close()  #  close the workbook

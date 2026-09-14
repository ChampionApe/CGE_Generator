"""
Overview.py analyzes material supply/use of four different sources (raw materials, semi-finished products, recycled materials, and waste) by industry, private consumption, and foreign trade.

Functions:
- MFA: Performs material flow analysis for different material groups, separating by source categories.

Output:
- Overview.xlsm: Shows material supply/use of four different sources (raw materials, semi-finished products, recycled materials, and waste) by industry, private consumption, and foreign trade.

Prerequisites:
- Overview_template.xlsm: Template for Overview.xlsm, containing a ReadMe sheet and macro for formatting.
- KeySources.xlsx: Statistics Denmark's classification of HS commodities as services, raw materials, semi-finished, or final products.
- PSUTs20.xlsm: Statistics Denmark's detailed physical supply-use tables for 2020.
"""

########################################################################################
#   0. SETUP                                                                           #
########################################################################################
# Imports
import os
import shutil

import pandas as pd
from openpyxl import load_workbook

# Specify working directory (wd)
os.chdir(r"C:\Users\au687527\GitHub\MaterialFlows\Python")  #  set working directory

# Overview of files (required inputs and created outputs)
key_s = "KeySources.xlsx"  #  key (HS commodity codes → service/raw/semi-finished/final)
PSUTs = "PSUTs20.xlsm"  #  physical supply-use tables (currently 2020)
overview = "Overview.xlsm"  #  overview (will be replaced if it exists)
template = "Overview_template.xlsm"  #  existing template (with ReadMe & macro)

# Classification (services, raw materials, semi-finished products, or final products)
VT = pd.read_excel(key_s, index_col=0, header=[0, 1, 2])  #  match PSUTs' 3-level header

# Threshold for overview (disregard use/supply of virgin/waste origin ≤ threshold)
threshold = 0.05

# Dictionary of sheets in PSUT and Overview—excluding material groups w/o virgin or waste
sheets = {
    # "Biological": "Animalsk og vegetabilsk",  #  broad: very heterogeneous
    # "Chemical": "Kemiske",  #  only 1 recycled material, of which 99.9% is imported
    # "Construction": "Bygge- og anlæg",
    # "Electrical": "Elektrisk",  #  no virgin or recycled materials
    # "Energy": "Energi",
    # "Glass": "Glas",  #  no raw materials or semi-finished products
    "Metal": "Jern",
    # "Oil": "Olie",  #  no recycled materials or waste fractions
    # "Other": "Diverse",  #  broad: unrealistic to substitute garbage for gems
    "Paper": "Papir",
    "Plastic": "Plast",
    "Rubber": "Gummi",
    "Textile": "Tekstil",
    # "Wood": "Træ",
    "Virgin by group": "Alle NRNR",
    "Recycled by group": "Affald",
    "Waste by group": "Affald",
    "Packaging by group": "Emballage",
}

# Dictionary of English and Danish names for packaging material groups (column C in PSUT)
material_groups_packaging = {
    # "Glass": "Glas",
    "Metal": "Jern og metal",
    "Paper": "Papir",
    "Plastic": "Plast",
    # "Wood": "Træ",
}

# Dictionary of English and Danish names for material groups (column C in PSUT)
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


########################################################################################
#   1. FUNCTION FOR MATERIAL FLOW ANALYSIS                                             #
########################################################################################
def MFA(PSUTs_path, VT_df, en, da, t=0):
    """Material flow analysis of key industries for use and supply of each material"""
    # Read detailed material flow accounts (physical supply-use tables)
    PSUT = pd.read_excel(
        PSUTs_path,
        index_col=1,
        skiprows=[0, 1, 4, 6, 7],
        header=[0, 1, 2],
        sheet_name=da,
    )

    # Merge physical supply-use table with classification of services and commodities
    c = VT_df[["V_T1", "V"]].merge(PSUT, how="right", left_index=True, right_index=True)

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

    # Classify: Subset as raw materials, semi-finished, virgin V, recycled R, and waste W
    RAW = c[c.loc[:, c.columns.get_level_values(0) == "V"].eq("RAWPROD").any(axis=1)]
    SEMI = c[
        (c.loc[:, c.columns.get_level_values(0) == "V"].eq("SEMIPROD").any(axis=1))
        & ~(c.index.str.startswith("V710600", na=False))  #  silver
        & ~(c.index.str.startswith("V710800", na=False))  #  gold
        & ~(c.index.str.startswith("V711000", na=False))  #  platinum
    ].copy()
    V = pd.concat([RAW, SEMI])
    # Recycled materials R except scrap of noble metals (gold, platinum, silver, mercury)
    R = c[
        (c.index.str.startswith("W", na=False))  #  waste commodities, excluding
        & ~(c.index.str.startswith("W711200", na=False))  #  scrap of noble metals
        & ~(c.index.str.startswith("WAE", na=False))  #  waste fuels for energy recovery
        & ~(c.index.str.startswith("WAI", na=False))  #  W for solid waste management
        & ~(c.index.str.startswith("WAZ", na=False))  #  balance accounts for waste
        # & ~(c.index.str.startswith("WR", na=False))  #  scrapping of capital stock
        & ~(c.index.str.startswith("WU", na=False))  #  emissions
    ].copy()
    W = c[
        c.index.str.startswith("WAI", na=False)  #  W for solid waste management (SWM)
    ].copy()

    # Dictionary of use & supply by industry, households, import/export (and nature)
    dict = {
        "U": [
            "Forbrug i produktionen",
            "Privat forbrug",
            "Eksport",
            "Anvendelse i alt",
            "Residualer til natur",
        ],
        "S": [
            "Tilgang fra brancher",
            "Residualer fra privat forbrug",
            "Import",
            "Tilgang i alt",
        ],
    }

    for key, l in dict.items():
        # Create dictionaries with DataFrames to loop over (and overwrite during loop)
        if en == "Packaging by group":
            cols, M, df = {}, material_groups_packaging, W
        elif en == "Virgin by group":
            cols, M, df = {}, material_groups, V
        elif en == "Recycled by group":
            cols, M, df = {}, material_groups, R
        elif en == "Waste by group":
            cols, M, df = {}, material_groups, W
        else:
            cols = {
                "Raw materials": [RAW],
                "Semi-finished": [SEMI],
                "Recycled": [R],
                "Waste": [W],
            }

        # Create df for overview of use/supply for domestic industries and import/export
        if en in (
            "Packaging by group",
            "Virgin by group",
            "Recycled by group",
            "Waste by group",
        ):
            for English, Danish in M.items():
                b = df[df.iloc[:, 3].eq(Danish)]
                domestic = b.loc[:, b.columns.get_level_values(0) == l[0]].sum()
                household = pd.Series(
                    [b.loc[:, b.columns.get_level_values(0) == l[1]].sum().sum()],
                    index=pd.MultiIndex.from_tuples([(l[1], "", "")]),
                )
                foreign = b.loc[:, b.columns.get_level_values(0) == l[2]].sum()
                total = b.loc[:, b.columns.get_level_values(0) == l[3]].sum()
                if key == "U":
                    nature = b.loc[:, b.columns.get_level_values(0) == l[4]].sum()
                    cols[English] = pd.concat(
                        [domestic, household, nature[:1], foreign[:1], total], axis=0
                    )
                else:
                    cols[English] = pd.concat(
                        [domestic, household, foreign[:1], total], axis=0
                    )
            q = pd.concat(cols, axis=1)
        else:
            for a, b in cols.items():
                domestic = b[0].loc[:, b[0].columns.get_level_values(0) == l[0]].sum()
                household = pd.Series(
                    [b[0].loc[:, b[0].columns.get_level_values(0) == l[1]].sum().sum()],
                    index=pd.MultiIndex.from_tuples([(l[1], "", "")]),
                )
                foreign = b[0].loc[:, b[0].columns.get_level_values(0) == l[2]].sum()
                total = b[0].loc[:, b[0].columns.get_level_values(0) == l[3]].sum()
                if key == "U":
                    nature = b[0].loc[:, b[0].columns.get_level_values(0) == l[4]].sum()
                    cols[a] = pd.concat(
                        [domestic, household, nature[:1], foreign[:1], total], axis=0
                    )
                else:
                    cols[a] = pd.concat(
                        [domestic, household, foreign[:1], total], axis=0
                    )
            q = pd.concat(cols, axis=1)

        # Convert from tons to share of total use/supply of the material group
        dict[key] = q.assign(Total=q.sum(axis=1))  #  by industry
        all = dict[key].iloc[-1, -1]  #  total use/supply of all sources
        dict[key] = 100 * dict[key].div(all)  #  dict of total use/supply

    # industries > threshold of total industrial use/supply of each source
    use = dict["U"][(dict["U"].div(dict["U"].iloc[0]) > t).any(axis=1)]
    supply = dict["S"][(dict["S"].div(dict["S"].iloc[0]) > t).any(axis=1)]

    # Create empty rows to clearly separate use and supply in the overview
    row1 = pd.DataFrame([[""] * use.shape[1]], columns=use.columns)
    row2, row3, n = row1.copy(), row1.copy(), use.index.names
    row1.index = pd.MultiIndex.from_tuples([(str(en) + " use", "", "")], names=n)
    row2.index = pd.MultiIndex.from_tuples([("", "", "")], names=n)
    row3.index = pd.MultiIndex.from_tuples([(str(en) + " supply", "", "")], names=n)

    # Set up DataFrame for overview of the material group
    df2 = pd.concat([row1, use, row2, row3, supply], axis=0).replace(0, None)

    # Create a new sheet in the Excel workbook for the material group
    sheet = wb.create_sheet(title=en)

    # Write column headers starting in the fourth column
    for col_idx, col_name in enumerate(df2.columns, start=4):
        sheet.cell(row=1, column=col_idx, value=col_name)

    # Write the DataFrame data
    for row_idx, (index, row) in enumerate(df2.iterrows(), start=2):
        # Write MultiIndex values across the first three columns
        for idx_col, idx_val in enumerate(index, start=1):
            sheet.cell(row=row_idx, column=idx_col, value=idx_val)

        # Write row values starting in the fourth column
        for col_idx, value in enumerate(row, start=4):
            sheet.cell(row=row_idx, column=col_idx, value=value)

    print(f"{en} added to overview.\n")


########################################################################################
#   2. LOOP OVER MATERIAL GROUPS AND UPDATE THE OVERVIEW BY SOURCE                     # ########################################################################################
# Create and open a new overview based on the template, replacing any existing file
shutil.copyfile(template, overview)  #  copy and overwrite the Excel file
wb = load_workbook(filename=overview, keep_vba=True)  #  load workbook but keep macros

# Note the threshold in the existing sheet "ReadMe"
readme_sheet = wb["ReadMe"]
readme_sheet["B1"] = threshold

# Loop over tuples of material groups—material flow analysis for each group in PSUT file
for en, da in sheets.items():
    MFA(PSUTs, VT, en, da, threshold)  #  call the MFA function

# Save and close the Excel file after the loop
wb.save(overview)  #  save the workbook
wb.close()  #  close the workbook

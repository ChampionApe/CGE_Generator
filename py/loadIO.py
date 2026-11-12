from auxfuncs import *
from pyDatabases import pdSum
from pyDatabases.gpyDB import DbFromExcel

def repeatIndex(s, i1 = 'n', i2 = 's'):
    return stdSort(s.reset_index().assign(**{i2: lambda x: x[i1]}).set_index(s.index.names+[i2]).iloc[:,0])

def concatVar(dbs, var, t = 't'):
	return stdSort(pd.concat([db_i(var).rename(i) for i, db_i in dbs.items()], axis =1).fillna(0).rename_axis(columns = t).stack()).rename(var)

##################################################################
############# ------------	1. DURABLES ------------ #############
##################################################################

def addDurablesToDb(db, dur, t):
	""" Add data on durables to IO database"""
	[db.__setitem__(k, dur[k].xs(str(t),level='t')) for k in dur]

def getDurables(file, sheet, namesToInv, namesInvVariables, ilocs = None, **kwargs):
	""" High-level function going through the relevant durable methods"""
	df = durablesReadData(file, sheet) # read in data
	df = durablesAddIndices(df, namesToInv, namesInvVariables) # add relevant indices 
	return durablesCreateData(df, **kwargs) # return as dict of variables

def dfIlocs(x, ilocs):
	return x.iloc[ilocs[0]:ilocs[1],ilocs[2]:ilocs[3]]

def durablesReadData(file, sheet, ilocs = None):
	if ilocs is None:
		ilocs = [None, None, 1, None]
	return dfIlocs(pd.DataFrame(DbFromExcel.simpleLoad(file)[sheet].values), ilocs)

def durablesAddIndices(df, namesToInv, namesInvVariables):
	""" This takes the data from DST table and returns a dataframe with full indices.
		It includes a couple of hardcoded steps, e.g. that DST uses '..' syntax for missing values. """
	# 1. Add "dense" variable names to the first index
	variableRows = df[1].dropna()
	for i in range(len(variableRows)):
		if i < len(variableRows)-1:
			df.iloc[variableRows.index[i]:variableRows.index[i+1], 0] = namesInvVariables[variableRows.iloc[i]]
		else:
			df.iloc[variableRows.index[i]:, 0] = namesInvVariables[variableRows.iloc[i]]
	# 2. Add "dense" investment good type to the second index
	catRows = df[2].dropna()
	for i in range(len(catRows)):
		if i < len(catRows)-1:
			df.iloc[catRows.index[i]:catRows.index[i+1],1] = namesToInv[catRows.iloc[i]]
		else:
			df.iloc[catRows.index[i]:, 1] = namesToInv[catRows.iloc[i]]
	# 3. Add sector index
	branchIndex = df[3].dropna().str.split(' ').str[0]
	df.iloc[branchIndex.index[0]:branchIndex.index[-1]+1,2] = branchIndex
	df_ = df.dropna().set_index([1,2,3])
	df_.columns = pd.Index(df.iloc[2, df_.columns[0]-1:df_.columns[-1]], name = 't')
	df_k = df_.rename_axis(['var','n','s'],axis=0)
	return df_k.replace("..", 0)

def durablesCreateData(df, deprName = 'Depr1', durName = 'K', invName = 'I'):
	""" Adjust durables data for missing values issue: For the years 1990-1992
		investments are not identified on sufficiently detailed level. Instead,
		we use 'Depr1' to identify δK and back out the investment level from 
		the law of motion. """
	s = df.stack()
	vD_dur = s.xs(durName).rename('vD_dur')
	vD_depr= s.xs(deprName).rename('vD_depr')
	I_imputed = s.xs('Kp1')-vD_dur+vD_depr
	vD_inv = adj.rc_pd(I_imputed, pd.Index(['1990','1991','1992'], name = 't')).combine_first(s.xs(invName))
	return {'vD_dur': vD_dur, 'vD_depr': vD_depr, 'vD_inv': vD_inv}


###################################################################
############# ------------	2. Emissions ------------ #############
###################################################################

def addLevelToMultiIndex(symbol, level, values):
	return symbol.set_axis(symbol.reset_index().assign(**{level:values}).set_index([level]+symbol.index.names).index)

def addEmissionsToDb(db, emissions, t):
	""" Add data on emissions to main IO database """
	db['qCO2'] = emissions['qCO2'].xs(str(t),level='t')
	if str(t) in emissions['τ'].index.levels[1]:
		db.aom(addLevelToMultiIndex(emissions['τ'].xs(str(t),level='t'), 'taxTypes','Emissions').rename('vTax'))

def emissionsReadData(file,scaleTaxes = 1000):
	""" Measure CO2 emissions in mio. tonnes, taxes in 1000 DKK"""
	rawData = DbFromExcel.simpleLoad(file)
	DRIVHUS = pd.DataFrame(rawData['DRIVHUS'].values)
	MRS1 = pd.DataFrame(rawData['MRS1'].values)
	MRO2 = pd.DataFrame(rawData['MRO2'].values)
	return {'qCO2': pd.DataFrame(DRIVHUS.iloc[1:,2:].values, columns = pd.Index(DRIVHUS.iloc[0,2:], name = 't'),
															index = pd.Index(DRIVHUS.iloc[1:,1], name = 's').str.split(' ').str[0]).dropna().stack()/1000,
			'τ': pd.DataFrame(MRS1.iloc[1:,2:].values,	columns = pd.Index(MRS1.iloc[0,2:], name = 't'),
															index 	= pd.Index(MRS1.iloc[1:,1], name = 's').str.split(' ').str[0]).dropna().stack()*scaleTaxes,
			'totalEmissions': pd.Series(MRO2.iloc[2,2:].values/1000, index = pd.Index(MRO2.iloc[0,2:], name = 't'))}


###########################################################################
############# ------------	3. Create model data ------------ #############
###########################################################################

def model_vS(db):
	vS = repeatIndex(pdSum(adj.rc_pd(db('vD'), ('or', [db('n_p'), db('inv_p')])), 's'))
	laborSupply = stdSort(adjMultiIndex.bc(pdSum(adj.rc_pd(db('vD'), pd.Index(['L'], name = 'n')), 's'), db('s_HH')))
	vS = laborSupply.combine_first(vS)
	db.aom(vS, name = 'vS') # add to database

def model_p(db):
	domesticPrices = pd.Series(1, index = db('vS').index.droplevel('s').unique(), name = 'p')
	foreignPrices = pd.Series(1, index = pyDatabases.cartesianProductIndex([db('vD').index.levels[0], db('n_F')]) if 't' in db['vD'].domains else db('n_F'), name = 'p')
	# foreignPrices =  pd.Series(1, index = adj.rc_pd(db('vD'), db['n_F']).droplevel('s').index.unique(), name = 'p')
	# foreignPrices  = pd.Series(1, index = db('n_F'), name = 'p')
	db.aom(domesticPrices.combine_first(foreignPrices), name = 'p')

def model_durables(db, R, π):
	staticUserCost = stdSort(adjMultiIndex.applyMult(db('p').rename_axis(index = {'n':'nn'}), db('dur2inv')).dropna().droplevel('nn') * (R/(1+π)+db('rDepr')-1))
	db.aom(adj.rc_pd(db('vD'), db('dur_p')), name = 'qD')
	# db.aom(adj.rc_pd(db('vD'), db('dur_p'))/staticUserCost, name = 'qD')
	db.aom(staticUserCost, name = 'pD_dur')

def model_quantNonDurables(db):
	db.aom(stdSort(adj.rc_pd(db('vD'), ('not', db('dur_p')))/db('p')), name = 'qD')
	db.aom(stdSort(db('vS') / db('p')).dropna(), name = 'qS')


#####################################################################################
############# ------------	4. Statbank (API) versions of 1-2 ------------ #############
#####################################################################################
# The functions below read the same DST tables as getDurables / emissionsReadData, but from snapshots downloaded
# with the Statbank API (see statbank.py and projects/IOdata/fetchDST.py) instead of manual Excel exports.
# They return exactly the same objects, so they can be used as drop-in replacements.
import re, statbank

_io69FinalUses = ['ACPT','ANPISH','ACOMI','ACONMI','ACOKOL','ABI5110','ABI5121','ABI5122','ABI5131','ABI5134','ABI5150','ABI5170','AL5200','AV5300','AE6000']
statbankQueries = {
	'NABK69':  {'BEHOLD': ['LSN','P51G','P51C','K3','K7','LEN'], 'AKTIV': ['N111','N1121','N1122_3','N1131','N11P','N115','N117'],
				'BRANCHE': '*', 'PRISENHED': ['V'], 'Tid': lambda t: int(t) >= 1990},
	'DRIVHUS': {'BRANCHE': '*', 'EMTYPE8': ['GHGEXBIO','CO2UBIO'], 'Tid': '*'},
	'MRS1':    {'BRANCHE': '*', 'SKATTEART': '*', 'Tid': '*'},
	'MRO2':    {'OVERPOST': '*', 'EMTYPE8': ['GHGEXBIO','CO2UBIO'], 'Tid': '*'},
	# 69-industry IO tables (current prices), used for IO69 (see IOfunctions_withoutDurables.readIO69Statbank):
	'NAIO1F':  {'TILGANG1': ['P1_BP','P7AD2121'], 'TILGANG2': lambda c: bool(re.match(r'^T\d{5}$', c)),
				'ANVENDELSE': lambda c: bool(re.match(r'^A\d{5}$', c)) or c in _io69FinalUses, 'PRISENHED': ['V'], 'Tid': lambda t: int(t) >= 1990},
	'NAIO2F':  {'TILGANG1': ['1UNSPI','2UNSPI','3UNSPI','4UNSPI','5UNSPI'],
				'ANVENDELSE': lambda c: bool(re.match(r'^A\d{5}$', c)) or c in _io69FinalUses, 'PRISENHED': ['V'], 'Tid': lambda t: int(t) >= 1990},
	'NAIO3F':  {'TILGANG1': ['D214X31','D211','D29X39','D1','B2A3G'],
				'ANVENDELSE': lambda c: bool(re.match(r'^A\d{5}$', c)) or c in _io69FinalUses, 'PRISENHED': ['V'], 'Tid': lambda t: int(t) >= 1990},
	'NAIO4F':  {'TILGANG1': ['P1','B1G'], 'ANVENDELSE': lambda c: bool(re.match(r'^A\d{5}$', c)), 'PRISENHED': ['V'], 'Tid': lambda t: int(t) >= 1990} # only for checks
}
statbankNABK69Vars = {'LSN': 'K', 'P51C': 'Depr1', 'P51G': 'I', 'K3': 'Depr2', 'K7': 'Depr3', 'LEN': 'Kp1'} # same names as namesInvVariables
statbankNABK69Assets = {'N111': '5110', 'N1121': '5121', 'N1122_3': '5122', 'N1131': '5131', 'N11P': '513x', 'N115': '5150', 'N117': '517x'} # same codes as namesToInv
_s69 = re.compile(r'^V\d{5}$') # Statbank code for the 69-grouping, e.g. 'V01000' -> sector '01000'

def downloadStatbank(folder, tables = None):
	""" Download (new) snapshots of the DST tables used in the IOdata project. Returns {table: csv path}."""
	return {t: statbank.snapshot(t, statbankQueries[t], folder) for t in noneInit(tables, list(statbankQueries))}

def _vintage(vintages, table):
	return None if vintages is None else vintages.get(table)

def _only69(df):
	return df[df['BRANCHE'].str.match(_s69)].assign(s = lambda x: x['BRANCHE'].str[1:])

def _dropEmptyYears(df):
	""" DST lists years that are not yet published with missing values ('..'); remove years where everything is missing """
	return df[df.groupby('Tid')['value'].transform(lambda x: x.notna().any())]

def getDurablesStatbank(folder, vintages = None, **kwargs):
	""" As getDurables, but from a Statbank snapshot of NABK69 (current prices, 69-grouping, mio DKK)."""
	df = _dropEmptyYears(_only69(statbank.load('NABK69', folder, _vintage(vintages, 'NABK69'))))
	df = df[(df['PRISENHED'] == 'V') & df['BEHOLD'].isin(statbankNABK69Vars) & df['AKTIV'].isin(statbankNABK69Assets)]
	s = pd.Series(df['value'].fillna(0).values, # same convention as durablesAddIndices: missing = 0
				  index = pd.MultiIndex.from_arrays([df['BEHOLD'].map(statbankNABK69Vars), df['AKTIV'].map(statbankNABK69Assets), df['s'], df['Tid']],
													names = ['var','n','s','t']))
	return durablesCreateData(s.unstack('t'), **kwargs)

statbankBunkers = {'BUNKSKIB': '50000', 'BUNKFLY': '51000', 'BUNKLAND': '49000'} # MRO2 bunker rows -> the 69-industry that holds them in DRIVHUS

def emissionsReadStatbank(folder, vintages = None, scaleTaxes = 1000, emissionType = 'GHGEXBIO', taxType = '1', totalEmissions = 'TOTLULU',
						  bunkers = None, households = None):
	""" As emissionsReadData, but from Statbank snapshots of DRIVHUS, MRS1, and MRO2. Defaults reproduce the Excel version:
		 - qCO2: GHG emissions excl. CO2 from biomass (DRIVHUS, 'GHGEXBIO') by 69-industry, in mio. tonnes.
		 - τ: energy taxes (MRS1, SKATTEART = '1') by 69-industry, in 1000 DKK (scaleTaxes = 1000 from mio DKK).
		 - totalEmissions: emissions from Danish territory incl. LULUCF (MRO2, 'TOTLULU'), in mio. tonnes.
		Options for a territorial distribution of qCO2 (defaults None reproduce the Excel version, i.e. 'Danish economy' incl. bunkers):
		 - bunkers: dict {MRO2 bunker row: 69-industry}, e.g. statbankBunkers. Subtracts each year's emissions from fuel bought abroad
		   (ships, planes, vehicles; MRO2) from the industry that holds them in DRIVHUS.
		 - households: 69-industry that receives households' direct emissions (DRIVHUS 'MHUSHOLD'), e.g. '68204' (owner-occupied dwellings,
		   as in GreenREFORM). """
	drivhus = _only69(statbank.load('DRIVHUS', folder, _vintage(vintages, 'DRIVHUS')))
	drivhus = drivhus[(drivhus['EMTYPE8'] == emissionType) & drivhus['value'].notna()]
	mrs1 = _only69(statbank.load('MRS1', folder, _vintage(vintages, 'MRS1')))
	mrs1 = mrs1[(mrs1['SKATTEART'] == taxType) & mrs1['value'].notna()]
	mro2 = statbank.load('MRO2', folder, _vintage(vintages, 'MRO2'))
	mro2 = mro2[(mro2['OVERPOST'] == totalEmissions) & (mro2['EMTYPE8'] == emissionType) & mro2['value'].notna()]
	idx = lambda x: pd.MultiIndex.from_arrays([x['s'], x['Tid']], names = ['s','t'])
	qCO2 = pd.Series(drivhus['value'].values, index = idx(drivhus))
	if bunkers or households:
		allDrivhus = statbank.load('DRIVHUS', folder, _vintage(vintages, 'DRIVHUS'))
		allDrivhus = allDrivhus[(allDrivhus['EMTYPE8'] == emissionType) & allDrivhus['value'].notna()]
		allMro2 = statbank.load('MRO2', folder, _vintage(vintages, 'MRO2'))
		allMro2 = allMro2[(allMro2['EMTYPE8'] == emissionType) & allMro2['value'].notna()]
		years = qCO2.index.get_level_values('t').unique()
		adj_ = []
		for row, ind in (bunkers or {}).items():
			b = allMro2[allMro2['OVERPOST'] == row].set_index('Tid')['value'].reindex(years).fillna(0)
			adj_.append(-pd.Series(b.values, index = pd.MultiIndex.from_arrays([[ind]*len(years), years], names = ['s','t'])))
		if households:
			h = allDrivhus[allDrivhus['BRANCHE'] == 'MHUSHOLD'].set_index('Tid')['value'].reindex(years).fillna(0)
			adj_.append(pd.Series(h.values, index = pd.MultiIndex.from_arrays([[households]*len(years), years], names = ['s','t'])))
		qCO2 = pd.concat([qCO2] + adj_).groupby(['s','t']).sum()
		if (qCO2 < -1e-6).any():
			raise ValueError(f"Negative emissions after removing bunkers: {qCO2[qCO2 < -1e-6].to_dict()}")
		qCO2 = qCO2.reindex(pd.MultiIndex.from_arrays([drivhus['s'], drivhus['Tid']], names = ['s','t'])) # keep DRIVHUS order/coverage
	return {'qCO2': qCO2/1000,
			'τ': pd.Series(mrs1['value'].values*scaleTaxes, index = idx(mrs1)),
			'totalEmissions': pd.Series(mro2['value'].values/1000, index = pd.Index(mro2['Tid'], name = 't'))}


######################################################################################################
############# ------------	5. Emissions by GreenREFORM industry (DST delivery) ------------ #############
######################################################################################################
# Reads DST's "Emissioner (zip)" delivery from the GreenREFORM page (download with projects/IOdata/fetchGR.py).
# This is the observed alternative to the GreenREFORM simulation 'emissions_GSR_ag.gdx': it gives emissions on the
# 148 GreenREFORM industries, which are then mapped to model sectors with the same s146tosGR mapping as the IO data.
# Files used:
#	Brancheemission_<gas><year>.xlsx: rows = GR industries (Trans '2000') and household uses (Trans '3110'), columns = the fuel
#									  causing the emission (col01..col50) and non-energy emissions (_TEMA). CO2 in 1000 tonnes, others in tonnes.
#	TotalEmissionerNY.xlsx:			  totals by gas, year, and industry (used for F-gases, which are in tonnes CO2e and have no matrices).
import glob, os

grEmissionsBunkerCols = ['col14', 'col17', 'col19'] # Jetpetroleum_bunkring, Diesel_bunkring, Fuelolie_bunkring: fuel bought abroad (international bunkers)
GWP_AR5 = {'CO2ubio': 1, 'CH4': 28, 'N2O': 265} # GWP100 from IPCC AR5 (used in the Danish UNFCCC reporting); per tonne of gas
_grEmissionUnits = {'CO2ubio': 1, 'CH4': 1/1000, 'N2O': 1/1000} # to 1000 tonnes

def _readGRmatrix(file, territorial, households):
	m = pd.read_excel(file, dtype = {'Trans': str, 'GR_branche': str})
	cols = [c for c in m.columns if c.startswith('col') or c == '_TEMA']
	if territorial:
		cols = [c for c in cols if c not in grEmissionsBunkerCols]
	isIndustry = m['Trans'] == '2000'
	if households is None:
		m, isIndustry = m[isIndustry], isIndustry[isIndustry]
	s = m['GR_branche'].where(isIndustry, households)
	return m[cols].sum(axis = 1).groupby(s.values).sum().rename_axis('s')

def emissionsGR(folder, years = None, gases = ('CO2ubio','CH4','N2O'), fgases = ('HFC','PFC','SF6'), gwp = None,
				territorial = True, households = '680024', industries = None):
	""" GHG emissions in 1000 tonnes CO2e by year and GreenREFORM industry: pd.Series with index (t [int], s [str]).
		 - territorial = True removes emissions from fuel bought abroad (bunker columns), which approximates the territorial
		   (UNFCCC) definition that the GreenREFORM simulation uses. False keeps the 'Danish economy' definition (as DRIVHUS).
		 - households: industry code that receives households' direct emissions (heating, cars). The default '680024' (owner-occupied
		   dwellings, sGR 68203) follows the GreenREFORM model, where households' direct emissions sit in the dwellings sector.
		   None drops them.
		 - industries: optional list of valid industry codes (e.g. the 148 GR codes from the IO metadata); raises if data has others.
		 - years: list of years to read; default all years in the delivery. """
	gwp = GWP_AR5 if gwp is None else gwp
	files = {(g, int(y)): f for f in glob.glob(os.path.join(folder, 'Brancheemission_*.xlsx'))
			 for g, y in [re.match(r'Brancheemission_(.+?)(\d{4})\.xlsx$', os.path.basename(f)).groups()] if g in gases}
	if not files:
		raise FileNotFoundError(f"No Brancheemission_<gas><year>.xlsx files for {gases} in {folder}")
	years = sorted({y for _, y in files}) if years is None else [int(y) for y in years]
	missing = [(g, y) for g in gases for y in years if (g, y) not in files]
	if missing:
		raise FileNotFoundError(f"Missing emission matrices in {folder}: {missing}")
	parts = [_readGRmatrix(files[(g, y)], territorial, households) * _grEmissionUnits[g] * gwp[g] for y in years for g in gases]
	keys = [y for y in years for g in gases]
	e = pd.concat(parts, keys = keys, names = ['t','s'])
	if fgases:
		tot = pd.read_excel(os.path.join(folder, 'TotalEmissionerNY.xlsx'), dtype = {'GR_branche': str, 'year': str})
		f = tot[tot['pol_abbr'].isin(fgases) & tot['year'].astype(int).isin(years)]
		f = f.assign(s = f['GR_branche'].where(f['GR_branche'] != 'HHHHHH', households), t = f['year'].astype(int)).dropna(subset = ['s'])
		e = pd.concat([e, f.groupby(['t','s'])['TEmissioner'].sum()/1000]) # F-gases are reported in tonnes CO2e
	e = e.groupby(['t','s']).sum().rename('qCO2e')
	if industries is not None:
		unknown = sorted(set(e.index.get_level_values('s')) - set(industries))
		if unknown:
			raise ValueError(f"Emission data has industry codes not in the industry list: {unknown}")
	return e

def emissionsToSectors(e, m):
	""" Map emissions e[t,s] on GR industries to model sectors with a one-to-one mapping m (MultiIndex (s, ss), e.g. s146tosGR).
		Raises if an industry with emissions is not in the mapping. Returns e[t,s] on the mapped sector codes. """
	m = pd.Series(m.get_level_values(1), index = m.get_level_values(0))
	unmapped = sorted(set(e.index.get_level_values('s')) - set(m.index))
	if unmapped:
		raise ValueError(f"Industries with emissions but no sector mapping: {unmapped}")
	return e.rename(index = m.to_dict(), level = 's').groupby(['t','s']).sum()

def emissionWeights(e, m, fallback = None):
	""" Weights w[sAgg,s] that split emissions of an aggregate industry (sAgg, e.g. the 69-grouping) to its sub-industries (s)
		in proportion to e[s] (e.g. DST's emissions on GR industries for the same year and definition).
		m: MultiIndex with levels named 'sAgg' and 's'. Within each sAgg the weights sum to one.
		Aggregates where e sums to zero (or is missing) use the 'fallback' weights (pd.Series on the same index), if given. """
	m = m.reorder_levels(['sAgg','s'])
	e = pd.Series(e.reindex(m.get_level_values('s')).fillna(0).values, index = m)
	tot = e.groupby(level = 'sAgg').transform('sum')
	w = e / tot.where(tot != 0)
	if fallback is not None:
		w = w.fillna(fallback.reorder_levels(['sAgg','s']).reindex(m))
	return w.rename('weights')


###########################################################################################
############# ------------	6. Names that depend on the base year ------------ #############
###########################################################################################
def ioDataVersion(t0, vintage = None):
	""" Inputs and outputs of the IOdata notebooks that depend on the base year t0 and the data vintage (see projects/IOdata/UPDATING_DATA.md).
		vintage 'v2019': the original inputs (146 industries, old national-accounts vintage); only for t0 <= 2019 (keeps the 2019 databases reproducible).
		vintage 'v2026': 148 industries (cement split out), the 2026 Statbank vintage, the GreenREFORM IO batch efterår 2025, and DST's
						 emission accounts on GR industries. Available for 2014-2023 (2014-2018 untested).
		Default: the environment variable IODATA_VINTAGE if set, otherwise 'v2019' for t0 <= 2019 and 'v2026' for t0 >= 2020.
		'tag' is used in database names: IO<tag>_..., i.e. the year, plus 'v26' for t0 <= 2019 on the new vintage (e.g. IO2019v26_WCGE_GRS). """
	vintage = vintage or os.environ.get('IODATA_VINTAGE') or ('v2019' if t0 <= 2019 else 'v2026')
	if vintage == 'v2019':
		if t0 > 2019:
			raise ValueError("vintage 'v2019' only exists for t0 <= 2019")
		return {'vintage': vintage, 'tag': f'{t0}', 'ioFile': f'IO{t0}_v.xlsx', 'mappings': 'GRmappingNew.xlsx', 'IO69': 'IO69',
				'emissionTrends': 'emissionTrends', 'wasteSheet': 's2025', 'emissionSource': 'gdx', 'grEmissions': None, 'grEmissionsYear': None,
				'GR_EOS': 'GR_EOS', 'GR_EOS_CleanDirty': 'GR_EOS_CleanDirty'}
	if vintage != 'v2026':
		raise ValueError(f"Unknown vintage {vintage}")
	grYear = max(t0, 2020) # DST's 2019 emission matrices lack road-freight diesel (see UPDATING_DATA.md §5), so 2019 uses the 2020 industry shares
	return {'vintage': vintage, 'tag': f'{t0}' if t0 >= 2020 else f'{t0}v26', 'ioFile': os.path.join('gr_io_2025', 'matrice format', f'gr_io_{t0}.xlsx'),
			'mappings': 'GR2020_mappings.xlsx', 'IO69': 'IO69_v20260630', 'emissionTrends': 'emissionTrends_v20260630', 'wasteSheet': 's2025_148',
			'emissionSource': 'DST', 'grEmissions': 'Emissioner-(zip)-2019-2022-(februar-2026)' if grYear <= 2022 else 'Emissioner-2023-(oktober-2026)',
			'grEmissionsYear': grYear, 'GR_EOS': 'GR_EOS_s148', 'GR_EOS_CleanDirty': 'GR_EOS_CleanDirty_s148'}

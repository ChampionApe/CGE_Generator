import pyDatabases, pandas as pd, numpy as np
import warnings
from pyDatabases import OrdSet, noneInit, adj, adjMultiIndex
from functools import reduce

_stdOrder = OrdSet(['t','s','ss','n','nn','taxTypes','gc'])
def stdSort(symbol, order = None):
	if isinstance(pyDatabases.getIndex(symbol), pd.MultiIndex):
		return symbol.reorder_levels([x for x in noneInit(order, _stdOrder+OrdSet(pyDatabases.getDomains(symbol))) if x in pyDatabases.getDomains(symbol)])
	else:
		return symbol


def runIRR(Mi, Rep, d0, Δ = 0.05, m = None, c = 0.0, costBase = 'full', book = 'own', on = 'xi', solDict = None, **kwargs):
	""" Internal recycling efficiency ξ rises by Δ (capped at 1) for materials m, at cost share c (0 = costless).
		book = 'own' (default): the cost is deducted from the firm's own result (parameter intRcCostY, value per tonne).
		book = 'waste': the cost is a purchase of the domestic waste service tied to tonnes (parameter intRcCost); this only
		exists for sectors in dWTy, i.e. not in the calibration of December 2026 onwards."""
	di = experimentIRR(Mi, noneInit(solDict, {}), Δ = Δ, m = m, c = c, costBase = costBase, book = book, on = on)
	par = di['cost'].name
	Mi.db.aom(di['shock'], priority = 'second')
	Mi.db.aom(di['cost'], name = par, type = 'par', priority = 'second')
	Mi.db.mergeInternal()
	di['db'] = Mi.solve(state = 'B')
	di = Rep(di['db'], di, d0 = d0)
	Mi.db.aom(adj.rc_pd(d0['db'](di['shock'].name), di['shock']), priority = 'second')
	Mi.db.aom(adj.rc_pd(d0['db'](par), di['cost']), name = par, type = 'par', priority = 'second')
	Mi.db.mergeInternal()
	return di

def experimentIRR(Mi, solDict, Δ = 0.05, m = None, c = 0.0, costBase = 'full', book = 'own', on = 'xi'):
	""" Add experiment with internal rate of recycling (IRR) to solution dictionary.
		Δ is the size of the change (ξ is capped at 1), m is the type of material to apply the change to (m = None uses all).
		Mass-consistent block (Sept 2026): qWS is generated waste W^G, recycled output is κξW^G, so the expected
		effect is Δexp = -Δξ κ W^G. c is the cost of the improvement per additional tonne recovered, as a share of the
		private gain per tonne at baseline prices:
			costBase = 'full':  gain = p_R(m) + pWext(s,m)  (sale of recycled material plus avoided external waste cost);
			                    c = 1 is private break-even.
			costBase = 'price': gain = p_R(m).
		book = 'own':   cost in value, intRcCostY[t,s,m] = c * gain[t,s,m], at each year's baseline prices.
		book = 'waste': cost in units of the tied domestic waste service, intRcCost[s,m] = c * gain[t0,s,m] / p_Waste(s).
		c = 0 is costless.
		on = 'xi':      ξ rises by Δ, capped at 1 (the recovered share κξ then rises by κΔ, which differs across sectors).
		on = 'product': the recovered share of generated waste κξ rises by Δ in every sector with internal recycling of m,
		                capped at κξ = 1. Only the product enters the model, so the shock is implemented through ξ = (κξ)/κ,
		                which may exceed one where κ < κξ0 + Δ (solDict['ξ>1'] lists these; read them as a higher κ)."""
	ξ0 = adj.rc_pd(Mi.db('intRcEff'), m)
	if on == 'xi':
		ξnew = (ξ0+Δ).clip(upper = 1.0).rename('intRcEff')
	elif on == 'product':
		κ = Mi.db('uWS_int').reindex(ξ0.index)
		ξnew = ((κ*ξ0+Δ).clip(upper = 1.0)/κ).rename('intRcEff')
		solDict['ξ>1'] = ξnew[ξnew > 1+1e-12]
	else:
		raise ValueError("on must be 'xi' or 'product'")
	solDict['shock'] = ξnew
	solDict['Δexp'] = -((ξnew-ξ0) * Mi.db('uWS_int') * Mi.db('qWS')).dropna().groupby(['t','m']).sum() # expected decrease in use of virgin materials
	t0 = Mi.db('t0')[0]
	pR = adjMultiIndex.applyMult(adj.rc_pd(Mi.db('p'), Mi.db('nr2m_D').get_level_values('n')), Mi.db('nr2m_D')).dropna().droplevel('n') # recycled price by (t,m)
	if costBase not in ('full', 'price'):
		raise ValueError("costBase must be 'full' or 'price'")
	if book == 'own':
		idx = Mi.db('intRcCostY').index
		gain = pd.Series(pR.reindex(pd.MultiIndex.from_arrays([idx.get_level_values('t'), idx.get_level_values('m')])).values, index = idx)
		if costBase == 'full':
			gain = gain + Mi.db('pWext').reindex(idx).values
		solDict['cost'] = (c * gain).fillna(0).rename('intRcCostY')
	elif book == 'waste':
		idx = Mi.db('intRcCost').index
		pWS = adj.rc_pd(Mi.db('pD'), Mi.db('dWTy')).xs(t0, level = 't').droplevel('n') # price of tied domestic waste service by s
		gain = pd.Series(pR.xs(t0, level = 't').reindex(idx.get_level_values('m')).values, index = idx)
		if costBase == 'full':
			gain = gain + Mi.db('pWext').xs(t0, level = 't').reindex(idx).values
		if c != 0 and pWS.reindex(idx.get_level_values('s')).isna().any():
			raise ValueError("book = 'waste' requires a tied domestic waste service (dWTy) in every sector with internal recycling")
		solDict['cost'] = (c * gain / pWS.reindex(idx.get_level_values('s')).values).fillna(0).rename('intRcCost')
	else:
		raise ValueError("book must be 'own' or 'waste'")
	solDict['c'], solDict['costBase'], solDict['book'] = c, costBase, book
	return solDict

def runRCEff(Mi, Rep, d0, Δα = .1, m = None, solDict = None, **kwargs):
	di = experimentRCEff(Mi, noneInit(solDict, {}), Δα = Δα)
	Mi.db.aom(di['shock'], priority = 'second') 
	Mi.db.mergeInternal()
	di['db'] = Mi.solve(state = 'B')
	di = Rep(di['db'], di, d0 = d0)
	Mi.db.aom(adj.rc_pd(d0['db'](di['shock'].name), di['shock']), priority = 'second')
	return di

def experimentRCEff(Mi, solDict, Δα = 0.1):
	""" Add experiment with increased recycling efficiency. The lower bound on recycling quality is raised by Δα. """
	solDict['shock'] = Mi.db('WTD_alphal')+Δα # parameter shock
	# Local technology functions used to define 'expected' effect of shock:
	def f_intApprox(x, l = 0, u = 1, eps = 0.0001):
		return (l+np.sqrt(np.square(x-l)+eps)+u-np.sqrt(np.square(x-u)+eps))/2
	def f_techGInv(y, l = 0, u = 1, b = 2):
		return ((u-y)/(u-l)).pow(1/b)
	def f_techF(r, l = 0, u = 1, b = 2):
		return l+(u-l)*(1-r.pow(b)/(1+b))
	# Given prices and scale (amount of waste to be treated), how much extra recycling do we get out of this shock?
	l, u, b, eps = Mi.db('WTD_alphal')+Δα, Mi.db('WTD_alphau'), Mi.db('WTD_beta'), Mi.db('WTD_smooth')
	y = f_intApprox(Mi.db('WTD_zetaE'), l = l, u = u, eps = eps) 
	r = f_techGInv(y, l= l, u = u, b = b) # R/R̄
	a = f_techF(r, l = l, u = u, b = b) # A/R
	R = Mi.db('WTD_W') * r # R
	A = (a * R).dropna() # A
	qSR0 = adjMultiIndex.applyMult(Mi.db('qS').xs('Waste',level='s'), Mi.db('nr2m_D')).droplevel('n').dropna() # supply of recycled materials in baseline, mapped to 'm' index
	solDict['Δexp'] = -(A-qSR0).dropna()
	return solDict

def runTaxVirgin(Mi, Rep, d0, Δ = .1, solDict = None, **kwargs):
	di = experimentTaxVirgin(Mi, Rep, noneInit(solDict, {}), Δ=Δ)
	Mi.db.aom(di['shock'], priority = 'second')
	Mi.db.mergeInternal()
	di['db'] = Mi.solve(state = 'B')
	di = Rep(di['db'], di, d0 = d0)
	Mi.db.aom(adj.rc_pd(d0['db'](di['shock'].name), di['shock']), priority = 'second')
	return di

def experimentTaxVirgin(Mi, Rep, solDict, Δ = .1):
	solDict['shock'] = adj.rc_pd(Mi.db('tauD'), Rep.vm)+Δ
	return solDict

_emptyM = lambda: pd.Index([], name = 'm')
def addMandateSymbols(Mi):
	""" Add the symbols of the recycling mandate block to the database (empty sets: the block is inactive). The model text
		is written at each solve, so this switches the block on in a model that was calibrated without it."""
	if 'dMandate' not in Mi.db.symbols:
		Mi.db['dMandate'], Mi.db['dMandateShadow'] = _emptyM(), _emptyM()
		Mi.db['dMandateTau'] = pd.Index([], name = 'n')
		Mi.db.aom(Mi.db('WTD_r').copy().rename('WTD_rTarget'), name = 'WTD_rTarget')
		Mi.db.aom(pd.Series(0.0, index = Mi.db('WTD_r').index, name = 'WTD_shadow'), name = 'WTD_shadow')
		Mi.db.mergeInternal()
	for mod in Mi.m.values(): # groups are cached in the modules (and adjusted after initialization): add the mandate variables to them
		if getattr(mod, 'mandate', False):
			exo, endo = mod.groups[f'{mod.name}_alwaysExo'], mod.groups[f'{mod.name}_alwaysEndo']
			if not any(isinstance(v, tuple) and v[0] == 'WTD_shadow' for v in exo.v):
				exo.v += [('WTD_shadow', ('and', [mod.g('mw_D'), mod.g('txE')])), ('WTD_rTarget', ('and', [mod.g('mw_D'), mod.g('txE')]))]
				endo.v += [('tauS', ('and', [mod.g('sm'), mod.g('dMandateTau'), mod.g('txE')])), ('WTD_shadow', ('and', [mod.g('dMandateShadow'), mod.g('txE')]))]
				[grp() for k, grp in mod.groups.items() if k in (exo.name, endo.name)]
				[grp() for k, grp in mod.groups.items() if k not in (exo.name, endo.name)]

def _clearEmptySets(Mi, names = ('dMandate', 'dMandateTau', 'dMandateShadow')):
	""" An empty set is not written over a non-empty one when the database is merged: clear the records explicitly. """
	for k in names:
		if len(Mi.db(k)) == 0:
			try:
				Mi.db.database.get_symbol(k).clear()
			except Exception:
				pass

def _warmStart(Mi, db):
	""" Use the levels of the variables in db as starting values. """
	for k in db.symbols:
		if k in Mi.db.symbols and db[k].type == 'var' and k not in ('WTD_rTarget',):
			Mi.db.aom(db(k), name = k, priority = 'second')

def runRCMandate(Mi, Rep, d0, targetRate = .31, m = None, instrument = 'subsidy', init = None, solDict = None, nSteps = 4, **kwargs):
	""" Recycling mandate (see _runRCMandate). If the model does not solve from the starting values, the target is
		approached in nSteps equal steps from the baseline rate, each step starting from the previous solution."""
	try:
		return _runRCMandate(Mi, Rep, d0, targetRate = targetRate, m = m, instrument = instrument, init = init, solDict = solDict)
	except Exception:
		if init is not None or not nSteps:
			raise
	r0 = float(adj.rc_pd(d0['db']('WTD_r'), noneInit(m, Mi.db('m'))).mean())
	for i in range(1, nSteps+1):
		di = _runRCMandate(Mi, Rep, d0, targetRate = r0+(targetRate-r0)*i/nSteps, m = m, instrument = instrument, init = init, solDict = None if i < nSteps else solDict)
		init = di['db']
	return di

def _runRCMandate(Mi, Rep, d0, targetRate = .31, m = None, instrument = 'subsidy', init = None, solDict = None, **kwargs):
	""" Recycling mandate: the treatment firm's recycling rate out of recyclable waste, WTD_r, equals targetRate for
		materials m in all years.
		instrument = 'subsidy': a subsidy on the treatment firm's supply of the recycled material (tauS < 0) adjusts
		                        endogenously so that the target is met; the public budget pays.
		instrument = 'shadow':  no subsidy. The firm is required to recycle, WTD_shadow is the shadow value per unit of
		                        recycled output, and the extra cost passes into the treatment fee.
		init: a solution database used as starting values (e.g. the solution for a lower target).
		solDict['instr'] holds the solved subsidy rate or shadow value; baseline values are restored afterwards."""
	addMandateSymbols(Mi)
	di = noneInit(solDict, {})
	mi = noneInit(m, Mi.db('m'))
	ni = adjMultiIndex.applyMult(mi, Mi.db('nr2m_D')).droplevel('m') if isinstance(adjMultiIndex.applyMult(mi, Mi.db('nr2m_D')), pd.MultiIndex) else adjMultiIndex.applyMult(mi, Mi.db('nr2m_D'))
	R̄ = adj.rc_pd((Mi.db('WTD_W')*(1-Mi.db('WTD_dmin'))).dropna(), mi)
	di['Δexp'] = (R̄ * adj.rc_pd(Mi.db('WTD_r'), mi)).dropna() - R̄ * targetRate
	di['shock'] = pd.Series(targetRate, index = adj.rc_pd(Mi.db('WTD_rTarget'), mi).index, name = 'WTD_rTarget')
	di['targetRate'], di['instrument'] = targetRate, instrument
	if init is not None:
		_warmStart(Mi, init)
	Mi.db.aom(di['shock'], priority = 'second')
	Mi.db['dMandate'] = mi
	if instrument == 'subsidy':
		Mi.db['dMandateTau'] = pd.Index(ni.get_level_values('n') if isinstance(ni, pd.MultiIndex) else ni, name = 'n').unique()
	elif instrument == 'shadow':
		Mi.db['dMandateShadow'] = mi
	else:
		raise ValueError("instrument must be 'subsidy' or 'shadow'")
	Mi.db.mergeInternal(); _clearEmptySets(Mi)
	try:
		di['db'] = Mi.solve(state = 'B')
		di['instr'] = adj.rc_pd(di['db']('tauS'), Mi.db('dMandateTau')) if instrument == 'subsidy' else adj.rc_pd(di['db']('WTD_shadow'), mi)
		di['r'] = adj.rc_pd(di['db']('WTD_r'), mi)
		di = Rep(di['db'], di, d0 = d0)
	finally:
		Mi.db['dMandate'], Mi.db['dMandateShadow'] = _emptyM(), _emptyM()
		Mi.db['dMandateTau'] = pd.Index([], name = 'n')
		_warmStart(Mi, d0['db'])
		Mi.db.aom(d0['db']('WTD_r').copy().rename('WTD_rTarget'), name = 'WTD_rTarget', priority = 'second')
		Mi.db.mergeInternal(); _clearEmptySets(Mi)
	return di

def runRCMandateSubsidyPE(Mi, Rep, d0, targetRate = .5, solDict = None, m = None, sIdx = None, **kwargs):
	di = experimentRCMandateSubsidyPE(Mi, noneInit(solDict, {}), targetRate=targetRate, m = m, sIdx = sIdx)
	Mi.db.aom(di['shock'], priority = 'second')
	Mi.db.mergeInternal()
	di['db'] = Mi.solve(state = 'B')
	di = Rep(di['db'], di, d0 = d0)
	Mi.db.aom(adj.rc_pd(d0['db'](di['shock'].name), di['shock']), priority = 'second')
	return di

def experimentRCMandateSubsidyPE(Mi, solDict, targetRate = .5, m = None, sIdx = None):
	mi = noneInit(m, Mi.db('m')) # relevant materials to target
	sIdx = noneInit(sIdx, pd.Index(['Waste'],name='s')) # relevant industry
	ni = adjMultiIndex.applyMult(mi, Mi.db('nr2m_D')) # map to relevant n index 
	R̄ = adj.rc_pd((Mi.db('WTD_W')*(1-Mi.db('WTD_dmin'))).dropna(), mi) 
	Rtarget = R̄ * targetRate
	solDict['Δexp'] = (R̄ * adj.rc_pd(Mi.db('WTD_r'), mi)).dropna()-Rtarget
	# Compute subsidy that results in this with partial equilibrium assumptions:
	pzw = adj.rc_pd(Mi.db('pD'), Mi.get('n_ZW',m='W')).droplevel(('s','n'))
	pmr = adj.rc_pd(Mi.db('p'), ni)
	pwe = adj.rc_pd(Mi.db('pS'), Mi.db('n_wasteE')).droplevel(('s','n'))
	Δγ  = adj.rc_pd(Mi.db('WTD_gr'), mi)-adj.rc_pd(Mi.db('WTD_ge'), mi)
	ζtarget = adj.rc_pd(Mi.db('WTD_alphau') - (Mi.db('WTD_alphau')-Mi.db('WTD_alphal'))*(targetRate**(Mi.db('WTD_beta'))), mi).dropna()
	τ = adjMultiIndex.bc(adj.rc_pd(1/(1+Mi.db('markup')), sIdx), mi)-(pzw*Δγ+adj.rc_pd(Mi.db('WTD_gwe'), mi) * adjMultiIndex.bc(pwe, mi))/(pmr*ζtarget)
	τ = stdSort(τ.dropna()).droplevel('m').rename('tauS')
	solDict['shock'] = τ
	return solDict

def runTaxWasteGen(Mi, Rep, d0, Δ = .1, solDict = None, **kwargs):
	di = experimentTaxWasteGen(Mi, noneInit(solDict, {}), Δ=Δ)
	Mi.db.aom(di['shock'], priority = 'second')
	Mi.db.mergeInternal()
	di['db'] = Mi.solve(state = 'B')
	di = Rep(di['db'], di, d0 = d0)
	Mi.db.aom(adj.rc_pd(d0['db'](di['shock'].name), di['shock']), priority = 'second')
	return di

def experimentTaxWasteGen(Mi, solDict, Δ = .1):
	uWS_adValorem = (Mi.db('uWS').groupby(['t','s','n']).sum() / Mi.db('p')).dropna() # unit tax per ton of waste across m types
	solDict['shock'] = Mi.db('tauD').add(uWS_adValorem * Δ, fill_value = 0).rename('tauD') # add on top of existing taxes
	return solDict

def runSubsidyRecycledInputs(Mi, Rep, d0, Δ = .1, solDict = None, **kwargs):
	di = experimentSubsidyRecycledInputs(Mi, Rep, noneInit(solDict, {}), Δ=Δ)
	Mi.db.aom(di['shock'], priority = 'second')
	Mi.db.mergeInternal()
	di['db'] = Mi.solve(state = 'B')
	di = Rep(di['db'], di, d0 = d0)
	Mi.db.aom(adj.rc_pd(d0['db'](di['shock'].name), di['shock']), priority = 'second')
	return di

def experimentSubsidyRecycledInputs(Mi, Rep, solDict, Δ = .1):
	solDict['shock'] = adj.rc_pd(Mi.db('tauD'), Rep.rm)-Δ
	return solDict
import pyDatabases, pandas as pd, numpy as np
import warnings
from pyDatabases import OrdSet, noneInit, adj, adjMultiIndex
from functools import reduce

class Standard:
	def __init__(self, db, vm = None, rm = None, si = None, cpi = None, benchmark = 'value'):
		self.db = db
		self.benchmark = benchmark # 'value': mechanical effect at the calibrated MRTS p_R/p_V (main); 'mass': one-for-one displacement
		self._pRatio = None
		self.vm = noneInit(vm, adj.rc_pd(self.db('n2m2k2o'), pd.Index(['V'], name = 'k')).get_level_values('n'))
		self.rm = noneInit(rm, adj.rc_pd(self.db('n2m2k2o'), pd.Index(['R'], name = 'k')).get_level_values('n')) # recycled materials
		self.si = noneInit(si, self.db('s').difference(self.db('s_f')))
		self.n2m = self.db('n2m2k2o').droplevel(['k','o'])
		self.cpi = noneInit(cpi, ('HH','C')) # consumer price index element in price vector

	def __call__(self, dbi, solDict, d0 = None, Δexp = None, **kwargs):
		solDict.update({k:getattr(self,f'get{k}')(dbi, **kwargs) for k in self.listOfSymbols})
		solDict.update({k:getattr(self,f'get{k}')(solDict) for k in ('QvTot','QrTot','QtTot')})
		solDict.update({k:getattr(self,f'get{k}')(solDict) for k in ('CircularRate','CircularRateTot')})
		if d0 is not None:
			if 'Δexp' not in solDict:
				solDict['Δexp'] = noneInit(Δexp, pd.Series(1, index = self.db('t'))) # if the shock does not have an expected effect --> insert 1 to avoid errors in reporting functions
			solDict['Δexp_mass']  = solDict.get('Δexp_mass', solDict['Δexp']) # as supplied by the experiment: one-for-one displacement, in mass units
			solDict['Δexp_value'] = self.valueBenchmark(solDict['Δexp_mass']) # displacement at the calibrated marginal rate of technical substitution
			solDict['Δexp'] = solDict['Δexp_value'] if self.benchmark == 'value' else solDict['Δexp_mass']
			solDict.update({k: getattr(self,f'get{k}')(solDict, d0) for k in ('Rbv','Rbr','Rbt','RbvTot','RbrTot','RbtTot','ΔQv', 'ΔQr', 'ΔQv_Qv','ΔQr_Qr','ΔQt_Qt','ΔQvTot_QvTot','ΔQrTot_QrTot','ΔQtTot_QtTot')})
			solDict.update(self.altBenchmarkRebound(solDict, d0))
		return solDict

	@property
	def pRatio(self):
		""" Baseline price ratio p_R/p_V by (t,m), quantity-weighted over origins. At the calibrated optimum
			this is the marginal rate of technical substitution between recycled and virgin materials in the CES
			nest: one tonne of recycled material substitutes for p_R/p_V tonnes of virgin material. """
		if self._pRatio is None:
			n2mk = self.db('n2m2k2o').droplevel('o')
			p = adj.rc_pd(self.db('p'), n2mk.get_level_values('n'))
			q = adj.rc_pd(self.db('qD'), n2mk.get_level_values('n')).groupby(['t','n']).sum()
			pv = (p*q).dropna()
			pmk = adjMultiIndex.applyMult(pv, n2mk).groupby(['t','m','k']).sum() / adjMultiIndex.applyMult(q.reindex(pv.index), n2mk).groupby(['t','m','k']).sum()
			self._pRatio = (pmk.xs('R', level = 'k')/pmk.xs('V', level = 'k')).rename('pR_pV')
		return self._pRatio

	def valueBenchmark(self, dexp):
		""" Convert a mechanical effect stated in tonnes of recycled material into tonnes of virgin material
			displaced at the calibrated MRTS. Shocks without a well-defined expected effect pass through. """
		names = list(dexp.index.names)
		if 'm' not in names:
			return dexp
		ratio = self.pRatio.reindex(dexp.index.reorder_levels(self.pRatio.index.names) if names != list(self.pRatio.index.names) else dexp.index)
		return (dexp * pd.Series(ratio.values, index = dexp.index)).dropna()

	def altBenchmarkRebound(self, di, d0):
		""" Rebound rates against the benchmark that is *not* the main one, suffixed '_alt'
			(one-for-one displacement when benchmark = 'value', and vice versa). """
		alt = di['Δexp_mass'] if self.benchmark == 'value' else di['Δexp_value']
		out = {'Δexp_alt': alt}
		for k, q in (('Rbv','Qv'), ('Rbr','Qr'), ('Rbt','Qt')):
			out[f'{k}_alt'] = ((alt-(di[q]-d0[q]))/alt).dropna()
			out[f'{k}Tot_alt'] = ((alt.groupby('t').sum()-(di[f'{q}Tot']-d0[f'{q}Tot']))/alt.groupby('t').sum()).dropna()
		return out

	@property
	def listOfSymbols(self):
		return ['Qv','Vv','Qr','Vr','Qt','Vv','Cpi','RealGDPi','RealGDP','MaterialPrices','MaterialIntensityi','MaterialIntensity']

	def getQv(self, dbi = None, vmi = None, si = None, **kwargs):
		""" Quantity of virgin materials"""
		return adjMultiIndex.applyMult(adj.rc_pd(dbi('qD'), ('and', [noneInit(vmi, self.vm), noneInit(si, self.si)])).groupby(['t','n']).sum(), self.n2m).groupby(['t','m']).sum()

	def getVv(self, dbi = None, vmi = None, si = None, **kwargs):
		""" Value of virgin materials"""
		return adjMultiIndex.applyMult(adj.rc_pd((dbi('qD') * dbi('p')).dropna(), ('and', [noneInit(vmi, self.vm), noneInit(si, self.si)])).groupby(['t','n']).sum(), self.n2m).groupby(['t','m']).sum()

	def getQr(self, dbi, rmi = None, si = None, **kwargs):
		""" Quantity of recycled materials"""
		return adjMultiIndex.applyMult(adj.rc_pd(dbi('qD'), ('and', [noneInit(rmi, self.rm), noneInit(si, self.si)])).groupby(['t','n']).sum(), self.n2m).groupby(['t','m']).sum()

	def getVr(self, dbi = None, vmi = None, si = None, **kwargs):
		""" Value of recycled materials"""
		return adjMultiIndex.applyMult(adj.rc_pd((dbi('qD') * dbi('p')).dropna(), ('and', [noneInit(vmi, self.vm), noneInit(si, self.si)])).groupby(['t','n']).sum(), self.n2m).groupby(['t','m']).sum()

	def getQt(self, dbi, vmi = None, rmi = None, si = None, **kwargs):
		""" Quantity of recycled+virgin materials"""
		return self.getQv(dbi, vmi = vmi, si = si).add(self.getQr(dbi, rmi = rmi, si = si), fill_value=0)

	def getVt(self, dbi, vmi = None, rmi = None, si = None, **kwargs):
		""" Quantity of recycled+virgin materials"""
		return self.getVv(dbi, vmi = vmi, si = si).add(self.getVr(dbi, rmi = rmi, si = si), fill_value=0)

	def getCpi(self, dbi, **kwargs):
		""" Consumer price index """
		return dbi('pD').xs(self.cpi,level=('s','n'))

	def getRealGDPi(self, dbi, sGDP = None, **kwargs):
		return adj.rc_pd((dbi('qS') * dbi('p')).dropna(), noneInit(sGDP, dbi('s_p').union(dbi('s_i')))).groupby(['t','s']).sum()/self.getCpi(dbi)

	def getRealGDP(self, dbi, sGDP = None, **kwargs):
		return self.getRealGDPi(dbi, sGDP = sGDP).groupby('t').sum()

	def getMaterialPrices(self, dbi, vmi = None, rmi = None, **kwargs):
		return adjMultiIndex.applyMult(adj.rc_pd(dbi('p'), noneInit(vmi, self.vm).union(noneInit(rmi, self.rm))), dbi('n2m2k2o')).droplevel('n') / self.getCpi(dbi)

	def getMaterialIntensityi(self, dbi, sGDP = None, **kwargs):
		sGDP = noneInit(sGDP, dbi('s_p').union(dbi('s_i')))
		return (self.getVt(dbi, si = sGDP, **kwargs) / self.getCpi(dbi)) / self.getRealGDP(dbi, sGDP = sGDP)

	def getMaterialIntensity(self, dbi, sGDP = None, **kwargs):
		return self.getMaterialIntensityi(dbi, sGDP = sGDP, **kwargs).groupby('t').sum()

	# Aux computations:
	def getQvTot(self, di, **kwargs):
		""" Quantity of virgin materials, sum over m"""
		return di['Qv'].groupby('t').sum()
	def getQrTot(self, di, **kwargs):
		""" Quantity of recycled materials, sum over m"""
		return di['Qr'].groupby('t').sum()
	def getQtTot(self, di, **kwargs):
		""" Quantity of total materials, sum over m"""
		return di['Qt'].groupby('t').sum()
	def getCircularRate(self, di, **kwargs):
		return di['Qr']/di['Qt']
	def getCircularRateTot(self, di, **kwargs):
		return di['QrTot']/di['QtTot']

	# Changes compared to a baseline:
	def getRbv(self, di, d0, **kwargs):
		""" Rebound effect, virgin materials"""
		return ((di['Δexp']-(di['Qv']-d0['Qv']))/di['Δexp']).dropna()
	def getRbr(self, di,d0,**kwargs):
		""" ΔRecycled materials/mechanical effect of shock"""
		return ((di['Δexp']-(di['Qr']-d0['Qr']))/di['Δexp']).dropna()
	def getRbt(self, di,d0,**kwargs):
		""" ΔMaterials/mechanical effect of shock"""
		return ((di['Δexp']-(di['Qt']-d0['Qt']))/di['Δexp']).dropna()

	def getRbvTot(self, di, d0, **kwargs):
		""" Rebound effect, virgin materials"""
		return ((di['Δexp'].groupby('t').sum()-(di['QvTot']-d0['QvTot']))/di['Δexp'].groupby('t').sum()).dropna()
	def getRbrTot(self,di,d0,**kwargs):
		""" ΔRecycled materials/mechanical effect of shock"""
		return ((di['Δexp'].groupby('t').sum()-(di['QrTot']-d0['QrTot']))/di['Δexp'].groupby('t').sum()).dropna()
	def getRbtTot(self,di,d0,**kwargs):
		""" ΔMaterials/mechanical effect of shock"""
		return ((di['Δexp'].groupby('t').sum()-(di['QtTot']-d0['QtTot']))/di['Δexp'].groupby('t').sum()).dropna()

	def getΔQv(self, di, d0, **kwargs):
		""" Absolute change in virgin material use"""
		return ((di['Qv']-d0['Qv'])).dropna()
	def getΔQr(self, di, d0, **kwargs):
		""" Absolute change in virgin material use"""
		return ((di['Qr']-d0['Qr'])).dropna()
	def getΔQv_Qv(self, di,d0,**kwargs):
		""" Percentage change in virgin material use"""		
		return ((di['Qv']-d0['Qv'])/d0['Qv']).dropna()
	def getΔQr_Qr(self, di,d0,**kwargs):
		""" Percentage change in recycled material use"""		
		return ((di['Qr']-d0['Qr'])/d0['Qr']).dropna()
	def getΔQt_Qt(self, di,d0,**kwargs):
		""" Percentage change in total material use"""		
		return ((di['Qt']-d0['Qt'])/d0['Qt']).dropna()
	def getΔQvTot_QvTot(self, di,d0,**kwargs):
		""" Percentage change in virgin material use, sum over m"""		
		return ((di['QvTot']-d0['QvTot'])/d0['QvTot']).dropna()
	def getΔQrTot_QrTot(self, di,d0,**kwargs):
		""" Percentage change in recycled material use, sum over m"""		
		return ((di['QrTot']-d0['QrTot'])/d0['QrTot']).dropna()
	def getΔQtTot_QtTot(self, di,d0,**kwargs):
		""" Percentage change in total material use, sum over m"""		
		return ((di['QtTot']-d0['QtTot'])/d0['QtTot']).dropna()

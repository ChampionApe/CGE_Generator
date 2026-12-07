"""Stage 5 (2026-12-07): external waste costs in the data notebooks, with sector-specific service intensities.

Before: every tonne of tracked waste paid the Copenhagen household rate (collection + treatment, `pWTD` tab), at home
and abroad, and the whole remainder of a sector's payments to the waste industry was a residual service tied to its
tracked tonnes (positive or negative).
After:
  * a buyer needs uWTD[s,m] units of the treatment service per tonne treated at home. Households pay the Copenhagen
    rate, firms LAMBDA_FIRM[m] times that rate (business key figures, see RESEARCH_LOG 2026-12-07), scaled down where
    a sector pays less in total than these rates imply. The price of the service is the tonnage-weighted mean rate,
    so the intensities average one and supply in service units equals tonnes treated in the baseline;
  * abroad, the price equals the domestic price and uWTF[s,m] is set so that fees equal the sector's payments for
    foreign waste services in the input-output data;
  * the remainder of a sector's payments to the domestic waste industry is an ordinary service input in its nest.
    No residual service is tied to tonnes (dWTy and dWTyF are empty unless a remainder is negative).
Model equations: py/WasteFiles/gamsWaste.py (uWTD, uWTF in E_pW, E_pWext, E_qDWTD, E_qDWTF, E_qSnw, E_pWTD).
Usage: python notes/stage5/patch_fees.py [notebook ...]   (default: 1_Data.ipynb). Applies to the committed notebooks."""
import json, os, sys
PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
LAMBDA_FIRM = {'Metal': 0.12, 'Paper': 0.21, 'Plastic': 0.50, 'Rubber': 0.18, 'Textile': 0.08}
_EMPTY = "pd.Series([], index = pd.MultiIndex.from_arrays([[],[]], names = ['s','n']), dtype = float)"

EDITS = [
# (old, new, expected count)
("dbWaste['pWTD'] = pWTD",
 "pWTD_HH = pWTD.copy() # household rates per tonne, collection + treatment (Copenhagen, 2023 accounts)\n"
 "dbWaste['pWTD'] = pWTD # replaced below by the tonnage-weighted mean rate", 1),
("dbWaste['vDtarget'] = gpy((pWTD * dbWaste('WGen2WTD')).groupby('s').sum(), type = 'par')",
 "# Rates per tonne by buyer (notes/stage5/patch_fees.py): households pay the household rate, firms a share λfirm of it,\n"
 "# scaled down where a sector pays less in total to the domestic waste industry than these rates imply.\n"
 f"λfirm = pd.Series({LAMBDA_FIRM!r}).rename_axis('m')\n"
 "W2T = dbWaste('WGen2WTD')\n"
 "_s, _m = W2T.index.get_level_values('s'), W2T.index.get_level_values('m')\n"
 "_mult = pd.Series(λfirm.reindex(_m).values, index = W2T.index); _mult[_s.isin(db('s_HH'))] = 1\n"
 "rateWTD = pd.Series(pWTD_HH.reindex(_m).values, index = W2T.index) * _mult\n"
 "_pay = adj.rc_pd(db('vD'), pd.Index(['Waste'], name = 'n')).xs(t0).droplevel('n')\n"
 "_fees = (rateWTD * W2T).groupby('s').sum()\n"
 "_cap = (_pay.reindex(_fees.index) / _fees).clip(upper = 1)\n"
 "assert _cap.notna().all() and (_cap > 0).all(), 'a sector with tracked waste has no payments to the waste industry'\n"
 "print('share of the rates that fits within actual payments:', _cap.round(3).to_dict())\n"
 "rateWTD = rateWTD * _cap.reindex(_s).values\n"
 "pWTD = ((rateWTD * W2T).groupby('m').sum() / W2T.groupby('m').sum()).rename('pWTD') # price = tonnage-weighted mean rate\n"
 "uWTD = (rateWTD / pWTD.reindex(_m).values).rename('uWTD') # service units per tonne treated at home\n"
 "print('mean rate (model price units):', pWTD.round(4).to_dict())\n"
 "dbWaste['pWTD'] = pWTD\n"
 "dbWaste['vDtarget'] = gpy((rateWTD * W2T).groupby('s').sum(), type = 'par')", 1),
("db['uWS_D'] = pd.concat([adjMultiIndex.bc(γwd, adj.rc_pd(db('qWS'), ('not',db('s_f')))),\n"
 "                         pd.Series(1, index = adj.rc_pd(db('qWS'), db('s_f')).index)], axis = 0)",
 "db['uWS_D'] = pd.concat([adjMultiIndex.bc(γwd, adj.rc_pd(db('qWS'), ('not',db('s_f')))),\n"
 "                         pd.Series(1, index = adj.rc_pd(db('qWS'), db('s_f')).index)], axis = 0)\n"
 "# Service intensities: at home from the rates above; abroad so that fees equal payments for foreign waste services\n"
 "_qF = adj.rc_pd(db('qWS') * (1-db('uWS_D')), ('not', db('s_f'))).xs(t0)\n"
 "_pF = pd.Series(estDB('pWTD').reindex(_qF.index.get_level_values('m')).values, index = _qF.index)\n"
 "_payF = adj.rc_pd(db('vD'), pd.Index(['Waste_F'], name = 'n')).xs(t0).droplevel('n')\n"
 "_uF = (_payF.reindex((_pF*_qF).groupby('s').sum().index).fillna(0) / (_pF*_qF).groupby('s').sum()).clip(lower = 0)\n"
 "print('foreign service intensity by sector:', _uF.round(4).to_dict())\n"
 "db['uWTD'] = gpy(stdSort(uWTD), type = 'par')\n"
 "db['uWTF'] = gpy(stdSort(pd.Series(_uF.reindex(_qF.index.get_level_values('s')).values, index = _qF.index, name = 'uWTF')), type = 'par')", 1),
("domTreat = adjMultiIndex.applyMult(db('qWS') * db('uWS_D'), db('n2m_D')).droplevel('m')\n"
 "forTreat = adjMultiIndex.applyMult(adj.rc_pd(db('qWS') * (1-db('uWS_D')), ('not', db('s_f'))), db('n2m_F')).droplevel('m')\n"
 "treatDem = stdSort(pd.concat([domTreat, forTreat], axis = 0))",
 "domTreat = adjMultiIndex.applyMult(stdSort(db('qWS') * db('uWS_D') * db('uWTD')), db('n2m_D')).droplevel('m')\n"
 "forTreat = adjMultiIndex.applyMult(stdSort(adj.rc_pd(db('qWS') * (1-db('uWS_D')) * db('uWTF'), ('not', db('s_f')))), db('n2m_F')).droplevel('m')\n"
 "treatDem = stdSort(pd.concat([domTreat, forTreat], axis = 0)).dropna()\n"
 "treatDem = treatDem[treatDem != 0] # demand in service units", 1),
("db.aom(vWasteResidual.combine_first(vWasteResidual_F), name = 'vD', priority = 'second')",
 "vWasteResidual, vWasteResidual_F = [x.where(x.abs() > 1e-9, 0) for x in (vWasteResidual, vWasteResidual_F)]\n"
 "print('payments to the domestic waste industry net of fees (bn DKK):', vWasteResidual.xs(t0).droplevel('n').round(3).to_dict())\n"
 "print('payments for foreign waste services net of fees (bn DKK):', vWasteResidual_F.xs(t0).droplevel('n').round(3).to_dict())\n"
 "db.aom(vWasteResidual.combine_first(vWasteResidual_F), name = 'vD', priority = 'second')", 1),
("db['dWTy'] = adj.rc_pd(db('qD'), ('and', [db('dWS').levels[0], pd.Index(['Waste'], name = 'n')])).index.droplevel('t').unique()",
 "_tied = lambda n: (lambda x: x[x<0].index.droplevel('t').unique())(adj.rc_pd(db('qD'), ('and', [db('dWS').levels[0], pd.Index([n], name = 'n')])))\n"
 "db['dWTy'] = _tied('Waste')", 1),
("db['dWTyF'] = adj.rc_pd(db('qD'), ('and', [db('dWS').levels[0], pd.Index(['Waste_F'], name = 'n')])).index.droplevel('t').unique()",
 "db['dWTyF'] = _tied('Waste_F')", 1),
("db['uWTy'] = stdSort(adj.rc_pd(db('qD'), db('dWTy'))/(db('uWS_D') * db('qWS')).groupby(['t','s']).sum()).xs(t0) ",
 "db['uWTy'] = stdSort(adj.rc_pd(db('qD'), db('dWTy'))/(db('uWS_D') * db('qWS')).groupby(['t','s']).sum()).xs(t0) if len(db('dWTy')) else " + _EMPTY, 1),
("db['uWTyF'] = stdSort(adj.rc_pd(db('qD'), db('dWTyF'))/adj.rc_pd((1-db('uWS_D'))*db('qWS'), db('dWTyF')).groupby(['t','s']).sum()).xs(t0)",
 "db['uWTyF'] = stdSort(adj.rc_pd(db('qD'), db('dWTyF'))/adj.rc_pd((1-db('uWS_D'))*db('qWS'), db('dWTyF')).groupby(['t','s']).sum()).xs(t0) if len(db('dWTyF')) else " + _EMPTY, 1),
("mcWTD = (db('uWS_D') * adjMultiIndex.applyMult(", "mcWTD = (stdSort(db('uWS_D') * db('uWTD')) * adjMultiIndex.applyMult(", 1),
("mcWTF = ((1-db('uWS_D')) * adjMultiIndex.applyMult(", "mcWTF = (stdSort((1-db('uWS_D')) * db('uWTF')).dropna() * adjMultiIndex.applyMult(", 1),
("mcWTy = db('uWS_D') * db('uWTy').droplevel('n')", "mcWTy = (db('uWS_D') * db('uWTy').droplevel('n')).dropna()", 1),
("ns = db('n_p').difference(pd.Index(['Energy','Waste'], name = 'n'))",
 "ns = db('n_p').difference(pd.Index(['Energy'], name = 'n')) # 'Waste' is an ordinary service input unless tied to tonnes (dWTy, dWTyF)", 2),
("ns = db('n_p').difference(pd.Index(['Energy','Waste'],name='n')) # goods included in the \"service\" branch",
 "ns = db('n_p').difference(pd.Index(['Energy'],name='n')) # goods included in the \"service\" branch; 'Waste' is included unless tied to tonnes (dWTy, dWTyF)", 1),
("sparsity = adj.rc_pd(db('vD')[db('vD')!=0], sIdx).droplevel('t').index",
 "sparsity = adj.rc_pd(db('vD')[db('vD')!=0], sIdx).droplevel('t').index.difference(db('dWTy').union(db('dWTyF')))", 4),
("sparsity = adj.rc_pd(db('vD')[db('vD')!=0], wsIdx).droplevel('t').index",
 "sparsity = adj.rc_pd(db('vD')[db('vD')!=0], wsIdx).droplevel('t').index.difference(db('dWTy').union(db('dWTyF')))", 1),
]

def patch(nb):
    path = os.path.join(PROJ, nb); d = json.load(open(path, encoding = 'utf-8'))
    src = [''.join(c['source']) if isinstance(c['source'], list) else c['source'] for c in d['cells']]
    if any('pWTD_HH' in s for s in src): print(nb, 'already patched'); return
    for old, new, n in EDITS:
        hits = [i for i, s in enumerate(src) if old in s and d['cells'][i]['cell_type'] == 'code']
        count = sum(src[i].count(old) for i in hits)
        assert count == n, f'{nb}: expected {n} occurrence(s), found {count}: {old[:70]!r}'
        for i in hits: src[i] = src[i].replace(old, new)
    for c, s in zip(d['cells'], src): c['source'] = s.splitlines(keepends = True)
    json.dump(d, open(path, 'w', encoding = 'utf-8'), indent = 1, ensure_ascii = False); print(nb, 'patched')

if __name__ == '__main__':
    for nb in (sys.argv[1:] or ['1_Data.ipynb']): patch(nb)

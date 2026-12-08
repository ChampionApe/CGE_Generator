"""Stage 5 (2026-12-08): fourth variant for the general waste service, light form (variant vTiedOth).

tiedWaste = 'othermat': the general waste service is a Leontief input per unit of other-material inputs, proxied by
the goods of other manufacturing (man_oth, domestic and imported). These goods stay where they are in the nest
(the service branch). The service leaves the nest for the sectors concerned, its cost per unit enters the price of
the other-material inputs (through pW), and its demand follows their quantity. The coefficient uWTy is calibrated
to each sector's payments. Not tied: the waste industry's own use and exports (ordinary demand, as in vMain), and
sectors without waste generation (investment, inventories, government), as in the other tied variants.

Edits gamsWaste.py, ExtProduction.py, ExtHouseholds.py (flag `tiedOth`, on when the set dWTyOth is in the database),
1_Data.ipynb (value 'othermat' of the switch `tiedWaste`) and writes wrapper notebooks O*.
Requires patch_tied.py. Run once from the project folder: python notes/stage5/patch_oth.py"""
import json, os
PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); os.chdir(PROJ)
PY = os.path.join(PROJ, '..', '..', 'py', 'WasteFiles')
def rep(s, old, new, n = 1):
    assert s.count(old) == n, f'expected {n}, found {s.count(old)}: {old[:80]!r}'
    return s.replace(old, new)

# ---- 1. gamsWaste.py ----
f = os.path.join(PY, 'gamsWaste.py'); s = open(f, encoding = 'utf-8').read()
if 'tiedOth' not in s:
    OTH = ("\ttyOth, tyQ = '', f'sum(m$(dWS[s,m]), {tyBase}qWS[t,s,m])'\n"
           "\tif tiedOth: tyExt, tyGen, tyOth, tyQ = '', '', f'+({_TY})$(dWTyOth[s,n])', 'sum(nn$(dWTyOth[s,nn]), qD[t,s,nn])' # per unit of other-material inputs\n")
    s = rep(s, "def wasteGen(name, m, tiedGen = False):", "def wasteGen(name, m, tiedGen = False, tiedOth = False):")
    s = rep(s, "def wasteGen_ExoIntRC(name, m, tiedGen = False):", "def wasteGen_ExoIntRC(name, m, tiedGen = False, tiedOth = False):")
    s = rep(s, "else (f'+{_TY}', '', 'uWS_D[t,s,m]*')\n", "else (f'+{_TY}', '', 'uWS_D[t,s,m]*')\n" + OTH)
    s = rep(s, "else (f'+{_TY}', '', f'uWS_D[t,s,m]*(1-{_kxi})*')\n", "else (f'+{_TY}', '', f'uWS_D[t,s,m]*(1-{_kxi})*')\n" + OTH)
    s = rep(s, "{tyGen}));", "{tyGen})){tyOth};", 2)
    s = rep(s, "uWTy[s,n] * sum(m$(dWS[s,m]), {tyBase}qWS[t,s,m])", "uWTy[s,n] * {tyQ}", 2)
    s = rep(s, "at home and abroad alike. \"\"\"", "at home and abroad alike.\n\t\ttiedOth = True: it is tied to the other-material inputs in dWTyOth, and its cost enters their price through pW. \"\"\"")
    s = rep(s, "so in-house recovery does not avoid it. \"\"\"", "so in-house recovery does not avoid it.\n\t\ttiedOth = True: it is tied to the other-material inputs in dWTyOth, and its cost enters their price through pW. \"\"\"")
    open(f, 'w', encoding = 'utf-8').write(s); print('gamsWaste.py edited')

# ---- 2. classes: pass the flag ----
PROP = ("\t@property\n\tdef tiedOth(self):\n\t\t\"\"\" General waste service tied to other-material inputs when the set dWTyOth is in the database (data step, tiedWaste = 'othermat'). \"\"\"\n"
        "\t\treturn 'dWTyOth' in self.db.symbols and len(self.db('dWTyOth')) > 0\n")
for fn in ('ExtProduction.py', 'ExtHouseholds.py'):
    f = os.path.join(PY, fn); s = open(f, encoding = 'utf-8').read()
    if 'tiedOth' in s: continue
    s = rep(s, "tiedGen = self.tiedGen)", "tiedGen = self.tiedGen, tiedOth = self.tiedOth)", 2)
    s = rep(s, "\t@property\n\tdef wasteGen(self):", PROP + "\t@property\n\tdef wasteGen(self):", 2)
    open(f, 'w', encoding = 'utf-8').write(s); print(fn, 'edited')

# ---- 3. 1_Data.ipynb ----
d = json.load(open('1_Data.ipynb', encoding = 'utf-8')); src = [''.join(c['source']) for c in d['cells']]
if not any('othermat' in x for x in src):
    def nb(old, new, n = 1):
        hits = [i for i, x in enumerate(src) if old in x and d['cells'][i]['cell_type'] == 'code']
        assert sum(src[i].count(old) for i in hits) == n, old[:80]
        for i in hits: src[i] = src[i].replace(old, new)
    nb("'generated' or 'external' (Leontief to tracked waste, see notes/stage5/patch_tied.py)\nassert tiedWaste in ('none', 'generated', 'external')",
       "'generated' or 'external' (Leontief to tracked waste, see notes/stage5/patch_tied.py), 'othermat' (Leontief to other-material inputs, see notes/stage5/patch_oth.py)\nassert tiedWaste in ('none', 'generated', 'external', 'othermat')")
    nb("db['dWTyF'] = _tied('Waste_F')",
       "if tiedWaste == 'othermat': # per unit of other-material inputs (other manufacturing goods); not the waste industry's own use, not exports\n"
       "    _sOth = db('dWS').levels[0].difference(db('sWaste').union(db('s_f')))\n"
       "    _base = (lambda x: x[x>0].index.droplevel('t').unique())(adj.rc_pd(db('qD'), ('and', [_sOth, pd.Index(['man_oth','man_oth_F'], name = 'n')])))\n"
       "    db['dWTy'] = adj.rc_pd(_all('Waste'), _base.droplevel('n').unique())\n"
       "    db['dWTyOth'] = adj.rc_pd(_base, db('dWTy').droplevel('n').unique()) # flag read by the model classes (property tiedOth)\n"
       "    db['dWSn'] = db('dWSn').union(db('dWTyOth')) # the cost of the service enters the price of these inputs through pW\n"
       "    _tyBase = adj.rc_pd(db('qD'), db('dWTyOth'))\n"
       "db['dWTyF'] = _tied('Waste_F')")
    nb("* (0 if tiedWaste == 'generated' else 1)", "* (0 if tiedWaste in ('generated', 'othermat') else 1)")
    nb("if tiedWaste == 'generated': pW = pW.add(",
       "def _pWoth(sIdx_): # tiedWaste = 'othermat': general waste service per unit of other-material input, at the sector's price of the service\n"
       "    pTy = adj.rc_pd((1+db('tauD'))*db('p'), adj.rc_pd(db('dWTy'), sIdx_)).droplevel('n')\n"
       "    x = stdSort(adjMultiIndex.bc((pTy * db('uWTy').droplevel('n')).dropna(), adj.rc_pd(db('dWTyOth'), sIdx_)))\n"
       "    assert len(x) and x.notna().all()\n"
       "    return x\n"
       "if tiedWaste == 'generated': pW = pW.add(")
    nb("db.aom(pW, name = 'pW', priority = 'second')\n",
       "if tiedWaste == 'othermat': pW = pW.add(_pWoth(db('s_p')), fill_value = 0)\n"
       "db.aom(pW, name = 'pW', priority = 'second')\n")
    nb("db.aom(stdSort(adj.rc_pd((1+db('tauD'))*db('p'), inputs)).add(adj.rc_pd(pW, db('s_HH')), fill_value=0), name = 'pD')",
       "if tiedWaste == 'othermat':\n"
       "    pW = pW.add(_pWoth(db('s_HH')), fill_value = 0)\n"
       "    db.aom(pW, name = 'pW', priority = 'second')\n"
       "db.aom(stdSort(adj.rc_pd((1+db('tauD'))*db('p'), inputs)).add(adj.rc_pd(pW, db('s_HH')), fill_value=0), name = 'pD')")
    for c, x in zip(d['cells'], src): c['source'] = x.splitlines(keepends = True)
    json.dump(d, open('1_Data.ipynb', 'w', encoding = 'utf-8'), indent = 1, ensure_ascii = False); print('1_Data.ipynb edited')

# ---- 4. wrappers ----
code = lambda s: {'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': s}
meta = json.load(open('T1_Data.ipynb', encoding = 'utf-8'))
for nbn, run in (('O1_Data', '1_Data'), ('O2_CGE', '2_CGE'), ('O3_shocks', '3_Shocks')):
    out = dict(meta); out['cells'] = [{'cell_type': 'markdown', 'metadata': {}, 'source': "# Variant `vTiedOth`: general waste service tied to other-material inputs\n\nPayments to the waste industry net of per-tonne fees are a Leontief input per unit of other manufacturing goods used (domestic and imported), which stay in the service branch of the nest. See `notes/stage5/patch_oth.py`."},
                                      code(f"v = 'vTiedOth'\ntiedWaste = 'othermat'\n%run {run}.ipynb")]
    json.dump(out, open(nbn + '.ipynb', 'w', encoding = 'utf-8'), indent = 1, ensure_ascii = False)
print('wrappers written')

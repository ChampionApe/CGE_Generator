"""Stage 5 (2026-12-07): variants for the general waste service (payments to the waste industry net of per-tonne fees).

tiedWaste = 'none'      ordinary service input in the nest (main so far)
          = 'generated' Leontief to the sector's generated tracked waste, before in-house recovery (variant vTiedGen)
          = 'external'  Leontief to tracked waste sent to domestic external treatment, as in the submitted draft (vTiedExt)
Edits gamsWaste.py, ExtProduction.py, ExtHouseholds.py (flag `tiedGen`, on when the set dWTyGen is in the database),
1_Data.ipynb (switch `tiedWaste`, default 'none') and writes wrapper notebooks G* and X*.
Run once from the project folder: python notes/stage5/patch_tied.py"""
import json, os
PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); os.chdir(PROJ)
PY = os.path.join(PROJ, '..', '..', 'py', 'WasteFiles')
def rep(s, old, new, n = 1):
    assert s.count(old) == n, f'expected {n}, found {s.count(old)}: {old[:80]!r}'
    return s.replace(old, new)

# ---- 1. gamsWaste.py ----
f = os.path.join(PY, 'gamsWaste.py'); s = open(f, encoding = 'utf-8').read()
if 'tiedGen' not in s:
    TY = "sum(nn$(dWTy[s,nn]), uWTy[s,nn] * pD[t,s,nn])"
    # plain block
    s = rep(s, "def wasteGen(name, m):\n\treturn f\"\"\"",
               "def wasteGen(name, m, tiedGen = False):\n"
               "\t\"\"\" tiedGen = True: the general waste service (dWTy) is tied to generated waste, at home and abroad alike. \"\"\"\n"
               "\ttyExt, tyGen, tyBase = ('', f'+{_TY}', '') if tiedGen else (f'+{_TY}', '', 'uWS_D[t,s,m]*')\n"
               "\treturn f\"\"\"")
    s = rep(s, "uWS[t,s,n,m] * (uWS_D[t,s,m] * (uWTD[s,m]*sum(nn$(n2m_D[nn,m]), pD[t,s,nn])+" + TY + ") + (1-uWS_D[t,s,m])* (uWTF[s,m]*sum(nn$(n2m_F[nn,m]), pD[t,s,nn])+sum(nn$(dWTyF[s,nn]), uWTyF[s,nn]*pD[t,s,nn]))));",
               "uWS[t,s,n,m] * (uWS_D[t,s,m] * (uWTD[s,m]*sum(nn$(n2m_D[nn,m]), pD[t,s,nn]){tyExt}) + (1-uWS_D[t,s,m])* (uWTF[s,m]*sum(nn$(n2m_F[nn,m]), pD[t,s,nn])+sum(nn$(dWTyF[s,nn]), uWTyF[s,nn]*pD[t,s,nn])){tyGen}));")
    s = rep(s, "qD[t,s,n]	=E= uWTy[s,n] * sum(m$(dWS[s,m]), uWS_D[t,s,m]*qWS[t,s,m]);", "qD[t,s,n]	=E= uWTy[s,n] * sum(m$(dWS[s,m]), {tyBase}qWS[t,s,m]);")
    # block with internal recycling
    s = rep(s, "def wasteGen_ExoIntRC(name, m):\n\treturn f\"\"\"",
               "def wasteGen_ExoIntRC(name, m, tiedGen = False):\n"
               "\t\"\"\" tiedGen = True: the general waste service (dWTy) is tied to generated waste W^G, so in-house recovery does not avoid it. \"\"\"\n"
               "\ttyExt, tyGen, tyBase = ('', f'+{_TY}', '') if tiedGen else (f'+{_TY}', '', f'uWS_D[t,s,m]*(1-{_kxi})*')\n"
               "\treturn f\"\"\"")
    s = rep(s, "pWext[t,s,m]	=E= (uWS_D[t,s,m] * (uWTD[s,m]*sum(n$(n2m_D[n,m]), pD[t,s,n])+sum(n$(dWTy[s,n]), uWTy[s,n] * pD[t,s,n]))",
               "pWext[t,s,m]	=E= (uWS_D[t,s,m] * (uWTD[s,m]*sum(n$(n2m_D[n,m]), pD[t,s,n]){tyExt})")
    s = rep(s, "+ {_dRC} * sum(nn$(dWTy[s,nn]), pD[t,s,nn]) + {_dRCy}));", "+ {_dRC} * sum(nn$(dWTy[s,nn]), pD[t,s,nn]) + {_dRCy}{tyGen}));")
    s = rep(s, "qD[t,s,n]	=E= uWTy[s,n] * sum(m$(dWS[s,m]), uWS_D[t,s,m]*(1-{_kxi})*qWS[t,s,m]) + sum(m$(dWS_int[s,m]), {_dRC} * qWS[t,s,m]);",
               "qD[t,s,n]	=E= uWTy[s,n] * sum(m$(dWS[s,m]), {tyBase}qWS[t,s,m]) + sum(m$(dWS_int[s,m]), {_dRC} * qWS[t,s,m]);")
    s = rep(s, "# 2. Waste generation blocks:\n", "# 2. Waste generation blocks:\n_TY = \"" + TY + "\" # general waste service per tonne (tied variants)\n")
    open(f, 'w', encoding = 'utf-8').write(s); print('gamsWaste.py edited')

# ---- 2. classes: pass the flag ----
PROP = ("\t@property\n\tdef tiedGen(self):\n\t\t\"\"\" General waste service tied to generated waste when the set dWTyGen is in the database (data step, tiedWaste = 'generated'). \"\"\"\n"
        "\t\treturn 'dWTyGen' in self.db.symbols and len(self.db('dWTyGen')) > 0\n")
for fn, calls in (('ExtProduction.py', 2), ('ExtHouseholds.py', 2)):
    f = os.path.join(PY, fn); s = open(f, encoding = 'utf-8').read()
    if 'tiedGen' in s: continue
    s = rep(s, "gamsWaste.wasteGen(f'{self.name}_WS', self.name)", "gamsWaste.wasteGen(f'{self.name}_WS', self.name, tiedGen = self.tiedGen)", 1 if fn == 'ExtProduction.py' else 2)
    if fn == 'ExtProduction.py':
        s = rep(s, "gamsWaste.wasteGen_ExoIntRC(f'{self.name}_WS', self.name)", "gamsWaste.wasteGen_ExoIntRC(f'{self.name}_WS', self.name, tiedGen = self.tiedGen)")
    s = rep(s, "\t@property\n\tdef wasteGen(self):", PROP + "\t@property\n\tdef wasteGen(self):", calls if fn == 'ExtHouseholds.py' else 2)
    open(f, 'w', encoding = 'utf-8').write(s); print(fn, 'edited')

# ---- 3. 1_Data.ipynb ----
d = json.load(open('1_Data.ipynb', encoding = 'utf-8')); src = [''.join(c['source']) for c in d['cells']]
if not any('tiedWaste' in x for x in src):
    def nb(old, new, n = 1):
        hits = [i for i, x in enumerate(src) if old in x and d['cells'][i]['cell_type'] == 'code']
        assert sum(src[i].count(old) for i in hits) == n, old[:80]
        for i in hits: src[i] = src[i].replace(old, new)
    nb("fWasteData = 'wasteDataFull.xlsx'",
       "try:\n    tiedWaste\nexcept NameError:\n    tiedWaste = 'none' # general waste service: 'none' (ordinary service input), 'generated' or 'external' (Leontief to tracked waste, see notes/stage5/patch_tied.py)\n"
       "assert tiedWaste in ('none', 'generated', 'external')\nfWasteData = 'wasteDataFull.xlsx'")
    nb("db['dWTy'] = _tied('Waste')",
       "_all = lambda n: (lambda x: x[x!=0].index.droplevel('t').unique())(adj.rc_pd(db('qD'), ('and', [db('dWS').levels[0], pd.Index([n], name = 'n')])))\n"
       "db['dWTy'] = _tied('Waste') if tiedWaste == 'none' else _all('Waste')\n"
       "if tiedWaste == 'generated': db['dWTyGen'] = db('dWTy') # flag read by the model classes (property tiedGen)\n"
       "_kxi = (db('uWS_int') * db('intRcEff')).reindex(db('qWS').index).fillna(0) # share recovered in-house\n"
       "_tyBase = db('qWS') if tiedWaste == 'generated' else db('uWS_D') * db('qWS') * (1-_kxi) # tonnes that the general waste service is tied to")
    nb("db['uWTy'] = stdSort(adj.rc_pd(db('qD'), db('dWTy'))/(db('uWS_D') * db('qWS')).groupby(['t','s']).sum()).xs(t0) if len(db('dWTy'))",
       "db['uWTy'] = stdSort(adj.rc_pd(db('qD'), db('dWTy'))/_tyBase.groupby(['t','s']).sum()).xs(t0) if len(db('dWTy'))")
    nb("mcWTy = (db('uWS_D') * db('uWTy').droplevel('n')).dropna()",
       "mcWTy = (db('uWS_D') * db('uWTy').droplevel('n')).dropna() * (0 if tiedWaste == 'generated' else 1)")
    nb("pW = (pWext * uWSext).groupby(['t','s','n']).sum().sub(mrRC, fill_value=0)",
       "pW = (pWext * uWSext).groupby(['t','s','n']).sum().sub(mrRC, fill_value=0)\n"
       "if tiedWaste == 'generated': pW = pW.add((db('uWS') * db('uWTy').droplevel('n')).dropna().groupby(['t','s','n']).sum(), fill_value = 0) # per tonne generated")
    for c, x in zip(d['cells'], src): c['source'] = x.splitlines(keepends = True)
    json.dump(d, open('1_Data.ipynb', 'w', encoding = 'utf-8'), indent = 1, ensure_ascii = False); print('1_Data.ipynb edited')

# ---- 4. wrappers ----
code = lambda s: {'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': s}
meta = json.load(open('T1_Data.ipynb', encoding = 'utf-8'))
for pre, v, tied, txt in (('G', 'vTiedGen', 'generated', 'tied to the tracked waste a sector generates, before in-house recovery'),
                          ('X', 'vTiedExt', 'external', 'tied to the tracked waste a sector sends to domestic external treatment, as in the submitted draft')):
    for nbn, run in ((f'{pre}1_Data', '1_Data'), (f'{pre}2_CGE', '2_CGE'), (f'{pre}3_shocks', '3_Shocks')):
        out = dict(meta); out['cells'] = [{'cell_type': 'markdown', 'metadata': {}, 'source': f"# Variant `{v}`: general waste service {txt}\n\nPayments to the waste industry net of per-tonne fees are a Leontief input per tonne instead of an ordinary service input. See `notes/stage5/patch_tied.py`."},
                                          code(f"v = '{v}'\ntiedWaste = '{tied}'\n" + ("nCalibSteps = 25 # the tied service is several times the material price in some sectors; five steps fail\n" if run == '2_CGE' else '') + f"%run {run}.ipynb")]
        json.dump(out, open(nbn + '.ipynb', 'w', encoding = 'utf-8'), indent = 1, ensure_ascii = False)
print('wrappers written')

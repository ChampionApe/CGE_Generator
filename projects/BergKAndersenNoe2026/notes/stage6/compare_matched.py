"""Before and after the switch of the main version to matched marginal recycling yields: every csv in
notes/stage6/before_matched against its rebuilt counterpart. Prints the cells that differ by more than TOL (relative)
or 5e-4 (absolute, for numbers near zero).   python notes/stage6/compare_matched.py [tol]"""
import os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); TOL = float(sys.argv[1]) if len(sys.argv) > 1 else 2e-3
BEFORE = sys.argv[2] if len(sys.argv) > 2 else 'before_matched'
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 500)
for sub in ('stage5', 'stage6'):
    for f in sorted(os.listdir(os.path.join(HERE, BEFORE, sub))):
        new = os.path.join(HERE, '..', sub, f)
        if not os.path.exists(new): print(f'--- {sub}/{f}: no rebuilt file'); continue
        a, b = pd.read_csv(os.path.join(HERE, BEFORE, sub, f)), pd.read_csv(new)
        if a.shape != b.shape or list(a.columns) != list(b.columns): print(f'--- {sub}/{f}: shape {a.shape} -> {b.shape}'); continue
        num = [c for c in a.columns if a[c].dtype.kind == 'f']; key = [c for c in a.columns if c not in num]
        same = all((a[c].astype(str) == b[c].astype(str)).all() for c in key)
        out = []
        for c in num:
            d = (b[c]-a[c]).abs(); hit = (d > TOL*a[c].abs().clip(lower = 1e-12)) & (d > 5e-4)
            for i in a.index[hit]: out.append(dict(row = ' | '.join(str(a.loc[i, k]) for k in key), col = c, old = a.loc[i, c], new = b.loc[i, c]))
        print(f'--- {sub}/{f}: {len(out)} of {a[num].size} cells differ' + ('' if same else '  (KEY COLUMNS DIFFER)'))
        if out: print(pd.DataFrame(out).to_string(index = False))

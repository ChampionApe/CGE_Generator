"""Pull the LaTeX rows printed by the executed 5_Robust.ipynb and write them into
sections/app_robust.tex, keeping the paper's row labels and layout.

Successor to notes/stage0/update_robust_tables.py: it reads the executed notebook directly instead of a
hand-saved robustness_rows.tex, and it does not apply the stage-0 check-6 override (the uniform-intensity
variant is now built into the vRbstB data, so the notebook's own rows are the real check).
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
NB = os.path.join(HERE, 'executed', '5_Robust.ipynb')
ROWS = os.path.join(HERE, 'robustness_rows.tex')
TEX = os.path.join(PROJ, 'writing', 'Material_flows__recycling__and_the_macroeconomy', 'sections', 'app_robust.tex')

# ---- collect the printed blocks, in notebook order -------------------------------------------------
nb = json.load(open(NB, encoding='utf-8'))
printed = []
for cell in nb['cells']:
    if cell['cell_type'] != 'code':
        continue
    src = ''.join(cell['source'])
    if not re.search(r'^print\(printCheck', src, re.M):
        continue
    def astext(o):
        t = o.get('text', '')
        return ''.join(t) if isinstance(t, list) else t          # nbformat stores stream text as str or list of lines
    text = ''.join(astext(o) for o in cell.get('outputs', []) if o.get('output_type') == 'stream')
    assert text.strip(), f'no output for cell: {src[:60]!r} -- was the notebook executed?'
    printed.append(text)
assert len(printed) == 21, f'expected 21 printed blocks (7 checks x 3), found {len(printed)}'
open(ROWS, 'w', encoding='utf-8', newline='\n').write(''.join(f'% #### block {i}\n{t}\n' for i, t in enumerate(printed, 1)))

def blocks(path):
    txt = open(path, encoding='utf-8').read()
    out = []
    for chunk in re.split(r'^% #### ', txt, flags=re.M)[1:]:
        rows = [re.findall(r'&\s*(-?[\d.]+|--)\s*(?=&|\\\\)', line)[-8:] for line in chunk.splitlines() if line.strip().endswith('\\\\')]
        out.append([r for r in rows if len(r) == 8])
    return out

b = blocks(ROWS)
assert len(b) == 21, len(b)
checks = {i + 1: (b[3 * i], b[3 * i + 1]) for i in range(7)}          # check -> (virgin rows, rebound rows)

order = [1, 2, 3, 4, 6, 5, 7]                                        # paper table order: ZMm, ZM, ZMo, ZMY, WGI, IRE, RT
queue = []
for k in order:
    v, r = checks[k]; queue += v + r

rowpat = re.compile(r'^(\s*(?:\\multirow\{\d\}\{\*\}\{\\parbox\{[^}]*\}\{[^}]*\}\}\s*)?&\s*(?:Low|Base|High|Baseline|Uniform)[^&]*&\s*)(.*?)\s*\\\\\s*$')
lines = open(TEX, encoding='utf-8').read().split('\n'); n = 0
stop = next((i for i, l in enumerate(lines) if l.startswith(r'\subsection{Sensitivity to markups}')), len(lines))  # later tables are not 5_Robust's
for i, line in enumerate(lines[:stop]):
    m = rowpat.match(line)
    if m:
        new = queue.pop(0); lines[i] = m.group(1) + '& '.join(new) + ' \\\\'; n += 1
assert not queue, f'{len(queue)} rows left over'
open(TEX, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
print(f'{n} rows rewritten in app_robust.tex from {NB}')

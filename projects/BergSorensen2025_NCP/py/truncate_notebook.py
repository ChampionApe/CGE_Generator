""" Make a test copy of a shocks notebook that stops after the EB_HR solve (i.e. before the NLP optimization and the export),
    and does not clean the GAMS work folder at start. Used to check that a new target/parameter set-up runs through all
    square-system scenarios without running the expensive optimization.
    Usage: python truncate_notebook.py <notebook.ipynb> <out.ipynb> """
import json, re, sys
src, out = sys.argv[1], sys.argv[2]
o = json.load(open(src, encoding="utf8")); cells = o["cells"]
stop = next(i for i, c in enumerate(cells) if c["cell_type"] == "code" and re.search(r"state = 'EB_HR'", "".join(c["source"])))
keep = cells[:stop + 1]
keep[0]["source"] = ["".join(keep[0]["source"]).replace("clean_up = True", "clean_up = False")]
keep.append({"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [],
             "source": ["print('TRUNCATED TEST OK: scenarios solved:', list(sols))\n",
                        "for k in sols: print(k, 'tau 2019/2030/2050:', [round(float(sols[k]('tauCO2agg').loc[y]),3) for y in (2019,2030,2050)], 'qCO2agg 2030/2050:', [round(float(sols[k]('qCO2agg').loc[y]),4) for y in (2030,2050)])\n"]})
o["cells"] = keep
json.dump(o, open(out, "w", encoding="utf8"), indent=1, ensure_ascii=False)
print(f"wrote {out}: {len(keep)} cells (stopped after cell {stop})")

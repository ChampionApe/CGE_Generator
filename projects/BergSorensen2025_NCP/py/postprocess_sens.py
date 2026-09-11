""" Post-processing after the overnight sensitivity chain: EV reports for SENS5-8 (whichever finished), terms-of-trade
    statistic, tables, figures, copy figures into the draft, rebuild the PDF. Run with the GAMS46 python from CGE_Generator/py:
        python postprocess_sens.py """
import os, subprocess, sys, shutil, glob
PY = r"C:/Users/sxj477/AppData/Local/anaconda3/envs/GAMS46/python.exe"
PYB = r"C:/Users/sxj477/AppData/Local/anaconda3/python.exe"
d = r"C:/Users/sxj477/Documents/GitHub/CGE_Generator/projects/BergSorensen2025_NCP"
pyd = os.path.join(d, "py"); draft = os.path.join(d, "local", "NCP_0909_0826")
env = dict(os.environ, PYTHONUTF8="1")
def run(cmd, cwd, label):
    print(f"=== {label}"); r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf8", errors="replace")
    out = "\n".join(l for l in (r.stdout + r.stderr).splitlines() if "Warning" not in l and "GamsWorkspace" not in l)
    print(out[-3000:]); return r.returncode
os.chdir(r"C:/Users/sxj477/Documents/GitHub/CGE_Generator/py")
for k in ("5", "6", "7", "8"):
    name = f"GRH2M0_SENS{k}CGE"
    if all(os.path.exists(os.path.join(d, "results", f"{name}_{s}")) for s in ("Baseline", "LRP", "EB_HR", "EB_OPT")):
        run([PY, os.path.join(pyd, "report_EV.py"), name, "Uhat"], r"C:/Users/sxj477/Documents/GitHub/CGE_Generator/py", f"EV report {name}")
    else:
        print(f"=== {name}: solutions incomplete, skipped:", [s for s in ("Baseline", "LRP", "EB_HR", "EB_OPT") if not os.path.exists(os.path.join(d, "results", f"{name}_{s}"))])
run([PYB, os.path.join(pyd, "tot_income_effect.py"), "Uhat"], r"C:/Users/sxj477/Documents/GitHub/CGE_Generator/py", "terms-of-trade statistic")
run([PYB, os.path.join(pyd, "make_tables.py"), "Uhat"], d, "tables")
run([PY, os.path.join(pyd, "make_figures.py"), "Uhat"], r"C:/Users/sxj477/Documents/GitHub/CGE_Generator/py", "figures")
for f in glob.glob(os.path.join(d, "results", "Figure5[1-5].pdf")) + glob.glob(os.path.join(d, "results", "FigureF1.pdf")):
    shutil.copy(f, os.path.join(draft, "Figs", os.path.basename(f)))
print("=== build")
for cmd in (["pdflatex", "-interaction=nonstopmode", "main.tex"], ["biber", "main"], ["pdflatex", "-interaction=nonstopmode", "main.tex"], ["pdflatex", "-interaction=nonstopmode", "main.tex"]):
    subprocess.run(cmd, cwd=draft, capture_output=True)
log = open(os.path.join(draft, "main.log"), encoding="utf8", errors="replace").read()
print("unresolved refs/citations:", log.count("Warning: Reference") + log.count("Warning: Citation"))
try:
    import pypdf; print("pages:", len(pypdf.PdfReader(os.path.join(draft, "main.pdf")).pages))
except Exception as e: print("pypdf:", e)

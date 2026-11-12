""" Build the IOdata databases on the GreenREFORM split for one or more base years on the new data vintage.

Usage (from anywhere):
	python projects/IOdata/runYears.py 2021 2022 2023
	python projects/IOdata/runYears.py 2021 --notebooks IO_s146 AggIO_NCPGR_CleanDirty   # only some notebooks
	python projects/IOdata/runYears.py 2021 --kernel gams46                            # Jupyter kernel (default gams46)
	python projects/IOdata/runYears.py 2019 --vintage v2026 --notebooks IO_s146 AggIO_WasteCGE_GRS  # 2019 on the new vintage (IO2019v26_...)

For each year it executes the notebooks below in order with the environment variable IODATA_T0 = t (the notebooks default to 2020
without it) and, if given, IODATA_VINTAGE (see ioDataVersion in py/loadIO.py). The IO table is read directly from the GreenREFORM IO
delivery (data/gr_io_2025/matrice format/gr_io_<t>.xlsx). Databases are written to data/processedData as usual (IO<tag>_..., where
tag is the year, or e.g. 2019v26 for 2019 on the new vintage); the executed notebooks are saved in runs/<tag>/ (gitignored), so the
notebooks in the repo keep their 2020 outputs.
Prerequisites (same for all years of one data vintage): IO69_Statbank, EmissionTrends, GreenREFORM_EOS*, and the downloads in
data/rawDST and data/rawGR (see UPDATING_DATA.md).
"""
import os, sys, subprocess, argparse
here = os.path.dirname(os.path.abspath(__file__))
NOTEBOOKS = ['IO_s146', 'AggIO_NCPGR', 'AggIO_NCPGR_CleanDirty', 'AggIO_NCPGR_CD_BM', 'AggIO_NCPGRAgg', 'AggIO_NCP', 'AggIO_NCPL',
			 'AggIO_SimpleCGE', 'AggIO_OPT', 'AggIO_WasteCGE_GR', 'AggIO_WasteCGE_GRS']
IO_DELIVERY = os.path.join(here, 'data', 'gr_io_2025', 'matrice format') # GreenREFORM IO, batch efterår 2025 (2014-2024)

def ensureIOfile(t):
	src = os.path.join(IO_DELIVERY, f'gr_io_{t}.xlsx')
	if not os.path.exists(src):
		sys.exit(f"Missing {src}; download the GreenREFORM IO zip first (fetchGR.py with the pattern for 'Input-Output-(zip)').")

def run(nb, t, kernel, vintage = None):
	tag = f'{t}' if t >= 2020 else f'{t}v26'
	out = os.path.join(here, 'runs', tag)
	os.makedirs(out, exist_ok = True)
	env = os.environ | {'IODATA_T0': str(t)} | ({'IODATA_VINTAGE': vintage} if vintage else {})
	cmd = ['jupyter', 'nbconvert', '--to', 'notebook', '--execute', os.path.join(here, f'{nb}.ipynb'), '--output-dir', out,
		   f'--ExecutePreprocessor.kernel_name={kernel}', '--ExecutePreprocessor.timeout=3600']
	r = subprocess.run(cmd, cwd = here, env = env, capture_output = True, text = True)
	if r.returncode != 0:
		with open(os.path.join(out, f'{nb}.log'), 'w', encoding = 'utf-8') as f:
			f.write(r.stdout + r.stderr)
		sys.exit(f"{nb} failed for t = {t}; see {os.path.relpath(os.path.join(out, nb + '.log'), here)}")
	print(f"{tag} {nb}: ok")

if __name__ == '__main__':
	p = argparse.ArgumentParser(description = __doc__, formatter_class = argparse.RawDescriptionHelpFormatter)
	p.add_argument('years', nargs = '+', type = int)
	p.add_argument('--notebooks', nargs = '+', default = NOTEBOOKS)
	p.add_argument('--kernel', default = 'gams46')
	p.add_argument('--vintage', default = None, help = "data vintage, e.g. v2026 (default: ioDataVersion's default for the year)")
	a = p.parse_args()
	for t in a.years:
		if t < 2020 and a.vintage != 'v2026':
			sys.exit("For t < 2020 use --vintage v2026; the original 2019 databases are built by IO2019_s146 and the notebooks with t0 = 2019.")
		ensureIOfile(t)
		for nb in a.notebooks:
			run(nb, t, a.kernel, a.vintage)

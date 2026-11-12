""" Minimal client for Statistics Denmark's Statbank API (https://api.statbank.dk/v1).

No API key is needed. Data are fetched in the 'BULK' format (semicolon-separated, codes rather than texts),
which streams and has no cell limit. Each download is stored as a snapshot:

	<folder>/<TABLE>_<YYYYMMDD>.csv		tidy data: one column per variable (codes) + 'value'
	<folder>/<TABLE>_<YYYYMMDD>.json	provenance: query, table title/unit, DST 'updated' timestamp, download time

where YYYYMMDD is the date DST last updated the table (not the download date). Re-downloading an unchanged table
therefore overwrites the same snapshot, while a new DST release creates a new file, so old vintages stay reproducible.
"""
import io, json, os, re, datetime, urllib.request, urllib.error
import pandas as pd

API = 'https://api.statbank.dk/v1'
_missing = ['..', '.', '-', '']

def _request(endpoint, payload = None, timeout = 300):
	if payload is None:
		req = urllib.request.Request(f"{API}/{endpoint}")
	else:
		req = urllib.request.Request(f"{API}/{endpoint}", data = json.dumps(payload).encode('utf-8'),
									 headers = {'Content-Type': 'application/json'})
	try:
		with urllib.request.urlopen(req, timeout = timeout) as r:
			return r.read().decode('utf-8-sig')
	except urllib.error.HTTPError as e:
		raise RuntimeError(f"Statbank API error ({e.code}) for {endpoint}: {e.read().decode('utf-8', 'replace')}") from None

def tableinfo(table, lang = 'da'):
	""" Metadata for a table: title, unit, last update, and the codes/texts of all variables. """
	return json.loads(_request(f"tableinfo/{table}?format=JSON&lang={lang}"))

def codes(table, variable, lang = 'da'):
	""" pd.Series of texts indexed by codes for one variable of a table. """
	v = next(v for v in tableinfo(table, lang = lang)['variables'] if v['id'].upper() == variable.upper())
	return pd.Series({x['id']: x['text'] for x in v['values']}, name = variable)

def resolve(table, variables, lang = 'en'):
	""" Replace function-valued selections in a query by the explicit list of codes they select. """
	if not any(callable(v) for v in variables.values()):
		return variables
	info = {v['id']: [x['id'] for x in v['values']] for v in tableinfo(table, lang = lang)['variables']}
	return {k: [c for c in info[k] if v(c)] if callable(v) else v for k, v in variables.items()}

def fetch(table, variables, lang = 'en'):
	""" Download a table as a tidy DataFrame.
		variables: dict {variable code: list of value codes, '*', or a function code -> bool used to select codes from
		the table's metadata (e.g. lambda t: int(t) >= 1990)}. Variables left out are not eliminated by
		the API; they are set to their default value (usually a total), so list every variable you care about.
		Returns one column per variable (codes, as strings) and a float column 'value'; missing values ('..') are NaN. """
	variables = resolve(table, variables, lang = lang)
	q = {'table': table, 'format': 'BULK', 'lang': lang, 'valuePresentation': 'Code',
		 'variables': [{'code': k, 'values': ['*'] if v == '*' else [str(x) for x in v]} for k, v in variables.items()]}
	raw = _request('data', q)
	df = pd.read_csv(io.StringIO(raw), sep = ';', dtype = str, keep_default_na = False)
	df = df.rename(columns = {'INDHOLD': 'value', 'TID': 'Tid'})
	val = df['value'].str.strip()
	df['value'] = pd.to_numeric(val.where(~val.isin(_missing)).str.replace(',', '.', regex = False), errors = 'raise')
	return df

def snapshot(table, variables, folder, lang = 'en'):
	""" Fetch a table and store it as a dated snapshot (see module docstring). Returns the csv path. """
	info = tableinfo(table, lang = lang)
	vintage = info['updated'][:10].replace('-', '')
	variables = resolve(table, variables, lang = lang)
	df = fetch(table, variables, lang = lang)
	os.makedirs(folder, exist_ok = True)
	stem = os.path.join(folder, f"{table}_{vintage}")
	df.to_csv(f"{stem}.csv", index = False, sep = ';')
	meta = {'table': table, 'title': info['text'], 'unit': info.get('unit'), 'updated': info['updated'],
			'downloaded': datetime.datetime.now().isoformat(timespec = 'seconds'), 'api': f"{API}/data",
			'query': variables, 'rows': len(df)}
	with open(f"{stem}.json", 'w', encoding = 'utf-8') as f:
		json.dump(meta, f, indent = 2, ensure_ascii = False)
	return f"{stem}.csv"

def vintages(table, folder):
	""" Sorted list of available snapshot vintages (YYYYMMDD strings) for a table. """
	pat = re.compile(rf"^{re.escape(table)}_(\d{{8}})\.csv$")
	return sorted(m.group(1) for f in os.listdir(folder) if (m := pat.match(f))) if os.path.isdir(folder) else []

def load(table, folder, vintage = None):
	""" Load a snapshot. vintage = None loads the latest one; otherwise give 'YYYYMMDD'. """
	v = vintages(table, folder)
	if not v:
		raise FileNotFoundError(f"No snapshot of {table} in {folder}. Download it first with statbank.snapshot.")
	vintage = v[-1] if vintage is None else str(vintage)
	if vintage not in v:
		raise FileNotFoundError(f"No snapshot {table}_{vintage}.csv in {folder}. Available: {v}")
	df = pd.read_csv(os.path.join(folder, f"{table}_{vintage}.csv"), sep = ';', dtype = str, keep_default_na = False)
	df['value'] = pd.to_numeric(df['value'].where(df['value'] != ''))
	df.attrs['vintage'] = vintage
	return df

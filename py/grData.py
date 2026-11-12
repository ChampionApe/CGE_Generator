""" Download files from DST's page "Datagrundlag til GreenREFORM".

DST publishes the GreenREFORM deliveries (IO tables, emissions, energy, waste, ...) as zip/xlsx/pdf files on one page.
The download links have the form /ext/<id>/0/national/<slug>--<type>. The id changes with every release, so files are
found by matching their slug (e.g. 'Emissioner-(zip)-2019-2022-(februar-2026)'), not by a fixed URL.

	listFiles()                       -> DataFrame with slug, type and url of every file on the page
	download(pattern, folder)         -> download files whose slug matches a regex; zips are extracted to folder/<slug>/
"""
import io, os, re, json, zipfile, datetime, urllib.request
import pandas as pd

PAGE = 'https://www.dst.dk/da/Statistik/emner/miljoe-og-energi/groent-nationalregnskab/energi-og-emissionsregnskaber/datagrundlag-til-groenreform'
_base = 'https://www.dst.dk'
_headers = {'User-Agent': 'Mozilla/5.0 (compatible; CGE_Generator data download)'}
_link = re.compile(r"""href=["'](/ext/\d+/\d+/national/([^"']+?)--(zip|xlsx|pdf))["']""", re.IGNORECASE)

def _get(url, timeout = 600):
	with urllib.request.urlopen(urllib.request.Request(url, headers = _headers), timeout = timeout) as r:
		return r.read()

def listFiles(page = PAGE):
	""" All downloadable files on the GreenREFORM page, in the order they appear (newest batches first). """
	html = _get(page).decode('utf-8', 'replace')
	rows = [{'slug': urllib.request.unquote(slug), 'type': typ.lower(), 'url': _base + href} for href, slug, typ in _link.findall(html)]
	return pd.DataFrame(rows, columns = ['slug','type','url']).drop_duplicates('url').reset_index(drop = True)

def _memberName(info):
	""" Zip files from DST store names in a DOS code page (ø shows up as ¢ when decoded as cp437); repair that. """
	name = info.filename
	if not info.flag_bits & 0x800: # not flagged as utf-8
		try:
			name = name.encode('cp437').decode('cp850')
		except (UnicodeEncodeError, UnicodeDecodeError):
			pass
	return name

def _safeExtract(data, target):
	""" Extract a zip archive, refusing absolute paths and paths that escape the target folder. """
	root = os.path.realpath(target)
	with zipfile.ZipFile(io.BytesIO(data)) as z:
		for info in z.infolist():
			if info.is_dir():
				continue
			name = _memberName(info)
			dest = os.path.realpath(os.path.join(root, name))
			if not dest.startswith(root + os.sep):
				raise ValueError(f"Unsafe path in zip archive: {name}")
			os.makedirs(os.path.dirname(dest), exist_ok = True)
			with z.open(info) as src, open(dest, 'wb') as out:
				out.write(src.read())

def download(pattern, folder, page = PAGE, first = True):
	""" Download the file(s) whose slug matches the regex 'pattern' (case-insensitive) into folder/<slug>/.
		first = True takes only the first match (the newest release on the page). A zip is extracted; other files are
		saved as they are. A _source.json file records the url and the download time. Returns the list of folders. """
	files = listFiles(page)
	hits = files[files['slug'].str.contains(pattern, case = False, regex = True)]
	if hits.empty:
		raise ValueError(f"No file on the GreenREFORM page matches '{pattern}'. Available:\n" + '\n'.join(files['slug']))
	out = []
	for _, f in (hits.head(1) if first else hits).iterrows():
		target = os.path.join(folder, f['slug'])
		os.makedirs(target, exist_ok = True)
		data = _get(f['url'])
		if f['type'] == 'zip':
			_safeExtract(data, target)
		else:
			with open(os.path.join(target, f"{f['slug']}.{f['type']}"), 'wb') as fh:
				fh.write(data)
		with open(os.path.join(target, '_source.json'), 'w', encoding = 'utf-8') as fh:
			json.dump({'page': page, 'url': f['url'], 'slug': f['slug'], 'type': f['type'],
					   'downloaded': datetime.datetime.now().isoformat(timespec = 'seconds')}, fh, indent = 2, ensure_ascii = False)
		out.append(target)
	return out

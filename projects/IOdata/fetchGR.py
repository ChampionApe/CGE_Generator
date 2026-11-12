r""" Download files from DST's "Datagrundlag til GreenREFORM" page into data/rawGR/<slug>/.

Usage:
	python projects/IOdata/fetchGR.py --list                              # show every file on the page
	python projects/IOdata/fetchGR.py "Emissioner-\(zip\)-2019-2022"     # download the newest file matching a regex
	python projects/IOdata/fetchGR.py --all "Input-Output-\(zip\)"        # download every matching file

Zips are extracted; a _source.json in each folder records the url and download time. See UPDATING_DATA.md.
"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', 'py'))
import grData

if __name__ == '__main__':
	args = sys.argv[1:]
	if not args or args[0] in ('-h', '--help'):
		sys.exit(__doc__)
	if args[0] == '--list':
		sys.stdout.reconfigure(encoding = 'utf-8')
		for _, f in grData.listFiles().iterrows():
			print(f"{f['type']:5s} {f['slug']}")
		sys.exit(0)
	first = args[0] != '--all'
	for pattern in (args if first else args[1:]):
		for folder in grData.download(pattern, os.path.join(here, 'data', 'rawGR'), first = first):
			print(os.path.relpath(folder, here))

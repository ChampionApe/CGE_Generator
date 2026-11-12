""" Download dated snapshots of the Statbank tables used in the IOdata project into data/rawDST.

Usage (from anywhere):
	python projects/IOdata/fetchDST.py              # all tables in loadIO.statbankQueries
	python projects/IOdata/fetchDST.py NABK69 MRS1  # selected tables

A snapshot is named <TABLE>_<date DST last updated the table>.csv (+ .json with the query and provenance), so
running this again only creates new files when DST has published a new version. See UPDATING_DATA.md.
"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', 'py'))
from loadIO import downloadStatbank, statbankQueries

if __name__ == '__main__':
	tables = sys.argv[1:] or list(statbankQueries)
	unknown = [t for t in tables if t not in statbankQueries]
	if unknown:
		sys.exit(f"Unknown table(s) {unknown}; add a query to loadIO.statbankQueries first. Known: {list(statbankQueries)}")
	for t, path in downloadStatbank(os.path.join(here, 'data', 'rawDST'), tables).items():
		print(f"{t}: {os.path.relpath(path, here)}")

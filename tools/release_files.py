"""The files of a release that updates need (see updates.py); used by
.github/workflows/release.yml and packaging/windows/build.ps1.

	python tools/release_files.py manifest dist/Morinus files.json
		the size and checksum of every file of the program
	python tools/release_files.py patch dist/Morinus old-files.json files.json build/patch
		copies the files that changed since an older release to build/patch/files
		and writes build/patch/deleted.iss for packaging/windows/morinus.iss
	python tools/release_files.py latest 1.6.0 dist --notes packaging/changes.md --page URL
		dist/latest.json, from the installers in dist"""

import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import sqlite3

ATLAS = 'Res/atlas.db'


def checksum(path):
	h = hashlib.sha256()
	with open(path, 'rb') as f:
		for block in iter(lambda: f.read(1 << 20), b''):
			h.update(block)
	return h.hexdigest()


def atlas_layout(path):
	"""The atlas is downloaded anew for every build and GeoNames changes daily;
	in an update it would be most of the size for a few new villages. It counts
	as changed only when its tables did."""
	db = sqlite3.connect(path)
	try:
		sql = [row[0] or '' for row in db.execute('SELECT sql FROM sqlite_master ORDER BY name')]
	finally:
		db.close()
	return hashlib.sha256('\n'.join(sql).encode()).hexdigest()


def manifest(folder):
	files = {}
	for where, dirs, names in os.walk(folder):
		for name in names:
			path = os.path.join(where, name)
			rel = os.path.relpath(path, folder).replace(os.sep, '/')
			files[rel] = atlas_layout(path) if rel == ATLAS else checksum(path)
	return dict(sorted(files.items()))


def changes(old, new):
	"""(files to bring, files to delete) from one manifest to the other."""
	return [f for f in new if old.get(f) != new[f]], [f for f in old if f not in new]


def patch(folder, old, new, out):
	changed, deleted = changes(old, new)
	if os.path.exists(out):
		shutil.rmtree(out)
	for f in changed:
		target = os.path.join(out, 'files', *f.split('/'))
		os.makedirs(os.path.dirname(target), exist_ok=True)
		shutil.copy2(os.path.join(folder, *f.split('/')), target)
	with open(os.path.join(out, 'deleted.iss'), 'w', encoding='utf-8-sig') as iss:
		iss.write('[InstallDelete]\n')
		for f in deleted:
			iss.write('Type: files; Name: "{app}\\%s"\n' % f.replace('/', '\\').replace('{', '{{'))
	return changed, deleted


def notes(text, version):
	"""The points listed under '## 1.6.0' in the list of changes."""
	m = re.search(r'^## %s\b.*?\n(.*?)(?=^## |\Z)' % re.escape(version), text, re.M | re.S)
	if m is None:
		raise SystemExit('packaging/changes.md has no section "## %s"' % version)
	items = re.split(r'^- ', m.group(1), flags=re.M)[1:]
	return [' '.join(i.split()) for i in items]


def latest(version, folder, changes_text, page, date=None):
	def entry(name):
		path = os.path.join(folder, name)
		return {'name': name, 'size': os.path.getsize(path), 'sha256': checksum(path)}
	base = 'MorinusTraditional-%s-' % version
	patches = {}
	for name in sorted(os.listdir(folder)):
		m = re.fullmatch(re.escape(base)+r'update-from-(.+)\.exe', name)
		if m:
			patches[m.group(1)] = entry(name)
	return {'version': version, 'date': date or datetime.date.today().isoformat(), 'page': page, 'notes': notes(changes_text, version),
		'windows': {'full': entry(base+'setup.exe'), 'patches': patches}}


def write(path, data):
	with open(path, 'w', encoding='utf-8') as f:
		json.dump(data, f, indent=1, ensure_ascii=False)


def read(path):
	with open(path, encoding='utf-8') as f:
		return json.load(f)


def main():
	ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	sub = ap.add_subparsers(dest='what', required=True)
	p = sub.add_parser('manifest')
	p.add_argument('folder')
	p.add_argument('out')
	p = sub.add_parser('patch')
	for a in ('folder', 'old', 'new', 'out'):
		p.add_argument(a)
	p = sub.add_parser('latest')
	p.add_argument('version')
	p.add_argument('folder')
	p.add_argument('--notes', required=True)
	p.add_argument('--page', default='')
	args = ap.parse_args()
	if args.what == 'manifest':
		write(args.out, manifest(args.folder))
	elif args.what == 'patch':
		changed, deleted = patch(args.folder, read(args.old), read(args.new), args.out)
		print('%d files changed, %d deleted' % (len(changed), len(deleted)))
	else:
		with open(args.notes, encoding='utf-8') as f:
			write(os.path.join(args.folder, 'latest.json'), latest(args.version, args.folder, f.read(), args.page))


if __name__ == '__main__':
	main()

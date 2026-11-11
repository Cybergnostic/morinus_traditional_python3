"""The Recent charts list (File menu), kept in Opts/recent.json so it survives
restarts and program updates (Opts/ is never overwritten by an update)."""

import os
import json

FILENAME = os.path.join('Opts', 'recent.json')
MAXFILES = 9		# wx.ID_FILE1 .. wx.ID_FILE9


def _key(path):
	return os.path.normcase(os.path.abspath(path))


def load(filename=None):
	"""The saved paths, most recent first (absolute, no duplicates)."""
	try:
		with open(filename or FILENAME, encoding='utf-8') as f:
			saved = json.load(f)
	except (OSError, ValueError):
		return []
	if not isinstance(saved, list):
		return []
	paths, seen = [], set()
	for path in saved:
		if not isinstance(path, str) or not path:
			continue
		key = _key(path)
		if key in seen:
			continue
		seen.add(key)
		paths.append(os.path.abspath(path))
	return paths[:MAXFILES]


def save(paths, filename=None):
	try:
		with open(filename or FILENAME, 'w', encoding='utf-8') as f:
			json.dump(list(paths)[:MAXFILES], f, indent=1, ensure_ascii=False)
	except OSError:
		pass


def added(paths, path):
	"""paths with path moved (or put) to the front."""
	key = _key(path)
	rest = [p for p in paths if _key(p) != key]
	return ([os.path.abspath(path)] + rest)[:MAXFILES]


def removed(paths, path):
	key = _key(path)
	return [p for p in paths if _key(p) != key]

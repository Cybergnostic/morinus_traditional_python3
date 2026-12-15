"""Updates of the program, without wx: is there a newer release, and which file
brings it. Every release has a latest.json (made by tools/release_files.py):

	{"version": "1.6.0", "date": "2027-01-15", "page": "https://...", "notes": ["..."],
	 "windows": {"full": FILE, "patches": {"1.5.0": FILE}}}        FILE: {"name", "size", "sha256"}

A patch holds only the files that changed since the version it is for, so an
update is a few megabytes instead of the whole program. Both are Inno Setup
installers (packaging/windows/morinus.iss). On Linux and macOS the program
only tells of the new version and opens the download page.

Only the fixed address below is asked, and files only come from that release
on GitHub, over HTTPS and with the checksum in latest.json. Nothing about the
user or the computer is sent."""

import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request

import version

REPOSITORY = 'https://github.com/Cybergnostic/morinus_traditional_python3'
LATEST = REPOSITORY+'/releases/latest/download/latest.json'
STATE = os.path.join('Opts', 'updates.json')	# the day of the last check, the version not wanted

OFF = False	# set by a private version, which the public releases would replace

_pending = None	# the installer to run when the program has closed


class UpdateError(Exception):
	pass


def number(text):
	"""'1.10.0' -> (1, 10, 0); a development version ('1.5.0-dev-ab12') counts as its release."""
	m = re.match(r'v?(\d+(?:\.\d+)*)', text)
	if m is None:
		raise ValueError(text)
	parts = [int(p) for p in m.group(1).split('.')]
	while len(parts) > 1 and parts[-1] == 0:
		parts.pop()
	return tuple(parts)


class Update:
	def __init__(self, data):
		try:
			self.version = data['version']
			number(self.version)
			self.date = str(data.get('date', ''))
			self.notes = [str(n) for n in data.get('notes', [])]
			page = data.get('page', '')
			self.page = page if isinstance(page, str) and page.startswith('https://') else REPOSITORY+'/releases/latest'
			windows = data.get('windows') or {}
			self.full = self._file(windows.get('full'))
			self.patches = {v: self._file(f) for v, f in (windows.get('patches') or {}).items()}
		except (KeyError, TypeError, ValueError, AttributeError) as exc:
			raise UpdateError('The answer about the latest version cannot be read.') from exc

	@staticmethod
	def _file(f):
		if f is None:
			return None
		if not re.fullmatch(r'[A-Za-z0-9._-]+\.exe', f['name']) or not re.fullmatch(r'[0-9a-f]{64}', f['sha256']):
			raise ValueError(f['name'])
		return {'name': f['name'], 'size': int(f['size']), 'sha256': f['sha256']}

	def newer(self, than=version.VERSION):
		return number(self.version) > number(than)

	def file(self, current=version.VERSION):
		"""The smallest file that brings this version: the patch for the current one, or the whole program."""
		return self.patches.get(current) or self.full

	def url(self, f):
		return '%s/releases/download/v%s/%s' % (REPOSITORY, self.version, f['name'])


def _open(url, timeout):
	return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Morinus'}), timeout=timeout)


def latest():
	"""The latest release (which may be the one running)."""
	try:
		with _open(LATEST, 10) as r:
			data = json.loads(r.read(1000000))
	except (OSError, ValueError) as exc:
		raise UpdateError('The latest version could not be looked up. Is there an internet connection?') from exc
	return Update(data)


def download(update, f, progress=lambda done, total: True):
	"""Downloads and checks a file of an update; returns its path, or None when
	progress(bytes done, bytes in all) returned False."""
	folder = tempfile.mkdtemp(prefix='morinus-update-')
	path = os.path.join(folder, f['name'])
	digest = hashlib.sha256()
	done = 0
	try:
		with _open(update.url(f), 30) as r, open(path, 'wb') as out:
			while True:
				block = r.read(1 << 17)
				if not block:
					break
				done += len(block)
				if done > f['size']:
					break
				digest.update(block)
				out.write(block)
				if not progress(done, f['size']):
					remove(path)
					return None
	except OSError as exc:
		remove(path)
		raise UpdateError('The update could not be downloaded. Please try again later.') from exc
	if done != f['size'] or digest.hexdigest() != f['sha256']:
		remove(path)
		raise UpdateError('The downloaded update is damaged and was deleted. Please try again later.')
	return path


def remove(path):
	try:
		os.remove(path)
		os.rmdir(os.path.dirname(path))
	except OSError:
		pass


# installing

def installable():
	"""Can the program install an update itself? (The packaged Windows program.)"""
	return sys.platform == 'win32' and bool(getattr(sys, 'frozen', False))


def command(path, folder):
	"""The installer's command line: over this copy of the program, showing only
	its progress, starting the program again at the end. A copy unpacked from
	the .zip stays one (no menu entries, no uninstaller)."""
	args = [path, '/SILENT', '/NORESTART', '/UPDATE=1', '/DIR='+folder]
	if not os.path.exists(os.path.join(folder, 'unins000.exe')):
		args.append('/PORTABLE=1')
	return args


def installAtExit(path):
	global _pending
	_pending = path


def forget():
	global _pending
	if _pending is not None:
		remove(_pending)
	_pending = None


def runPending():
	"""Called when the main loop has ended: the installer replaces the program's files."""
	if _pending is not None:
		# the program started again by the installer is a new one, not a child of this
		env = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT='1')
		subprocess.Popen(command(_pending, os.path.dirname(os.path.abspath(sys.executable))), env=env,
			cwd=os.path.dirname(_pending), close_fds=True)


# the daily check

def state():
	try:
		with open(STATE, encoding='utf-8') as f:
			data = json.load(f)
		return data if isinstance(data, dict) else {}
	except (OSError, ValueError):
		return {}


def remember(**changes):
	data = state()
	data.update(changes)
	try:
		with open(STATE, 'w', encoding='utf-8') as f:
			json.dump(data, f)
	except OSError:
		pass


def due(today=None):
	"""Once a day."""
	return not OFF and state().get('checked') != (today or datetime.date.today()).isoformat()


def wanted(update):
	return update.newer() and state().get('skipped') != update.version

"""Updates (updates.py) and the files of a release (tools/release_files.py); no display or internet required."""
import hashlib
import io
import os
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

import updates

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(updates.__file__)), 'tools'))
import release_files	# noqa: E402

SHA = '0'*64


def data(**changes):
	d = {'version': '1.10.0', 'date': '2027-01-15', 'notes': ['New'], 'page': 'https://example.org/',
		'windows': {'full': {'name': 'full.exe', 'size': 100, 'sha256': SHA}, 'patches': {'1.9.1': {'name': 'patch.exe', 'size': 10, 'sha256': SHA}}}}
	d.update(changes)
	return d


class VersionTests(unittest.TestCase):
	def test_compared_as_numbers(self):
		u = updates.Update(data())
		for older in ('1.9.1', '1.9', '1.9.1-dev-ab12'):
			self.assertTrue(u.newer(older), older)
		for other in ('1.10.0', '1.10', '1.10.1', '2.0'):
			self.assertFalse(u.newer(other), other)

	def test_patch_for_its_version_only(self):
		u = updates.Update(data())
		self.assertEqual(u.file('1.9.1')['name'], 'patch.exe')
		self.assertEqual(u.file('1.9.0')['name'], 'full.exe')
		self.assertEqual(u.url(u.file('1.9.1')), updates.REPOSITORY+'/releases/download/v1.10.0/patch.exe')

	def test_bad_answers(self):
		for bad in ({}, [], data(version='x'), data(windows={'full': {'name': '../x.exe', 'size': 1, 'sha256': SHA}}),
				data(windows={'full': {'name': 'x.exe', 'size': 1, 'sha256': ''}})):
			self.assertRaises(updates.UpdateError, updates.Update, bad)
		self.assertTrue(updates.Update(data(page='javascript:x')).page.startswith('https://github.com/'))
		self.assertIsNone(updates.Update(data(windows=None)).file())


class DownloadTests(unittest.TestCase):
	def get(self, body, size=None, progress=lambda done, total: True):
		f = {'name': 'x.exe', 'size': len(body) if size is None else size, 'sha256': hashlib.sha256(b'good').hexdigest()}
		with mock.patch.object(updates, '_open', return_value=io.BytesIO(body)):
			return updates.download(updates.Update(data()), f, progress)

	def test_checked(self):
		path = self.get(b'good')
		with open(path, 'rb') as f:
			self.assertEqual(f.read(), b'good')
		updates.remove(path)
		self.assertFalse(os.path.exists(os.path.dirname(path)))
		self.assertRaises(updates.UpdateError, self.get, b'evil')
		self.assertRaises(updates.UpdateError, self.get, b'good', 3)
		self.assertRaises(updates.UpdateError, self.get, b'good', 5)

	def test_cancelled(self):
		self.assertIsNone(self.get(b'good', progress=lambda done, total: False))

	def test_installer_command(self):
		with tempfile.TemporaryDirectory() as folder:
			self.assertIn('/PORTABLE=1', updates.command('x.exe', folder))
			open(os.path.join(folder, 'unins000.exe'), 'w').close()
			cmd = updates.command('x.exe', folder)
			self.assertNotIn('/PORTABLE=1', cmd)
			self.assertIn('/DIR='+folder, cmd)


class DailyTests(unittest.TestCase):
	def test_once_a_day_and_skipping(self):
		import datetime
		today = datetime.date(2027, 1, 15)
		with tempfile.TemporaryDirectory() as folder, mock.patch.object(updates, 'STATE', os.path.join(folder, 'u.json')):
			self.assertTrue(updates.due(today))
			updates.remember(checked='2027-01-15')
			self.assertFalse(updates.due(today))
			self.assertTrue(updates.due(today+datetime.timedelta(1)))
			u = updates.Update(data(version='99.0'))
			self.assertTrue(updates.wanted(u))
			updates.remember(skipped='99.0')
			self.assertFalse(updates.wanted(u))
			with mock.patch.object(updates, 'OFF', True):
				self.assertFalse(updates.due(today+datetime.timedelta(1)))


class ReleaseTests(unittest.TestCase):
	def write(self, folder, name, text):
		path = os.path.join(folder, *name.split('/'))
		os.makedirs(os.path.dirname(path), exist_ok=True)
		with open(path, 'w') as f:
			f.write(text)

	def test_patch_has_what_changed(self):
		with tempfile.TemporaryDirectory() as tmp:
			app, out = os.path.join(tmp, 'app'), os.path.join(tmp, 'patch')
			for name in ('a.txt', 'lib/b.txt', 'lib/c.txt'):
				self.write(app, name, name)
			os.makedirs(os.path.join(app, 'Res'))
			db = sqlite3.connect(os.path.join(app, 'Res', 'atlas.db'))
			db.execute('CREATE TABLE places (name TEXT)')
			old = release_files.manifest(app)
			self.write(app, 'lib/b.txt', 'changed')
			self.write(app, 'lib/d.txt', 'added')
			os.remove(os.path.join(app, 'lib', 'c.txt'))
			db.execute("INSERT INTO places VALUES ('Niš')")
			db.commit()
			new = release_files.manifest(app)
			changed, deleted = release_files.patch(app, old, new, out)
			self.assertEqual((changed, deleted), (['lib/b.txt', 'lib/d.txt'], ['lib/c.txt']))
			self.assertEqual(release_files.manifest(os.path.join(out, 'files')), {f: new[f] for f in changed})
			db.execute('CREATE TABLE more (x)')
			db.commit()
			db.close()
			self.assertIn('Res/atlas.db', release_files.changes(new, release_files.manifest(app))[0])

	def test_latest_is_read_by_the_program(self):
		with tempfile.TemporaryDirectory() as tmp:
			for name in ('setup', 'update-from-1.4.0', 'update-from-1.5.0'):
				self.write(tmp, 'MorinusTraditional-1.6.0-%s.exe' % name, name)
			d = release_files.latest('1.6.0', tmp, '# Changes\n\n## 1.6.0\n\n- One\n  line.\n- Two.\n\n## 1.5.0\n\n- Old.\n', '')
			self.assertEqual(d['notes'], ['One line.', 'Two.'])
			u = updates.Update(d)
			self.assertEqual(u.file('1.5.0')['name'], 'MorinusTraditional-1.6.0-update-from-1.5.0.exe')
			self.assertEqual(u.file('1.3.0')['name'], 'MorinusTraditional-1.6.0-setup.exe')

	def test_this_version_has_notes(self):
		import version
		with open(os.path.join(os.path.dirname(os.path.abspath(updates.__file__)), 'packaging', 'changes.md'), encoding='utf-8') as f:
			self.assertTrue(release_files.notes(f.read(), version.VERSION))


if __name__ == '__main__':
	unittest.main()

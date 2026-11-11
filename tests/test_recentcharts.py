import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import recentcharts


class RecentChartsTest(unittest.TestCase):
	def test_round_trip_keeps_order(self):
		with tempfile.TemporaryDirectory() as d:
			fn = os.path.join(d, 'recent.json')
			paths = [os.path.join(d, 'a.hor'), os.path.join(d, 'b.hor')]
			recentcharts.save(paths, fn)
			self.assertEqual(recentcharts.load(fn), paths)

	def test_missing_or_bad_file_is_empty(self):
		with tempfile.TemporaryDirectory() as d:
			fn = os.path.join(d, 'recent.json')
			self.assertEqual(recentcharts.load(fn), [])
			with open(fn, 'w') as f:
				f.write('{not json')
			self.assertEqual(recentcharts.load(fn), [])
			with open(fn, 'w') as f:
				f.write('{"a": 1}')
			self.assertEqual(recentcharts.load(fn), [])

	def test_load_drops_duplicates_and_junk_and_limits(self):
		with tempfile.TemporaryDirectory() as d:
			fn = os.path.join(d, 'recent.json')
			a = os.path.join(d, 'a.hor')
			many = [os.path.join(d, '%d.hor' % i) for i in range(20)]
			recentcharts.save([a, 3, '', a] + many, fn)
			# save keeps at most MAXFILES entries as given; load cleans them
			self.assertEqual(recentcharts.load(fn)[0], a)
			self.assertEqual(len(set(recentcharts.load(fn))), len(recentcharts.load(fn)))
			self.assertLessEqual(len(recentcharts.load(fn)), recentcharts.MAXFILES)

	def test_added_moves_to_front(self):
		a, b = os.path.abspath('a.hor'), os.path.abspath('b.hor')
		self.assertEqual(recentcharts.added([a, b], b), [b, a])
		self.assertEqual(recentcharts.removed([a, b], a), [b])


if __name__ == '__main__':
	unittest.main()

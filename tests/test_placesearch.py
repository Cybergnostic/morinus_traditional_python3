"""The place search's lists (placesearch.py); no display or atlas required."""
import unittest
from unittest import mock

import placesearch as ps

NIS = ('Niš', 21.90333, 43.32472, 'RS', 'Central Serbia, Serbia', 194, 1.0)
NISKA = ('Niška Banja', 22.00611, 43.29333, 'RS', 'Central Serbia, Serbia', 248, 1.0)


class PlaceSearchTests(unittest.TestCase):
	def test_forms(self):
		p = ps.found(('Quito', -78.52495, -0.22985, 'EC', 'Pichincha, Ecuador', -5, -5.0))
		self.assertEqual(p[:5], ('Quito', '78W31', '00S13', '-5:00', '0'))
		self.assertEqual(ps.parse('138E05'), (138, 5, 'E'))
		self.assertAlmostEqual(ps.degrees('78W30'), -78.5)
		self.assertEqual(ps.zonetext(5.75), '+5:45')
		self.assertEqual(ps.zonetext(-3.5), '-3:30')
		self.assertEqual(ps.coordinates(p), '0°13′ S  78°31′ W')

	def test_own_places_first_and_once(self):
		own = [ps.Place('Nis, SRB', '21E55', '43N20', '+1:00', '200', 'Central Serbia, Serbia', True)]
		res = ps.search(own, 'nis', lambda q: [NIS, NISKA])
		self.assertEqual([(p.name, p.saved) for p in res], [('Nis, SRB', True), ('Niška Banja', False)])

	def test_matching(self):
		own = [ps.Place(n, '1E00', '1N00', '+0:00', '0', r, True) for n, r in (('New York', 'New York, United States'), ('York', 'England, United Kingdom'), ('Yorkton', ''))]
		names = lambda q: [p.name for p in ps.matching(own, q)]
		self.assertEqual(names('york'), ['New York', 'York', 'Yorkton'])
		self.assertEqual(names('york, united k'), ['York', 'Yorkton'])
		self.assertEqual(names('ork'), [])

	def test_add_once(self):
		places, p = ps.add([], ps.found(NIS))
		self.assertTrue(p.saved)
		self.assertIs(ps.add(places, ps.found(NIS))[0], places)
		self.assertEqual([q.name for q in ps.add(places, ps.found(('Bor', 22.1, 44.1, 'RS', '', 380, 1.0)))[0]], ['Bor', 'Niš'])

	def test_saved_list(self):
		rec = lambda *a: mock.Mock(**dict(zip(('lon', 'lat', 'tz', 'alt'), a[1:])), **{'name': None})
		recs = []
		for a in (('', '00E00', '00N00', '+0:00', '0'), ('Niš', '21E54', '43N19', '+1:00', '192'), ('Niš', '21E54', '43N19', '+1:00', '195'), ('Bad', 'x', 'y', '+1:00', '0')):
			r = rec(*a)
			r.name = a[0]
			recs.append(r)
		with mock.patch.object(ps.placedb, 'PlaceDB') as db, mock.patch.object(ps.atlas, 'region', return_value=''):
			db.return_value.placedb = recs
			self.assertEqual([p[:5] for p in ps.load()], [('Niš', '21E54', '43N19', '+1:00', '192')])


if __name__ == '__main__':
	unittest.main()

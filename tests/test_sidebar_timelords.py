"""The sidebar's Time lords at a solar return: the age and the firdaria change
at the solar return in which they begin, as in the Firdaria table (a calendar
year of 365.2425 days left the age a hair short of whole, a year behind)."""
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

try:
	import astrology
except ImportError:
	astrology = None


@unittest.skipIf(astrology is None, 'Swiss Ephemeris extension not built')
class SolarReturnTimeLords(unittest.TestCase):
	@classmethod
	def setUpClass(cls):
		import options
		import chart
		import returnslist
		import sidebar
		cls.chart, cls.returnslist, cls.sidebar = chart, returnslist, sidebar
		place = chart.Place('Sarajevo', 18, 25, 0, True, 43, 52, 0, True, 500)
		t = chart.Time(1987, 6, 1, 10, 10, 0, False, chart.Time.GREGORIAN, chart.Time.ZONE, True, 1, 0, True, place)
		cls.radix = chart.Chart('test', False, t, place, chart.Chart.RADIX, '', options.Options())

	def lords(self, year):
		S = self.sidebar.Sidebar

		class Fake:
			head = lambda self, x: '\n[%s] ' % x
			rows = lambda self, pairs: ' | '.join('%s=%s' % p for p in pairs)
			firdariaNow = S.firdariaNow
		sr = self.returnslist.return_chart(self.returnslist.solar_return(self.radix, year), self.radix, self.chart.Chart.SOLAR)
		f = Fake()
		f.radix, f.chart, f.analysis = self.radix, sr, None
		return re.sub('<[^>]+>', ' ', S.lordsHtml(f))

	def test_day_chart_enters_saturn_at_the_fortieth_solar_return(self):
		self.assertTrue(self.radix.isDaySect())
		text = self.lords(2027)
		self.assertIn('age 40', text)
		self.assertIn('Period=Saturn (11 years) | Sub-period=Saturn', text)
		self.assertIn('Ruler of the age=Sun (22-40 years)', text)

	def test_year_before_is_still_moon(self):
		text = self.lords(2026)
		self.assertIn('age 39', text)
		self.assertIn('Period=Moon (9 years)', text)

	def test_ptolemy_age_follows_the_solar_return(self):
		self.assertIn('Ruler of the age=Mars (41-55 years)', self.lords(2028))


if __name__ == '__main__':
	unittest.main()

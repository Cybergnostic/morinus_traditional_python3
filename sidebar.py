"""The sidebar of the main window, beside the chart: the Planet tab (position,
motion, conditions, dignities and aspects of the planet chosen, or clicked in
the chart), the Chart tab (sect, angles, lots, rulers of the day and hour) and
the Time lords tab (profection, firdaria, zodiacal releasing and decennials of
today)."""

import i18n
import datetime
import json
import wx
import wx.html
import chart
import planets
import houses
import fortune
import firdaria
import lotswnd
import mtexts
import tradoptions
import traditional
import zodiacalreleasing
import decennials
import multiwheel_highlight
import returnslist

WIDTH = 310
MIN_WIDTH = 250
MAX_WIDTH = 560
MIN_CHART_WIDTH = 300
MIN_READABLE = 200	# never narrower than this, even in a narrow window
GRIP_WIDTH = 7


def fit_width(total, preferred):
	"""Clamp width while preserving chart space in narrow windows."""
	total = max(0, int(total))
	return min(max(MIN_WIDTH, int(preferred)), MAX_WIDTH, max(MIN_READABLE, total - MIN_CHART_WIDTH))


P = planets.Planets
NAMES = ('Saturn', 'Jupiter', 'Mars', 'Sun', 'Venus', 'Mercury', 'Moon', 'North Node', 'South Node')
SIGNS = ('Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo', 'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces')
ASPECTS = {chart.Chart.CONIUNCTIO: 'Conjunction', chart.Chart.SEXTIL: 'Sextile', chart.Chart.QUADRAT: 'Square', chart.Chart.TRIGON: 'Trine', chart.Chart.OPPOSITIO: 'Opposition'}
TRIPLS = (0, 3, 1, 2, 0, 3, 1, 2, 0, 3, 1, 2)	# fire, earth, air, water (as almutens.py)


def signname(i):
	return mtexts.txtscommon.get(SIGNS[i], SIGNS[i])


def planetname(i):
	return mtexts.txtscommon.get(NAMES[i], NAMES[i]) if i < 7 else i18n.tr(NAMES[i])


def pos(lon):
	"""12°22′ Pisces"""
	d = lon % 30.0
	deg, minute = int(d), int(round((d - int(d)) * 60.0))
	if minute == 60:
		deg, minute = deg + 1, 0
	return '%d°%02d′ %s' % (deg, minute, signname(int(lon // 30.0) % 12))


def rulers(opts, lon, night):
	"""The rulers of a degree: (domicile, exaltation, triplicity (by sect), participating, term, face); -1 for none."""
	sign, deg = int(lon // 30.0) % 12, lon % 30.0
	dom = next((p for p in range(7) if opts.dignities[p][0][sign]), -1)
	exa = next((p for p in range(7) if opts.dignities[p][1][sign]), -1)
	trip = [p if 0 <= p < 7 else -1 for p in opts.trips[opts.seltrip][TRIPLS[sign]]]	# 7: none
	total, term = 0.0, -1
	for pl, width in opts.terms[opts.selterm][sign]:
		total += width
		if total > deg:
			term = pl
			break
	face = opts.decans[opts.seldecan][sign][min(int(deg // 10), 2)]
	return dom, exa, trip[1] if night else trip[0], trip[2], term, face


def jdstr(chrt, jd):
	return zodiacalreleasing.datestr(chrt, jd)


class Sidebar(wx.Panel):

	def __init__(self, parent, on_resize=None):
		wx.Panel.__init__(self, parent, -1, size=(WIDTH, -1))
		self.chart = None
		self.key = None
		self.planet = P.SUN
		self.on_resize = on_resize
		self._drag_origin = None
		self.grip = wx.Panel(self, -1, size=(GRIP_WIDTH, -1))
		self.grip.SetMinSize((GRIP_WIDTH, -1))
		self.grip.SetBackgroundColour(wx.SystemSettings.GetColour(wx.SYS_COLOUR_3DFACE))
		self.grip.SetToolTip(i18n.tr('Drag the divider to resize the sidebar'))
		self.grip.SetCursor(wx.Cursor(wx.CURSOR_SIZEWE))
		self.grip.Bind(wx.EVT_PAINT, self.onGripPaint)
		self.grip.Bind(wx.EVT_LEFT_DOWN, self.onGripDown)
		self.grip.Bind(wx.EVT_LEFT_UP, self.onGripUp)
		self.grip.Bind(wx.EVT_MOTION, self.onGripMove)
		self.grip.Bind(wx.EVT_MOUSE_CAPTURE_LOST, self.onGripLost)
		self.book = wx.Notebook(self, -1)
		self.pages = []
		for title in ('Planet', 'Chart', 'Time lords'):
			page = wx.Panel(self.book)
			vs = wx.BoxSizer(wx.VERTICAL)
			if title == 'Planet':
				self.choice = wx.Choice(page, -1, choices=[planetname(i) for i in range(len(NAMES))])
				self.choice.SetToolTip(i18n.tr('The planet shown; clicking a planet in the chart chooses it too'))
				self.choice.Bind(wx.EVT_CHOICE, lambda e: self.select(self.choice.GetSelection()))
				self.choice.SetMinSize((-1, self.choice.GetBestSize().height))
				vs.Add(self.choice, 0, wx.EXPAND | wx.ALL, 4)
			html = wx.html.HtmlWindow(page, -1, style=wx.html.HW_SCROLLBAR_AUTO)
			html.SetStandardFonts(10)
			vs.Add(html, 1, wx.EXPAND)
			page.SetSizer(vs)
			self.book.AddPage(page, i18n.tr(title))
			self.pages.append(html)
		s = wx.BoxSizer(wx.HORIZONTAL)
		s.Add(self.grip, 0, wx.EXPAND)
		s.Add(self.book, 1, wx.EXPAND)
		self.SetSizer(s)
		# Windows does not always lay out the notebook's pages when the panel is
		# sized from outside (the planet choice was left 6 pixels high)
		self.Bind(wx.EVT_SIZE, self.onSize)
		self.Bind(wx.EVT_SHOW, self.onSize)

	def onSize(self, event):
		event.Skip()
		wx.CallAfter(self.relayout)

	def relayout(self):
		if self:
			self.Layout()
			for i in range(self.book.GetPageCount()):
				self.book.GetPage(i).Layout()
			# and the planet choice at its full height, whatever the page did
			best = self.choice.GetBestSize().height
			if self.choice.GetSize().height < best:
				self.choice.SetSize((max(self.choice.GetSize().width, self.book.GetPage(0).GetClientSize().width - 8), best))

	def onGripPaint(self, event):
		dc = wx.PaintDC(self.grip)
		dc.SetPen(wx.Pen(wx.SystemSettings.GetColour(wx.SYS_COLOUR_3DSHADOW)))
		x = self.grip.GetClientSize().width // 2
		y = self.grip.GetClientSize().height // 2
		dc.DrawLine(x, max(0, y - 18), x, y + 18)

	def onGripDown(self, event):
		if self.on_resize is None:
			return
		self._drag_origin = (self.grip.ClientToScreen(event.GetPosition()).x, self.GetSize().width)
		self._requested_width = self.GetSize().width
		self.grip.CaptureMouse()

	def onGripMove(self, event):
		if self._drag_origin is None or not event.LeftIsDown():
			return
		x, width = self._drag_origin
		self._requested_width = width + x - self.grip.ClientToScreen(event.GetPosition()).x
		self.on_resize(self._requested_width, False)

	def onGripUp(self, event):
		if self._drag_origin is None:
			return
		self._drag_origin = None
		if self.grip.HasCapture():
			self.grip.ReleaseMouse()
		if self.on_resize is not None:
			self.on_resize(self._requested_width, True)

	def onGripLost(self, event):
		self._drag_origin = None

	def setChart(self, chrt, radix=None):
		"""Shows a chart; recalculates only when it or its settings changed. With
		radix (a return, transit... of it) the time lords are the radix's at the
		time of chrt, otherwise the chart's of today."""
		o = chrt.options
		self.radix = radix
		key = (id(chrt), id(radix), chrt.time.jd, chrt.houses.ascmc[houses.Houses.ASC], o.meannode, o.ayanamsha, o.seltrip, o.selterm, o.seldecan,
			o.isfirbonatti, json.dumps(tradoptions.values(), sort_keys=True))
		if key == self.key:
			return
		self.key, self.chart = key, chrt
		try:
			self.analysis = traditional.analyse(chrt)
		except Exception:	# traditional.NotAvailable, or an unusual chart
			self.analysis = None
		self.night = lotswnd.LotsWnd.isNightChart(chrt)
		self.showPlanet()
		self.pages[1].SetPage(self.page(self.chartHtml()))
		self.pages[2].SetPage(self.page(self.lordsHtml()))

	def select(self, planet):
		"""Shows a planet (an index of planets.Planets) in the Planet tab."""
		if planet is None or not 0 <= planet < len(NAMES):
			return
		self.planet = planet
		if self.chart is not None:
			self.showPlanet()
			self.book.SetSelection(0)

	def showPlanet(self):
		self.choice.SetSelection(self.planet)
		self.pages[0].SetPage(self.page(self.planetHtml(self.planet)))

	# html

	def page(self, body):
		c = lambda i: wx.SystemSettings.GetColour(i).GetAsString(wx.C2S_HTML_SYNTAX)
		self.grey = c(wx.SYS_COLOUR_GRAYTEXT)
		body = body.replace('$GREY', self.grey).replace('$SECTION', c(wx.SYS_COLOUR_HIGHLIGHT))
		return ('<html><body bgcolor="%s" text="%s">'
			'<table width="100%%" cellspacing="0" cellpadding="8"><tr><td>%s</td></tr></table>'
			'</body></html>') % (c(wx.SYS_COLOUR_WINDOW), c(wx.SYS_COLOUR_WINDOWTEXT), body)

	@staticmethod
	def rows(pairs):
		return '<table cellspacing="0" cellpadding="4" width="100%">' + ''.join(
			'<tr><td valign="top" width="42%%"><font color="$GREY">%s</font></td><td valign="top">%s</td></tr>' % (i18n.tr(k), i18n.tr(v)) for k, v in pairs if v) + '</table>'

	@staticmethod
	def head(text):
		return '<p><font color="$SECTION"><b>%s</b></font></p>' % i18n.tr(text)

	def planetHtml(self, i):
		h = self.chart
		pl = h.planets.planets[i]
		lon, speed = pl.data[planets.Planet.LON], pl.data[planets.Planet.SPLON]
		ascsign = int(h.houses.ascmc[houses.Houses.ASC] // 30.0)
		house = (int(lon // 30.0) - ascsign) % 12 + 1
		out = ['<font size="+2"><b>%s</b></font><p>%s<br><font color="$GREY">%s</font></p>' % (planetname(i), pos(lon), i18n.tr('House %d (whole sign)') % house)]
		pairs = [('Motion', i18n.tr('%s, %.2f° a day') % (i18n.tr('retrograde' if speed < 0 else 'direct'), abs(speed)))]
		rep = None
		if self.analysis is not None and i < 7:
			rep = next((r for r in self.analysis.reports if r.planet.name == NAMES[i]), None)
		if rep is not None:
			p = rep.planet
			pairs = [('Motion', i18n.tr('%s, %s, %.2f° a day') % (i18n.tr('retrograde' if p.retrograde else 'direct'), i18n.tr(rep.speed_class), abs(p.speed_long))),
				('Station', {'first': 'first (turning retrograde)', 'second': 'second (turning direct)'}.get(p.station or '')),
				('Sect', i18n.tr('%s planet, %s') % (i18n.tr(rep.sect_planet), i18n.tr('in sect' if rep.in_sect else 'out of sect'))),
				('Hayz', ', '.join(i18n.tr(t) for t, on in (('hayz', rep.hayz), ('halb', rep.halb)) if on) or '-'),
				('Orientation', None if p.name == 'Sun' else ('oriental' if rep.oriental else 'occidental')),
				('Phase', traditional_phase(rep)),
				('Latitude', {'north_strengthening': 'north, strengthening', 'south_weakening': 'south, weakening'}.get(rep.latitude_condition, 'on the ecliptic')),
				('Joy', 'in its joy' if rep.is_in_planetary_joy else None),
				('Via Combusta', 'yes' if rep.is_in_via_combusta else None)]
		out.append(self.rows(pairs))
		if i < 7:
			o = h.options
			sign = int(lon // 30.0) % 12
			r = rulers(o, lon, self.night)
			mark = lambda p: ('<b>%s</b> ✓' % planetname(p)) if p == i else (planetname(p) if p >= 0 else '-')
			out.append(self.head('Essential dignities'))
			own = [n for n, p in zip(('domicile', 'exaltation', 'triplicity', 'participating triplicity', 'term', 'face'), r) if p == i]
			debil = [n for n, on in (('detriment', o.dignities[i][0][(sign + 6) % 12]), ('fall', o.dignities[i][1][(sign + 6) % 12])) if on]
			out.append(self.rows([('Domicile', mark(r[0])), ('Exaltation', mark(r[1])), (i18n.tr('Triplicity (%s)') % i18n.tr('night' if self.night else 'day'), mark(r[2])),
				('Participating', mark(r[3]) if r[3] >= 0 else None), ('Term', mark(r[4])), ('Face', mark(r[5])),
				('', i18n.tr('In its %s') % ', '.join(i18n.tr(n) for n in own + debil) if own or debil else 'Peregrine')]))
		asps = []
		for j in range(len(NAMES)):
			if j == i:
				continue
			a = h.aspmatrix[max(i, j)][min(i, j)]
			if a.typ in ASPECTS:
				asps.append((a.aspdif, '%s %s' % (i18n.tr(ASPECTS[a.typ]), planetname(j)), '%.2f°%s' % (a.aspdif, i18n.tr(', applying') if a.appl else '')))
		if asps:
			out.append(self.head('Aspects'))
			out.append(self.rows([(t, d) for orb, t, d in sorted(asps)]))
		return ''.join(out)

	def chartHtml(self):
		h = self.chart
		asc, mc = h.houses.ascmc[houses.Houses.ASC], h.houses.ascmc[houses.Houses.MC]
		lof = h.fortune.fortune[fortune.Fortune.LON]
		spirit = zodiacalreleasing.lot_longitude(h, zodiacalreleasing.SPIRIT)
		r = rulers(h.options, asc, self.night)
		pairs = [('Sect', 'Night chart' if self.night else 'Day chart'), ('Ascendant', pos(asc)), ('Lord of the Ascendant', planetname(r[0])),
			('Midheaven', pos(mc)), ('Lot of Fortune', pos(lof)), ('Lot of Spirit', pos(spirit))]
		if self.analysis is not None:
			t = self.analysis.technical
			pairs += [('Ruler of the day', i18n.tr(t.day_ruler)), ('Ruler of the hour', i18n.tr(t.hour_ruler) or '- (no sunrise or sunset)'),
				('Sunrise / sunset', '%s / %s' % tuple(x.strftime('%H:%M') if x else i18n.tr('none') for x in (t.solar.sunrise_local, t.solar.sunset_local)))]
			moon = next((x for x in self.analysis.reports if x.planet.name == 'Moon'), None)
			if moon is not None:
				pairs.append(('Moon void of course', 'yes' if moon.is_void_of_course else 'no'))
		return self.rows(pairs)

	def lordsHtml(self):
		h = self.radix or self.chart
		now = self.chart.time.jd if self.radix else zodiacalreleasing.now()
		if now < h.time.jd:
			return '<p>%s</p>' % i18n.tr('Before the birth: no time lords.')
		# the profection year (and the age in completed years) changes at the
		# exact solar return; dividing by a calendar year left the age a hair
		# short of whole at a solar return, one year behind
		sidereal = h.options.ayanamsha != 0
		year = multiwheel_highlight.solar_year_at(h, now)
		age = year - h.time.origyear if year is not None else (now - h.time.jd) / 365.2422
		out = ['<p>%s %s: %s</p>' % (i18n.tr('Of the radix at this chart,' if self.radix else 'Today,'), jdstr(h, now), i18n.tr('age %d') % int(age))]
		annual = multiwheel_highlight.annual_profection(h, year, sidereal) if year is not None else None
		if annual is not None:
			prof = annual[0]
		else:
			prof = (multiwheel_highlight.asc_sign(h, sidereal) + int(age)) % 12
		night = lotswnd.LotsWnd.isNightChart(h)
		lord = rulers(h.options, prof * 30.0, night)[0]
		out.append(self.head('Annual profection'))
		pairs = [('Ascendant profected to', signname(prof)), ('Lord of the year', planetname(lord))]
		solar = None
		found, source = multiwheel_highlight.participators(h, prof, None, sidereal)
		if not found and year is not None:
			try:
				solar = returnslist.return_chart(returnslist.solar_return(h, year), h, chart.Chart.SOLAR)
				found, source = multiwheel_highlight.participators(h, prof, solar, sidereal)
			except Exception:
				pass
		pairs.append(('Participators', '%s (%s)' % (', '.join(planetname(p) for p in found), i18n.tr('natal' if source == 'natal' else 'solar return'))
			if found else i18n.tr('none')))
		out.append(self.rows(pairs))
		pl, first, last = multiwheel_highlight.ptolemaic_age(int(age))
		out.append(self.head("Ptolemy's age"))
		out.append(self.rows([("Ruler of the age", '%s (%s)' % (planetname(pl), (i18n.tr('%d-%d years') % (first, last)) if last is not None else (i18n.tr('from %d years') % first)))]))
		fir = self.firdariaNow(h, night, now)
		if fir:
			out.append(self.head('Firdaria'))
			out.append(self.rows(fir))
		for lot in (zodiacalreleasing.FORTUNE, zodiacalreleasing.SPIRIT):
			first, periods = zodiacalreleasing.releasing(h, lot, max(int(age) + 2, 1))
			cur = [p for p in periods if p.start <= now < p.end]
			if cur:
				out.append(self.head('Zodiacal releasing from ' + zodiacalreleasing.LOTNAMES[lot]))
				out.append(self.rows([(i18n.tr('Level %d') % p.level, i18n.tr('%s (%s, until %s)%s') % (signname(p.sign), planetname(rulers(h.options, p.sign * 30.0, night)[0]),
					jdstr(h, p.end), i18n.tr(', loosing of the bond') if p.loosing else '')) for p in cur]))
		seq, periods = decennials.decennials(h, max(int(age) + 2, 1))
		cur = [p for p in periods if p.start <= now < p.end]
		if cur:
			out.append(self.head('Decennials'))
			out.append(self.rows([(i18n.tr('Level %d') % p.level, i18n.tr('%s (until %s)') % (planetname(p.planet), jdstr(h, p.end))) for p in cur]))
		out.append('<p><font color="$GREY" size="-1">%s</font></p>' % i18n.tr('Profection by whole signs from the Ascendant; the tables (Tables menu) give the full periods.'))
		return ''.join(out)

	def firdariaNow(self, h, night, jd):
		"""The firdaria period and sub-period of chart h at jd: the same calendar
		periods as the Firdaria table and the multi-wheel (from the birthday,
		in calendar years), with Morinus's sequences."""
		import astrology
		y, m, d, hours = astrology.swe_revjul(jd, astrology.SE_GREG_CAL)
		when = datetime.datetime(y, m, d) + datetime.timedelta(hours=hours)
		found = multiwheel_highlight.at_firdaria(h, when)
		if not found:
			return None
		planet, sub = found
		f = firdaria.Firdaria(h.time.origyear, h.time.origmonth, h.time.origday, h.options, not night)
		seq = f.dailyplanetaryyears if f.isdaily else f.nightlyplanetaryyearsbonatti if h.options.isfirbonatti else f.nightlyplanetaryyearsalbiruni
		years = dict(seq)[planet]
		pairs = [('Period', i18n.tr('%s (%d years)') % (planetname(planet), years))]
		if sub is not None:
			pairs.append(('Sub-period', planetname(sub)))
		return pairs

def traditional_phase(rep):
	"""The synodic phase, 'Under beams (west) (superior)', with its label and group translated."""
	from hor_tools import output as hout
	text = hout._format_synodic(rep)
	if not text:
		return None
	label, _, group = text.rpartition(' (')
	return '%s (%s)' % (i18n.tr(label), i18n.tr(group.rstrip(')')))

"""Places for the place search (placesdlg), without wx: the user's own list
(Res/placedb.dat) and the results of the atlas and of GeoNames in one form."""

import collections

import atlas
import placedb
import util

# name; degrees and minutes as the place list writes them ('21E54', '43N19');
# zone, the standard offset from GMT ('+1:00'); altitude in metres (text);
# region, 'region, country', for telling places of one name apart; saved: in
# the user's own list
Place = collections.namedtuple('Place', 'name lon lat zone alt region saved')

SIGNS = {'E': 1, 'W': -1, 'N': 1, 'S': -1}


def parse(text):
	"""(degrees, minutes, direction) of '21E54'."""
	for i, c in enumerate(text):
		if c in SIGNS:
			return int(text[:i]), int(text[i+1:]), c
	raise ValueError(text)


def degrees(text):
	d, m, c = parse(text)
	return (d + m/60.0)*SIGNS[c]


def compose(d, m, direction):
	return '%02d%s%02d' % (d, direction, m)


def _angle(value, positive, negative):
	d, m, s = util.decToDeg(abs(value))
	return compose(d, m, positive if value >= 0.0 else negative)


def zonetext(hours):
	"""5.5 -> '+5:30'"""
	minutes = int(round(abs(hours)*60.0))
	return '%s%d:%02d' % (('-' if hours < 0.0 else '+',)+divmod(minutes, 60))


def found(it):
	"""Place of a tuple of atlas.search."""
	name, lon, lat, cc, region, alt, offset = it
	return Place(name, _angle(lon, 'E', 'W'), _angle(lat, 'N', 'S'), zonetext(offset), str(max(0, int(alt))), region, False)


def _town(name):
	"""Search key of a name without the country code of Morinus's own list ('Bern, SUI')."""
	return atlas.normalize(name.partition(',')[0])


def load():
	"""The user's own places, by name."""
	db = placedb.PlaceDB()
	db.read()
	places, seen = [], set()
	for r in db.placedb:
		# Morinus added a place again each time its altitude differed
		key = (r.name.strip(), r.lon, r.lat, r.tz)
		if key in seen:
			continue
		seen.add(key)
		try:
			lon, lat = degrees(r.lon), degrees(r.lat)
		except ValueError:
			continue
		if r.name.strip():
			places.append(Place(r.name, r.lon, r.lat, r.tz, r.alt, atlas.region(_town(r.name), lat, lon), True))
	return sort(places)


def save(places):
	db = placedb.PlaceDB()
	for p in sort(places):
		db.add(p.name, p.lon, p.lat, p.zone, p.alt)
	db.write()


def sort(places):
	return sorted(places, key=lambda p: atlas.normalize(p.name))


def same(a, b):
	"""The same place (a minute or two apart, as old and new lists round)?"""
	return (_town(a.name) == _town(b.name)
		and abs(degrees(a.lon)-degrees(b.lon)) < 0.05 and abs(degrees(a.lat)-degrees(b.lat)) < 0.05)


def add(places, place):
	"""places with place in it, once; returns (places, the place in the list)."""
	place = place._replace(saved=True)
	for p in places:
		if p[:5] == place[:5]:
			return places, p
	return sort(places+[place]), place


def matching(places, query):
	"""The own places a search shows: the name starts with the query, or a
	later word of it does; after a comma, the region or country as in the atlas."""
	name, _, where = query.partition(',')
	key, where = atlas.normalize(name), atlas.normalize(where)
	res = []
	for p in places:
		n = atlas.normalize(p.name)
		if not (n.startswith(key) or ' '+key in n):
			continue
		if len(where) > 2 and p.region and not any(atlas.normalize(r).startswith(where) for r in p.region.split(',')):
			continue
		res.append(p)
	return res


def search(places, query, lookup=None):
	"""Own places first, then those of the atlas that are not among them."""
	own = matching(places, query)
	others = [found(it) for it in (lookup or atlas.search)(query)]
	return own+[p for p in others if not any(same(p, o) for o in own)]


def coordinates(p):
	"""43°19′ N  21°54′ E"""
	return '%d°%02d′ %s  %d°%02d′ %s' % (parse(p.lat)+parse(p.lon))

# Recovered from morinus.exe (Morinus 6.2, March 2014) by decompiling its Python 2.7
# bytecode; verified against the original bytecode. Original comments are not recoverable.
import json
import urllib.request
import urllib.parse
import urllib.error
import atlas
import auto_timezone

class Geonames:
    NAME, LON, LAT, COUNTRYCODE, COUNTRYNAME, ALTITUDE, GMTOFFS = list(range(0, 7))
    username = 'morinastro'
    langs = ('en', 'ru', 'fr', 'en')	# Serbian: the English names (Latin script)

    def __init__(self, city, maxnum, langid):
        self.city = city
        self.maxnum = maxnum
        self.langid = langid
        self.li = None
        return

    def fetch_values_from_page(self, url, params, key):
        url = url % urllib.parse.urlencode(params)
        try:
            page = urllib.request.urlopen(url, timeout=10)
            doc = json.loads(page.read())
            values = doc.get(key, None)
        except Exception as e:
            values = None

        return values

    def get_basic_info(self, city):
        url = 'http://api.geonames.org/searchJSON?%s'
        params = {'username': Geonames.username, 
           'lang': Geonames.langs[self.langid], 
           'q': city, 
           'featureClass': 'P', 
           'maxRows': self.maxnum}
        return self.fetch_values_from_page(url, params, 'geonames')

    def get_gmt_offset(self, longitude, latitude):
        url = 'http://api.geonames.org/timezoneJSON?%s'
        params = {'username': Geonames.username, 
           'lng': longitude, 
           'lat': latitude}
        return self.fetch_values_from_page(url, params, 'rawOffset')

    def get_elevation(self, longitude, latitude):
        url = 'http://api.geonames.org/astergdemJSON?%s'
        params = {'username': Geonames.username, 
           'lng': longitude, 
           'lat': latitude}
        return self.fetch_values_from_page(url, params, 'astergdem')

    def get_location_info(self):
        """Fills in self.li; None if GeoNames could not be asked. The service has
        separate requests for the offset and the elevation of every place, so the
        offset comes from the zone borders here and the elevation is asked for only when a place is chosen."""
        info = self.get_basic_info(self.city)
        if info is None:
            return None
        self.li = []
        for it in info:
            lon, lat = float(it.get('lng', 0)), float(it.get('lat', 0))
            region = ', '.join(t for t in (it.get('adminName1', ''), it.get('countryName', '')) if t)
            try:
                offset = atlas.standard_offset(auto_timezone.zone_name(lat, lon))
            except auto_timezone.TimezoneLookupError:
                offset = self.get_gmt_offset(lon, lat) or 0.0
            self.li.append((it.get('name', ''), lon, lat, it.get('countryCode', ''), region, 0, offset))

        return self.li

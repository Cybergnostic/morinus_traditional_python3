import importlib.util
import sys
import types
import unittest
from unittest.mock import patch

from auto_timezone import AmbiguousTimeError, TimezoneLookupError, needs_confirmation, resolve_timezone


class FakeFinder:
    zone = "Europe/Belgrade"

    def __init__(self, **kwargs):
        pass

    def timezone_at(self, **kwargs):
        return self.zone


class DublinFinder(FakeFinder):
    zone = "Europe/Dublin"


class SeaFinder(FakeFinder):
    zone = "Etc/GMT+2"


def finder(cls):
    """Stand in for the timezonefinder package (installed or not)."""
    return patch.dict(sys.modules, {"timezonefinder": types.SimpleNamespace(TimezoneFinder=cls)})


class AutoTimezoneTests(unittest.TestCase):
    def test_winter_and_summer(self):
        with finder(FakeFinder):
            self.assertEqual(resolve_timezone(1988, 1, 15, 12, 0, 0, 43.32, 21.9)[1:3], (60, False))
            self.assertEqual(resolve_timezone(1988, 6, 8, 19, 15, 0, 43.32, 21.9)[1:3], (60, True))

    def test_nonexistent_time_rejected(self):
        with finder(FakeFinder):
            with self.assertRaises(TimezoneLookupError):
                resolve_timezone(2026, 3, 29, 2, 30, 0, 43.32, 21.9)

    def test_ambiguous_time_rejected(self):
        with finder(FakeFinder):
            with self.assertRaises(TimezoneLookupError):
                resolve_timezone(2026, 10, 25, 2, 30, 0, 43.32, 21.9)

    def test_ambiguous_time_has_both_answers(self):
        with finder(FakeFinder), self.assertRaises(AmbiguousTimeError) as caught:
            resolve_timezone(2026, 10, 25, 2, 30, 0, 43.32, 21.9)
        self.assertEqual(caught.exception.summer[1:3], (60, True))
        self.assertEqual(caught.exception.standard[1:3], (60, False))

    def test_asks_only_when_doubtful(self):
        with finder(FakeFinder):
            for year, asks in ((1945, True), (1969, True), (1970, False), (1988, False), (2026, False)):
                self.assertEqual(needs_confirmation(resolve_timezone(year, 6, 8, 12, 0, 0, 43.32, 21.9), year), asks, year)
        with finder(DublinFinder):
            self.assertFalse(needs_confirmation(resolve_timezone(2020, 7, 15, 12, 0, 0, 53.35, -6.26), 2020))
        with finder(SeaFinder):
            self.assertTrue(needs_confirmation(resolve_timezone(2000, 1, 1, 12, 0, 0, 0.0, -30.0), 2000))

    def test_old_dates_warn(self):
        with finder(FakeFinder):
            self.assertTrue(resolve_timezone(1945, 1, 1, 12, 0, 0, 43.32, 21.9)[3])

    def test_irish_negative_dst(self):
        # IANA counts Irish winter time as -1h DST; Morinus gets the total offset
        # tzdata may describe Irish summer as +60 standard or as 0 plus DST
        # (vanguard or rearguard data, e.g. Ubuntu's): Morinus needs the total
        total = lambda r: r[1] + (60 if r[2] else 0)
        with finder(DublinFinder):
            self.assertEqual(total(resolve_timezone(2020, 1, 15, 12, 0, 0, 53.35, -6.26)), 0)
            self.assertEqual(total(resolve_timezone(2020, 7, 15, 12, 0, 0, 53.35, -6.26)), 60)

    def test_sea_warns(self):
        with finder(SeaFinder):
            name, minutes, dst, warning = resolve_timezone(2000, 1, 1, 12, 0, 0, 0.0, -30.0)
            self.assertEqual((minutes, dst), (-120, False))
            self.assertIn("at sea", warning)

    def test_atlas_without_timezonefinder(self):
        # an entry of None makes the import fail, as if not installed
        with patch.dict(sys.modules, {"timezonefinder": None}), \
                patch("atlas.zone_at", return_value="Europe/Belgrade"):
            self.assertEqual(resolve_timezone(1988, 6, 8, 19, 15, 0, 43.32, 21.9)[:3], ("Europe/Belgrade", 60, True))
        with patch.dict(sys.modules, {"timezonefinder": None}), patch("atlas.zone_at", return_value=None):
            with self.assertRaises(TimezoneLookupError):
                resolve_timezone(2000, 1, 1, 12, 0, 0, 0.0, -30.0)


@unittest.skipUnless(importlib.util.find_spec("timezonefinder"), "timezonefinder not installed")
class RealLookupTests(unittest.TestCase):
    def test_places(self):
        self.assertEqual(resolve_timezone(1988, 6, 8, 19, 15, 0, 43.32, 21.9)[:3], ("Europe/Belgrade", 60, True))
        self.assertEqual(resolve_timezone(2000, 7, 1, 12, 0, 0, 40.7, -74.0)[:3], ("America/New_York", -300, True))
        self.assertEqual(resolve_timezone(2000, 1, 1, 12, 0, 0, 22.57, 88.36)[:3], ("Asia/Kolkata", 330, False))


if __name__ == "__main__":
    unittest.main()

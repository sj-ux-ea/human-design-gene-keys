from datetime import datetime, timezone
import unittest

from birth_time import resolve_birth


class BirthTimeTests(unittest.TestCase):
    def test_fractional_offset_and_precision(self):
        local = datetime(2020, 1, 1, 0, 1, 2, 3)
        resolved = resolve_birth(local, "Asia/Kathmandu")
        self.assertIs(resolved.tzinfo, timezone.utc)
        self.assertEqual(resolved, datetime(2019, 12, 31, 18, 16, 2, 3, timezone.utc))

    def test_historical_offset(self):
        # Kathmandu used +05:30 until the 1986 change to +05:45.
        self.assertEqual(resolve_birth(datetime(1980, 1, 1, 6), "Asia/Kathmandu"),
                         datetime(1980, 1, 1, 0, 30, tzinfo=timezone.utc))

    def test_repeated_hour(self):
        local = datetime(2024, 11, 3, 1, 30)
        for implicit in (0, 1):
            with self.assertRaisesRegex(ValueError, "Ambiguous"):
                resolve_birth(local.replace(fold=implicit), "America/New_York")
        for fold, hour in [(0, 5), (1, 6)]:
            self.assertEqual(resolve_birth(local, "America/New_York", fold=fold),
                             datetime(2024, 11, 3, hour, 30, tzinfo=timezone.utc))

    def test_skipped_readings(self):
        for zone, local in [
            ("America/New_York", datetime(2024, 3, 10, 2, 30)),
            ("Australia/Lord_Howe", datetime(2024, 10, 6, 2, 15)),
            ("Pacific/Apia", datetime(2011, 12, 30, 12)),
        ]:
            for fold in (None, 0, 1):
                with self.subTest(zone=zone, fold=fold), self.assertRaisesRegex(ValueError, "does not exist"):
                    resolve_birth(local, zone, fold=fold)

    def test_reject_invalid_zone(self):
        for zone in (None, [], "", "Unknown", "utc", "UTC ", "../UTC",
                     "/etc/localtime", "Etc//UTC", "Etc/../UTC", "UTC\x00"):
            with self.subTest(zone=zone), self.assertRaises(ValueError):
                resolve_birth(datetime(2020, 1, 1), zone)

    def test_reject_invalid_clock(self):
        for local in [None, "2020", datetime(2020, 1, 1, tzinfo=timezone.utc)]:
            with self.assertRaises(ValueError):
                resolve_birth(local, "UTC")
        with self.assertRaises(ValueError):
            resolve_birth(datetime.min, "Asia/Tokyo")

    def test_single_occurrence(self):
        local = datetime(2020, 1, 1)
        self.assertEqual(resolve_birth(local, "UTC", fold=0), local.replace(tzinfo=timezone.utc))
        for fold in (1, -1, 2, False, True, "0", 0.0):
            with self.subTest(fold=fold), self.assertRaises(ValueError):
                resolve_birth(local, "UTC", fold=fold)

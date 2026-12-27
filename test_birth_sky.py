"""End-to-end synthetic birth scenarios through the public Python interface."""

import json
import unittest
from datetime import datetime

from birth_sky import calculate_birth_sky


class BirthSkyScenarios(unittest.TestCase):
    def test_same_instant_in_two_zones_across_aries(self):
        local = calculate_birth_sky(
            datetime(2024, 3, 21, 5, 45), "Asia/Kathmandu",
            birthplace="Kathmandu", latitude=27.7, longitude=85.3,
        )
        utc = calculate_birth_sky(datetime(2024, 3, 21), "UTC")
        for key in ("personality", "design"):
            self.assertEqual(local[key], utc[key])
            self.assertEqual(len(local[key]["longitude_deg"]), 13)
        sun = local["personality"]["longitude_deg"]["sun"]
        earlier = local["design"]["longitude_deg"]["sun"]
        self.assertLess(sun, 2)
        self.assertGreater(earlier, 270)
        self.assertAlmostEqual((sun - earlier) % 360, 88, places=5)
        self.assertNotIn("latitude", json.dumps(local, allow_nan=False))

    def test_repeated_hour_requires_choice(self):
        local = datetime(2021, 11, 7, 1, 30)
        with self.assertRaises(ValueError):
            calculate_birth_sky(local, "America/New_York")
        for fold, hour in enumerate((5, 6)):
            result = calculate_birth_sky(local, "America/New_York", fold=fold)
            self.assertEqual(result["personality"]["utc"], f"2021-11-07T0{hour}:30:00+00:00")

    def test_supported_range_and_historical_warning(self):
        for year in (1900, 2100):
            result = calculate_birth_sky(datetime(year, 1, 1), "UTC")
            self.assertTrue(result["metadata"]["warnings"])
            self.assertLess(result["design"]["jd_utc"], result["personality"]["jd_utc"])
        for year in (1899, 2101):
            with self.assertRaises(ValueError):
                calculate_birth_sky(datetime(year, 1, 1), "UTC")

    def test_invalid_location(self):
        for fields in ({"latitude": 30}, {"latitude": True, "longitude": 0},
                       {"latitude": 0, "longitude": float("nan")},
                       {"latitude": 91, "longitude": 180}, {"birthplace": " "}):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                calculate_birth_sky(datetime(2000, 1, 1), "UTC", **fields)

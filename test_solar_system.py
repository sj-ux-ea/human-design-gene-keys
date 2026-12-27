"""Contract and numerical consistency tests for the offline ephemeris."""

import unittest
from datetime import datetime, timedelta, timezone

from solar_system import design_time, julian_date, positions


UTC = timezone.utc
NOON = datetime(2000, 1, 1, 12, tzinfo=UTC)


class SolarSystemTests(unittest.TestCase):
    def test_julian_dates(self):
        self.assertEqual(julian_date(NOON), 2451545.0)
        self.assertEqual(julian_date(datetime(1970, 1, 1, tzinfo=UTC)), 2440587.5)
        partial = NOON + timedelta(microseconds=500000)
        self.assertAlmostEqual((julian_date(partial) - 2451545) * 86400, 0.5, delta=5e-5)

    def test_instant_does_not_depend_on_display_offset(self):
        local = NOON.astimezone(timezone(timedelta(hours=5, minutes=45)))
        for fn in (positions, julian_date, design_time):
            self.assertEqual(fn(local), fn(NOON))

    def test_longitudes(self):
        values = positions(NOON)
        self.assertEqual(set(values), {
            "sun", "earth", "moon", "north_node", "south_node", "mercury",
            "venus", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto",
        })
        for key, angle in values.items():
            self.assertTrue(0 <= angle < 360, key)
        for a, b in (("sun", "earth"), ("north_node", "south_node")):
            self.assertAlmostEqual((values[a] - values[b]) % 360, 180)
        # Meeus ch. 47 constant term at J2000 TT. Allow the ~64s UT/TT shift.
        self.assertAlmostEqual(values["north_node"], 125.0445479, delta=0.00005)

    def test_arc_over_seasons_and_at_limits(self):
        for birth in (
            datetime(1900, 1, 1, tzinfo=UTC),
            datetime(2024, 4, 1, tzinfo=UTC),
            datetime(2024, 8, 1, tzinfo=UTC),
            datetime(2100, 12, 31, 23, 59, 59, 999999, tzinfo=UTC),
        ):
            with self.subTest(birth=birth):
                earlier = design_time(birth)
                self.assertIs(earlier.tzinfo, UTC)
                self.assertTrue(timedelta(days=84) < birth - earlier < timedelta(days=94))
                sun = positions(birth)["sun"]
                design_sun = positions(earlier)["sun"]
                if birth.month == 4:
                    self.assertLess(sun, design_sun)  # crosses 360 degrees
                self.assertAlmostEqual((sun - design_sun) % 360, 88, delta=2e-7)

    def test_reject_bad_instants(self):
        for fn in (positions, julian_date, design_time):
            for value in (None, NOON.replace(tzinfo=None), datetime(1899, 1, 1, tzinfo=UTC),
                          datetime(2101, 1, 1, tzinfo=UTC)):
                with self.subTest(fn=fn.__name__, value=value):
                    with self.assertRaises(ValueError):
                        fn(value)
        with self.assertRaises(ValueError):
            design_time(datetime(1899, 12, 31, tzinfo=UTC))

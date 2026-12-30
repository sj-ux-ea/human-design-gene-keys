"""Independent numeric samples. See docs/reference.md for provenance and limits."""

from datetime import datetime, timezone
import unittest

from solar_system import design_time, positions


BODIES = (
    "sun", "earth", "moon", "north_node", "south_node",
    "mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto",
)
# Birth UTC, design UTC and birth longitudes (degrees) in BODIES order.
# Swiss Ephemeris 2.10.03
REFERENCES = (
    ("1900-01-01T00:00:00", "1899-10-05T15:09:35.493", (
        280.15336163, 100.15336163, 272.41637255, 260.26727261, 80.26727261,
        258.99777400, 306.37445118, 283.86774177, 241.13590837,
        267.71681085, 250.13919986, 85.21875388, 75.25136810,
    )),
    ("1987-08-15T06:30:00", "1987-05-15T06:30:25.119", (
        141.91398600, 321.91398600, 39.19132963, 3.16888179, 183.16888179,
        136.62665487, 139.71537310, 145.19397776, 29.69553686,
        254.54733803, 262.84407101, 275.51396560, 217.37229287,
    )),
    ("2000-01-01T12:00:00", "1999-10-06T01:48:52.769", (
        280.36891968, 100.36891968, 223.32377544, 123.95289541, 303.95289541,
        271.88927501, 241.56579833, 327.96331332, 25.25303031,
        40.39563896, 314.80922317, 303.19298122, 251.45470885,
    )),
    ("2017-11-05T05:30:00", "2017-08-07T07:23:48.067", (
        222.98921698, 42.98921698, 56.92676505, 140.30665405, 320.30665405,
        239.16093865, 207.17656678, 188.49657068, 215.58394971,
        265.01356113, 25.86226175, 341.55079748, 287.20057420,
    )),
    ("2017-11-05T06:30:00", "2017-08-07T08:26:34.200", (
        223.03097265, 43.03097265, 57.54936605, 140.29894319, 320.29894319,
        239.22179078, 207.22869757, 188.52285901, 215.59301389,
        265.01761889, 25.86066035, 341.55039704, 287.20133313,
    )),
    ("2024-03-20T03:00:00", "2023-12-24T02:29:32.306", (
        359.99558170, 179.99558170, 123.76504601, 15.72351068, 195.72351068,
        17.43486728, 340.16614081, 327.77017268, 44.88484555,
        342.22498612, 50.25361461, 357.46004781, 301.66054601,
    )),
    ("2024-03-20T03:15:00", "2023-12-24T02:44:10.359", (
        0.00593053, 180.00593053, 123.89100919, 15.72320043, 195.72320043,
        17.45000760, 340.17902701, 327.77827589, 44.88693799,
        342.22621923, 50.25404730, 357.46044300, 301.66075177,
    )),
    ("2100-12-31T23:59:59", "2100-10-05T12:22:41.208", (
        280.36406615, 100.36406615, 293.94942073, 329.97206982, 149.97206982,
        298.29451741, 265.81774113, 254.00678030, 227.00735869,
        216.95535209, 21.73169244, 169.50240005, 33.37905903,
    )),
)


def utc(iso):
    return datetime.fromisoformat(iso).replace(tzinfo=timezone.utc)


class EphemerisReferenceTests(unittest.TestCase):
    def test_longitudes(self):
        for birth, _, expected in REFERENCES:
            actual = positions(utc(birth))
            self.assertEqual(set(actual), set(BODIES))
            for body, reference in zip(BODIES, expected, strict=True):
                with self.subTest(birth=birth, body=body):
                    self.assertTrue(0 <= actual[body] < 360)
                    error = (actual[body] - reference + 180) % 360 - 180
                    self.assertAlmostEqual(error, 0, delta=0.02)

    def test_solar_arc_times(self):
        for birth, expected, _ in REFERENCES:
            with self.subTest(birth=birth):
                actual = design_time(utc(birth))
                self.assertEqual(actual.tzinfo, timezone.utc)
                error = (actual - utc(expected)).total_seconds()
                self.assertAlmostEqual(error, 0, delta=180)

    def test_equinox_crossing(self):
        self.assertGreater(positions(utc("2024-03-20T03:00:00"))["sun"], 359.9)
        self.assertLess(positions(utc("2024-03-20T03:15:00"))["sun"], 0.1)

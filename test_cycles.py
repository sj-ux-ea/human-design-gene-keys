from datetime import datetime, timedelta, timezone
import unittest

from cycles import return_time, transit
from solar_system import positions


class CycleTests(unittest.TestCase):
    birth = datetime(1990, 3, 21, tzinfo=timezone.utc)

    def test_transit(self):
        # Sun near the start of Aries.
        sky = transit(self.birth)
        self.assertEqual(len(sky), 13)
        self.assertEqual(sky["sun"]["gate"], 25)
        self.assertEqual(sky["earth"]["gate"], 46)
        self.assertEqual(sky, transit(self.birth.astimezone(timezone(timedelta(hours=9)))))

    def test_crossings(self):
        natal = positions(self.birth)
        for event, body, arc, earliest, latest in [
            ("solar_return", "sun", 0, 364, 366),
            ("saturn_return", "saturn", 0, 28*365, 31*365),
            ("uranus_opposition", "uranus", 180, 38*365, 46*365),
        ]:
            with self.subTest(event=event):
                result = return_time(self.birth, event)
                self.assertIs(result.tzinfo, timezone.utc)
                self.assertTrue(earliest <= (result - self.birth).days <= latest)
                target = natal[body] + arc
                def error(hours):
                    longitude = positions(result + timedelta(hours=hours))[body]
                    return (longitude - target + 180) % 360 - 180
                self.assertLess(abs(error(0)), 1e-7)
                self.assertLess(error(-1), 0)
                self.assertGreater(error(1), 0)

    def test_errors(self):
        with self.assertRaises(ValueError):
            transit(datetime(2000, 1, 1))
        with self.assertRaises(ValueError):
            return_time(self.birth, "chiron_return")
        with self.assertRaises(ValueError):
            return_time(self.birth.replace(year=2090), "saturn_return")

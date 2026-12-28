"""Independent boundary samples and exhaustive channel checks."""
from datetime import datetime
from math import nextafter, inf
import unittest

from activations import activation
from bodygraph import build_graph
from engine import gate_details
from human_design import calculate_chart


# Start at gate 25, 28°15' Pisces, and traverse in zodiac order.
ORDER = (
    25, 17, 21, 51, 42, 3, 27, 24, 2, 23, 8, 20, 16, 35, 45, 12,
    15, 52, 39, 53, 62, 56, 31, 33, 7, 4, 29, 59, 40, 64, 47, 6,
    46, 18, 48, 57, 32, 50, 28, 44, 1, 43, 14, 34, 9, 5, 26, 11,
    10, 58, 38, 54, 61, 60, 41, 19, 13, 49, 30, 55, 37, 63, 22, 36,
)


class MandalaTests(unittest.TestCase):
    def test_all_line_edges(self):
        for i in range(384):
            edge = (358.25 + i * 0.9375) % 360
            for angle, index in ((nextafter(edge, -inf), i - 1),
                                 (edge, i), (nextafter(edge, inf), i)):
                with self.subTest(angle=angle):
                    result = activation(angle)
                    self.assertEqual(result["gate"], ORDER[index // 6])
                    self.assertEqual(result["line"], index % 6 + 1)
                    self.assertTrue(result["near_line_boundary"])
            self.assertFalse(activation((edge + 0.46875) % 360)["near_line_boundary"])

    def test_zero_aries(self):
        for angle in (0, 360, nextafter(360, 0)):
            result = activation(angle)
            self.assertEqual((result["gate"], result["line"]), (25, 2))

    def test_all_gate_pairs(self):
        for a in range(1, 65):
            for b in range(a + 1, 65):
                graph = build_graph({a}, {b})
                defined = [c for c in graph["channels"] if c["status"] == "defined"]
                expected = b in gate_details(a)["partners"]
                self.assertEqual(len(defined), int(expected), (a, b))
                if expected:
                    channel = defined[0]
                    self.assertEqual(dict(zip(channel["gates"], channel["halves"])),
                                     {a: "personality", b: "design"})

    def test_published_example(self):
        chart = calculate_chart(datetime(1972, 8, 2, 14, 30), "Asia/Bangkok")
        graph = chart["graph"]
        self.assertEqual(chart["profile"], "3/5")
        self.assertEqual(graph["type"], "Manifesting Generator")
        self.assertEqual(graph["authority"], "Sacral")
        self.assertEqual(graph["definition"], "Single")
        self.assertEqual({k for k, v in graph["gates"].items() if v != "inactive"},
                         {4, 10, 11, 12, 16, 19, 24, 33, 34, 44, 45, 46,
                          48, 51, 56, 57, 58, 60, 61, 62})
        self.assertEqual({k for k, v in graph["centres"].items() if v == "defined"},
                         {"Head", "Ajna", "Throat", "G", "Sacral", "Spleen"})
        channels = [set(c["gates"]) for c in graph["channels"] if c["status"] == "defined"]
        self.assertEqual(len(channels), 6)
        self.assertIn({10, 34}, channels)

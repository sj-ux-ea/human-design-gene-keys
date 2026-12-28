"""Synthetic, distinguishable activations for every sphere source."""
import unittest

from gene_keys import profile


class GeneKeysTests(unittest.TestCase):
    def setUp(self):
        self.chart = {"activations": {
            side: {
                body: {"gate": i + offset, "line": i, "near_line_boundary": i == 3}
                for i, body in enumerate(("sun", "earth", "moon", "venus", "mars", "jupiter"), 1)
            }
            for side, offset in (("personality", 0), ("design", 10))
        }}

    def test_paths(self):
        result = profile(self.chart)
        spheres = result["spheres"]
        paths = result["sequences"]
        self.assertEqual(len(spheres), 11)
        self.assertEqual(set(spheres), set().union(*paths.values()))
        self.assertEqual({name: [spheres[s]["gate"] for s in path]
                          for name, path in paths.items()}, {
            "Activation": [1, 2, 11, 12],
            "Venus": [12, 13, 4, 5, 14, 15],
            "Pearl": [15, 16, 1, 6],
        })
        self.assertEqual(spheres["Attraction"], {
            "gate": 13, "line": 3, "near_line_boundary": True,
            "side": "design", "body": "moon",
        })
        self.assertFalse(spheres["Pearl"]["near_line_boundary"])
        self.assertEqual(spheres["Pearl"]["line"], 6)

    def test_results_are_independent(self):
        first = profile(self.chart)
        first["sequences"]["Venus"].clear()
        first["spheres"]["Culture"]["gate"] = 64
        second = profile(self.chart)
        self.assertEqual(len(second["sequences"]["Venus"]), 6)
        self.assertEqual(second["spheres"]["Culture"]["gate"], 16)

    def test_missing_activation(self):
        del self.chart["activations"]["design"]["mars"]
        with self.assertRaises(KeyError):
            profile(self.chart)

    def test_kathmandu_birth(self):
        from datetime import datetime
        from human_design import calculate_chart

        chart = calculate_chart(datetime(2024, 3, 21, 5, 45), "Asia/Kathmandu")
        spheres = profile(chart)["spheres"]
        for name, key, line in (("Life's Work / Brand", 25, 3), ("Purpose", 15, 5),
                                ("Core / Vocation", 26, 6), ("Pearl", 2, 2)):
            self.assertEqual((spheres[name]["gate"], spheres[name]["line"]), (key, line))

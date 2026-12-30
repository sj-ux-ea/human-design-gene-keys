"""Compare our charts with charts from Jovian Archive. See docs/jovian-check.md."""
import json
import unittest
from datetime import datetime
from pathlib import Path

from human_design import calculate_chart

DATA = json.loads((Path(__file__).parent / "reference" / "jovian-charts.json").read_text("utf-8"))


class JovianTests(unittest.TestCase):
    def test_charts_match(self):
        for case in DATA["charts"]:
            chart = calculate_chart(datetime.fromisoformat(case["local"]), case["zone"])
            graph = chart["graph"]
            with self.subTest(chart=case["name"], part="UTC"):
                self.assertTrue(chart["sky"]["personality"]["utc"].startswith(case["utc"]))
            for key in ("type", "authority", "definition"):
                with self.subTest(chart=case["name"], part=key):
                    self.assertEqual(graph[key], case[key])
            with self.subTest(chart=case["name"], part="profile and angle"):
                self.assertEqual((chart["profile"], chart["cross"]["angle"]),
                                 (case["profile"], case["angle"]))
            for side in ("personality", "design"):
                for body, expected in zip(DATA["bodies"], case[side].split(), strict=True):
                    point = chart["activations"][side][body]
                    with self.subTest(chart=case["name"], side=side, body=body):
                        self.assertEqual(f"{point['gate']}.{point['line']}", expected)


if __name__ == "__main__":
    unittest.main()

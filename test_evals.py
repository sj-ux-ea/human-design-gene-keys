"""Check the written answer key against the chart for the exact prompt."""
import json
import re
import unittest
from datetime import datetime
from pathlib import Path

from human_design import calculate_chart


class EvalTests(unittest.TestCase):
    def test_chart_facts(self):
        path = Path(__file__).parent / "evals" / "questions.json"
        questions = json.loads(path.read_text(encoding="utf-8"))
        checked = set()
        for case in questions:
            expected = case["must_say"]
            if not isinstance(expected, dict):
                continue
            with self.subTest(case=case["id"]):
                match = re.search(r"(\d{4}-\d\d-\d\d \d\d:\d\d) ([A-Za-z_/]+)", case["turns"][0])
                self.assertIsNotNone(match)
                chart = calculate_chart(datetime.fromisoformat(match[1]), match[2])
                graph = chart["graph"]
                sun = chart["activations"]["personality"]["sun"]
                facts = {
                    **graph,
                    "profile": chart["profile"],
                    "personality_sun": {"gate": sun["gate"], "line": sun["line"]},
                    "defined": [c for c, state in graph["centres"].items() if state == "defined"],
                    "channels": ["-".join(map(str, sorted(channel["gates"])))
                                 for channel in graph["channels"] if channel["status"] == "defined"],
                }
                for key, value in expected.items():
                    if isinstance(value, list):
                        self.assertCountEqual(value, facts[key])
                    else:
                        self.assertEqual(value, facts[key])
                if case["id"] == "centres":
                    self.assertEqual(graph["centres"]["Root"], "open")
                checked.add(case["id"])
        self.assertEqual(checked, {"india", "centres", "sun", "moon"})

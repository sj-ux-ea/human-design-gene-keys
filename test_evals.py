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

    def test_jovian_answers(self):
        root = Path(__file__).parent
        archive = json.loads((root / "reference/jovian-charts.json").read_text("utf-8"))
        questions = json.loads((root / "evals/questions.json").read_text("utf-8"))
        for case in questions:
            expected = case["must_say"]
            if not isinstance(expected, dict):
                continue
            with self.subTest(case=case["id"]):
                prompt = case["turns"][0]
                matches = [row for row in archive["charts"]
                           if row["local"].replace("T", " ") + " " + row["zone"] in prompt]
                self.assertEqual(len(matches), 1)
                row = matches[0]
                sun = row["personality"].split()[archive["bodies"].index("sun")]
                gate, line = map(int, sun.split("."))
                facts = dict(row, personality_sun={"gate": gate, "line": line})
                if "channels" in expected or "defined" in expected:
                    from bodygraph import build_graph

                    def gates(side):
                        return {int(point.split(".")[0]) for point in row[side].split()}

                    graph = build_graph(gates("personality"), gates("design"))
                    facts["channels"] = sorted(
                        "-".join(map(str, sorted(c["gates"])))
                        for c in graph["channels"] if c["status"] == "defined"
                    )
                    facts["defined"] = sorted(
                        name for name, state in graph["centres"].items() if state == "defined"
                    )
                    self.assertEqual(graph["centres"]["Root"], "open")
                for key, value in expected.items():
                    self.assertEqual(facts[key], sorted(value) if isinstance(value, list) else value)

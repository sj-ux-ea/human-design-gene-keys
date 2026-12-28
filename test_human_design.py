import unittest
from datetime import datetime

from human_design import calculate_chart, connection, from_sky


def synthetic(sun):
    return {key: {"longitude_deg": {"sun": angle, "earth": (angle + 180) % 360}}
            for key, angle in [("personality", sun), ("design", (sun - 88) % 360)]}


class ChartTests(unittest.TestCase):
    def test_offset_review(self):
        point = from_sky(synthetic(302.04))["activations"]["personality"]["sun"]
        self.assertTrue(point["near_line_boundary"])
        self.assertEqual(point["gate"], 41)

    def test_profile_cycle(self):
        profiles = {from_sky(synthetic((302 + i / 100) % 360))["profile"]
                    for i in range(0, 563, 5)}
        self.assertEqual(profiles, set("1/3 1/4 2/4 2/5 3/5 3/6 4/6 4/1 5/1 5/2 6/2 6/3".split()))
        self.assertEqual(from_sky(synthetic(305.7))["cross"]["angle"], "Juxtaposition")

    def test_full_birth_and_self_overlay(self):
        chart = calculate_chart(datetime(2024, 3, 21, 5, 45), "Asia/Kathmandu")
        self.assertEqual(chart["activations"]["personality"]["sun"]["gate"], 25)
        self.assertEqual(len(chart["graph"]["channels"]), 36)
        links = connection(chart, chart)["connections"]
        self.assertTrue(links)
        self.assertTrue(all(link["kind"] == "companionship" for link in links))

    def test_mixed_channel(self):
        def person(gate):
            return {"activations": {"personality": {"sun": {"gate": gate}}, "design": {}}}
        link = connection(person(5), person(15))["connections"][0]
        self.assertEqual(link["kind"], "electromagnetic")

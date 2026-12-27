"""Independent examples and graph invariants for the gate lookup."""
import unittest

from engine import gate_details


class GateDetailsTests(unittest.TestCase):
    def test_examples(self):
        for gate, centre, partners in [
            (1, "G", [8]),
            (4, "Ajna", [63]),
            (6, "Solar Plexus", [59]),
            (10, "G", [20, 34, 57]),
            (20, "Throat", [10, 34, 57]),
            (21, "Ego", [45]),
            (34, "Sacral", [10, 20, 57]),
            (57, "Spleen", [10, 20, 34]),
            (60, "Root", [3]),
            (64, "Head", [47]),
        ]:
            with self.subTest(gate=gate):
                self.assertEqual(gate_details(gate), {
                    "gate": gate, "centre": centre, "partners": partners,
                })

    def test_channel_graph(self):
        gates = {i: gate_details(i) for i in range(1, 65)}
        channels = set()
        for i, details in gates.items():
            with self.subTest(gate=i):
                self.assertIsInstance(details, dict)
                self.assertIs(type(details["gate"]), int)
                self.assertEqual(details["gate"], i)
                self.assertIn(details["centre"], {
                    "Head", "Ajna", "Throat", "G", "Ego", "Spleen",
                    "Sacral", "Solar Plexus", "Root",
                })
                partners = details["partners"]
                self.assertTrue(partners)
                self.assertEqual(partners, sorted(set(partners)))
                for j in partners:
                    self.assertIs(type(j), int)
                    self.assertIn(j, gates)
                    self.assertNotEqual(details["centre"], gates[j]["centre"])
                    self.assertIn(i, gates[j]["partners"])
                    channels.add(tuple(sorted((i, j))))
        self.assertEqual(len(channels), 36)

    def test_invalid_input(self):
        for value in (True, False, 0, -1, 65, 1.0, 2.5, "1", None, [], {}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                gate_details(value)

    def test_results_are_isolated(self):
        gate_details(1)["partners"].clear()
        self.assertEqual(gate_details(1)["partners"], [8])


if __name__ == "__main__":
    unittest.main()

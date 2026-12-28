"""Synthetic graph fixtures for type, authority, circuitry and definition."""
import unittest

from bodygraph import build_graph
from engine import gate_details


class BodyGraphTests(unittest.TestCase):
    def test_all_connections(self):
        channels = build_graph(set(range(1, 65)), set())["channels"]
        self.assertEqual(len(channels), 36)
        self.assertEqual({tuple(c["gates"]) for c in channels}, {
            (a, b) for a in range(1, 65) for b in gate_details(a)["partners"] if a < b
        })
        for c in channels:
            a, b = c["gates"]
            with self.subTest(pair=(a, b)):
                self.assertEqual(c["status"], "defined")
                self.assertTrue(c["circuit"])
                graph = build_graph({a}, {b})
                self.assertEqual(list(graph["centres"].values()).count("defined"), 2)
                self.assertEqual(graph["definition"], "Single")
                self.assertEqual(sum(x["status"] == "defined" for x in graph["channels"]), 1)

    def test_sources(self):
        graph = build_graph({10, 20}, {10, 61})
        self.assertEqual(len(graph["gates"]), 64)
        self.assertEqual(len(graph["centres"]), 9)
        self.assertEqual(graph["centres"]["Head"], "undefined")
        self.assertEqual(graph["centres"]["G"], "defined")
        self.assertEqual(graph["centres"]["Root"], "open")
        by_pair = {tuple(c["gates"]): c for c in graph["channels"]}
        self.assertEqual(by_pair[10, 20]["halves"], ["both", "personality"])
        self.assertEqual(by_pair[10, 34]["status"], "hanging")
        self.assertEqual(by_pair[24, 61]["halves"], ["inactive", "design"])
        self.assertEqual(by_pair[3, 60]["status"], "inactive")

    def test_authority_and_type(self):
        for gates, kind, authority in [
            ({1}, "Reflector", "Lunar"),
            ({4, 63}, "Projector", "Environmental"),
            ({1, 8}, "Projector", "Self-Projected"),
            ({25, 51}, "Projector", "Ego Projected"),
            ({21, 45}, "Manifestor", "Ego Manifested"),
            ({1, 8, 25, 51}, "Manifestor", "Ego Manifested"),
            ({26, 44}, "Projector", "Splenic"),
            ({18, 58, 16, 48}, "Manifestor", "Splenic"),
            ({6, 59}, "Generator", "Emotional"),
            ({27, 50}, "Generator", "Sacral"),
            ({3, 60, 1, 8}, "Generator", "Sacral"),
            ({5, 15, 1, 8}, "Manifesting Generator", "Sacral"),
            ({3, 60, 12, 22}, "Manifesting Generator", "Emotional"),
        ]:
            with self.subTest(gates=gates):
                graph = build_graph(gates, set())
                self.assertEqual((graph["type"], graph["authority"]), (kind, authority))
                for key in ("strategy", "signature", "not_self"):
                    self.assertTrue(graph[key])

    def test_definitions(self):
        gates = set()
        for extra, definition in [
            (set(), "None"), ({4, 63}, "Single"), ({1, 8}, "Split"),
            ({3, 60}, "Triple Split"), ({37, 40}, "Quadruple Split"),
            ({17, 62, 2, 14, 21, 45}, "Single"),
        ]:
            gates.update(extra)
            self.assertEqual(build_graph(gates, set())["definition"], definition)

    def test_invalid_gates(self):
        for value in ({True}, {0}, {65}, {2.0}, {"1"}, [1], None):
            with self.assertRaises(ValueError):
                build_graph(set(), value)
            with self.assertRaises(ValueError):
                build_graph(value, set())

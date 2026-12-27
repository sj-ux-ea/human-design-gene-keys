"""Human Design BodyGraph topology.

Reference for the diagram convention: Lynda Bunnell and Ra Uru Hu,
The Definitive Book of Human Design (2011). This is a manual encoding
of gate positions and connections, pending independent reference review.
Partners are possible connections. This lookup does not determine whether
a channel is defined in a chart or calculate any birth data or Gene Keys.
"""

_CENTRES = {
    "Head": (61, 63, 64),
    "Ajna": (4, 11, 17, 24, 43, 47),
    "Throat": (8, 12, 16, 20, 23, 31, 33, 35, 45, 56, 62),
    "G": (1, 2, 7, 10, 13, 15, 25, 46),
    "Ego": (21, 26, 40, 51),
    "Spleen": (18, 28, 32, 44, 48, 50, 57),
    "Sacral": (3, 5, 9, 14, 27, 29, 34, 42, 59),
    "Solar Plexus": (6, 22, 30, 36, 37, 49, 55),
    "Root": (19, 38, 39, 41, 52, 53, 54, 58, 60),
}
_CENTRE_BY_GATE = {
    gate: centre for centre, gates in _CENTRES.items() for gate in gates
}

# Each undirected connection appears once, smaller gate first.
_CHANNELS = (
    (1, 8), (2, 14), (3, 60), (4, 63), (5, 15), (6, 59),
    (7, 31), (9, 52), (10, 20), (10, 34), (10, 57), (11, 56),
    (12, 22), (13, 33), (16, 48), (17, 62), (18, 58), (19, 49),
    (20, 34), (20, 57), (21, 45), (23, 43), (24, 61), (25, 51),
    (26, 44), (27, 50), (28, 38), (29, 46), (30, 41), (32, 54),
    (34, 57), (35, 36), (37, 40), (39, 55), (42, 53), (47, 64),
)


def gate_details(gate: int) -> dict:
    """Return a gate's centre and sorted partner gates, or raise ValueError."""
    if type(gate) is not int or not 1 <= gate <= 64:
        raise ValueError("Gate must be an integer from 1 to 64.")
    partners = sorted(b if a == gate else a for a, b in _CHANNELS if gate in (a, b))
    return {"gate": gate, "centre": _CENTRE_BY_GATE[gate], "partners": partners}

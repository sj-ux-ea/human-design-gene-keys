"""BodyGraph conventions following The Definitive Book of Human Design (2011).

This is a symbolic classification, pending independent reference review.
Each channel gets one primary circuit. In the integration gate cluster,
10–34 belongs to Centering and 20–57 belongs to Knowing. A hanging half
is local to its channel, even when the gate completes a different channel.
"""

from engine import gate_details


_CENTRE = {i: gate_details(i)["centre"] for i in range(1, 65)}
_CIRCUITS = {
    "Knowing": ((24, 61), (23, 43), (1, 8), (2, 14), (3, 60), (12, 22),
                (39, 55), (28, 38), (20, 57)),
    "Centering": ((10, 34), (25, 51)),
    "Integration": ((10, 20), (10, 57), (20, 34), (34, 57)),
    "Understanding": ((4, 63), (17, 62), (7, 31), (5, 15), (9, 52),
                      (16, 48), (18, 58)),
    "Sensing": ((11, 56), (13, 33), (29, 46), (42, 53), (30, 41),
                (35, 36), (47, 64)),
    "Defense": ((6, 59), (27, 50)),
    "Ego": ((19, 49), (37, 40), (21, 45), (26, 44), (32, 54)),
}
_CHANNELS = sorted((a, b, name) for name, pairs in _CIRCUITS.items() for a, b in pairs)
_MOTORS = {"Sacral", "Ego", "Root", "Solar Plexus"}
_DEFINITIONS = ("None", "Single", "Split", "Triple Split", "Quadruple Split")
_THEMES = {
    "Generator": ("Wait to respond", "Satisfaction", "Frustration"),
    "Manifesting Generator": ("Wait to respond", "Satisfaction", "Frustration"),
    "Manifestor": ("Inform before acting", "Peace", "Anger"),
    "Projector": ("Wait for the invitation", "Success", "Bitterness"),
    "Reflector": ("Wait a lunar cycle", "Surprise", "Disappointment"),
}


def _components(neighbours: dict[str, set[str]]) -> list[set[str]]:
    remaining = set(neighbours)
    groups = []
    while remaining:
        group = set()
        stack = [remaining.pop()]
        while stack:
            centre = stack.pop()
            group.add(centre)
            unseen = neighbours[centre] & remaining
            remaining.difference_update(unseen)
            stack.extend(unseen)
        groups.append(group)
    return groups


def _type(defined: set[str], throat: set[str]) -> str:
    motor_connected = bool(throat & _MOTORS)
    if "Sacral" in defined:
        return "Manifesting Generator" if motor_connected else "Generator"
    if motor_connected:
        return "Manifestor"
    return "Projector" if defined else "Reflector"


def _authority(defined: set[str], throat: set[str]) -> str:
    for centre, name in (("Solar Plexus", "Emotional"), ("Sacral", "Sacral"),
                         ("Spleen", "Splenic")):
        if centre in defined:
            return name
    if "Ego" in defined:
        return "Ego Manifested" if "Ego" in throat else "Ego Projected"
    if "G" in throat:
        return "Self-Projected"
    return "Environmental" if defined else "Lunar"


def build_graph(personality: set[int], design: set[int]) -> dict:
    """Resolve active gates and connected centres across both activation sets."""
    for source in (personality, design):
        if not isinstance(source, (set, frozenset)) or any(
            type(g) is not int or g not in _CENTRE for g in source
        ):
            raise ValueError("Expected a set of integer gates from 1 to 64.")
    active = personality | design
    states = ("inactive", "personality", "design", "both")
    gates = {
        gate: states[(gate in personality) + 2 * (gate in design)]
        for gate in _CENTRE
    }
    neighbours = {}
    channels = []
    for a, b, circuit in _CHANNELS:
        count = (a in active) + (b in active)
        channels.append({
            "gates": [a, b], "halves": [gates[a], gates[b]],
            "status": ("inactive", "hanging", "defined")[count], "circuit": circuit,
        })
        if count == 2:
            x, y = _CENTRE[a], _CENTRE[b]
            neighbours.setdefault(x, set()).add(y)
            neighbours.setdefault(y, set()).add(x)

    centres = dict.fromkeys(_CENTRE.values(), "open")
    for gate in active:
        centres[_CENTRE[gate]] = "undefined"
    centres.update(dict.fromkeys(neighbours, "defined"))
    groups = _components(neighbours)
    throat = next((group for group in groups if "Throat" in group), set())
    defined = set(neighbours)
    kind = _type(defined, throat)
    strategy, signature, not_self = _THEMES[kind]
    return {
        "gates": gates, "channels": channels, "centres": centres,
        "type": kind, "strategy": strategy, "authority": _authority(defined, throat),
        "definition": _DEFINITIONS[len(groups)], "signature": signature,
        "not_self": not_self,
    }

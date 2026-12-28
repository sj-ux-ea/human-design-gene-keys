"""Project the chart's activations onto the eleven shared Golden Path spheres.

Source for natal (personality) and pre-natal (design) correspondences:
https://genekeys.com/docs/what-planets-does-each-sphere-of-the-golden-path-profile-correlate-to/
The sequence lists give traversal order. Each shared sphere has one record.
"""

_SOURCES = {
    "Life's Work / Brand": ("personality", "sun"),
    "Evolution": ("personality", "earth"),
    "Radiance": ("design", "sun"),
    "Purpose": ("design", "earth"),
    "Attraction": ("design", "moon"),
    "IQ": ("personality", "venus"),
    "EQ": ("personality", "mars"),
    "SQ": ("design", "venus"),
    "Core / Vocation": ("design", "mars"),
    "Culture": ("design", "jupiter"),
    "Pearl": ("personality", "jupiter"),
}
_SEQUENCES = {
    "Activation": ("Life's Work / Brand", "Evolution", "Radiance", "Purpose"),
    "Venus": ("Purpose", "Attraction", "IQ", "EQ", "SQ", "Core / Vocation"),
    "Pearl": ("Core / Vocation", "Culture", "Life's Work / Brand", "Pearl"),
}


def profile(chart: dict) -> dict:
    """Read a calculated Human Design chart, preserving line uncertainty flags."""
    activations = chart["activations"]
    spheres = {}
    for name, (side, body) in _SOURCES.items():
        point = activations[side][body]
        spheres[name] = {
            "side": side, "body": body, "gate": point["gate"], "line": point["line"],
            "near_line_boundary": point["near_line_boundary"],
        }
    return {
        "spheres": spheres,
        "sequences": {name: list(path) for name, path in _SEQUENCES.items()},
    }

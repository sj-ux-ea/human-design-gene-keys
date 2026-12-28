"""Compose astronomical snapshots, gate activations and BodyGraph properties."""
from datetime import datetime

from activations import map_sky
from birth_sky import calculate_birth_sky
from bodygraph import build_graph


def _gates(points: dict) -> set[int]:
    return {point["gate"] for point in points.values()}


def from_sky(sky: dict) -> dict:
    """Return a chart with the cross identified by angle and ordered gates."""
    sides = map_sky(sky)
    p, d = sides["personality"], sides["design"]
    profile = f"{p['sun']['line']}/{d['sun']['line']}"
    angle = ("Juxtaposition" if profile == "4/1" else
             "Left" if p["sun"]["line"] >= 5 else "Right")
    return {
        "sky": sky,
        "activations": sides,
        "graph": build_graph(_gates(p), _gates(d)),
        "profile": profile,
        "cross": {"angle": angle, "gates": [
            p["sun"]["gate"], p["earth"]["gate"],
            d["sun"]["gate"], d["earth"]["gate"],
        ]},
    }


def calculate_chart(local: datetime, zone: str, **options) -> dict:
    return from_sky(calculate_birth_sky(local, zone, **options))


def connection(first: dict, second: dict) -> dict:
    """Overlay two charts. Keep the source person separate from activation side."""
    sources = [chart["activations"] for chart in (first, second)]
    combined = build_graph(*(
        _gates(sources[0][side]) | _gates(sources[1][side])
        for side in ("personality", "design")
    ))
    people = [_gates(s["personality"]) | _gates(s["design"]) for s in sources]
    links = []
    for channel in combined["channels"]:
        if channel["status"] != "defined":
            continue
        pair = set(channel["gates"])
        counts = [len(pair & gates) for gates in people]
        kind = {(1, 1): "electromagnetic", (2, 2): "companionship",
                (0, 2): "dominance", (1, 2): "compromise"}[tuple(sorted(counts))]
        links.append({"gates": channel["gates"], "kind": kind,
                      "contributors": [sorted(pair & gates) for gates in people]})
    return {"channels": combined["channels"], "centres": combined["centres"],
            "connections": links}

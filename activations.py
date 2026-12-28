"""Tropical mandala. Gate 41 begins at 2 degrees Aquarius."""

WHEEL = (
    41, 19, 13, 49, 30, 55, 37, 63, 22, 36, 25, 17, 21, 51, 42, 3,
    27, 24, 2, 23, 8, 20, 16, 35, 45, 12, 15, 52, 39, 53, 62, 56,
    31, 33, 7, 4, 29, 59, 40, 64, 47, 6, 46, 18, 48, 57, 32, 50,
    28, 44, 1, 43, 14, 34, 9, 5, 26, 11, 10, 58, 38, 54, 61, 60,
)
LINE_WIDTH = 360 / (64 * 6)


def activation(longitude: float) -> dict:
    """Half-open sectors. The 0.062 degree flag is a review aid, not an error bound."""
    if type(longitude) not in (int, float) or not 0 <= longitude <= 360:
        raise ValueError("Expected a longitude from 0 to 360 degrees.")
    # Exact ratios preserve the side of a boundary even one float below it.
    numerator, denominator = longitude.as_integer_ratio()
    index, remainder = divmod((numerator - 302 * denominator) * 16, 15 * denominator)
    sector, line = divmod(index % 384, 6)
    offset = remainder / (16 * denominator)
    return {
        "gate": WHEEL[sector],
        "line": line + 1,
        "near_line_boundary": min(offset, LINE_WIDTH - offset) <= 0.062,
    }


def map_sky(sky: dict) -> dict:
    """Preserve each body's activation even where multiple bodies share a gate."""
    return {
        side: {body: activation(angle)
               for body, angle in sky[side]["longitude_deg"].items()}
        for side in ("personality", "design")
    }

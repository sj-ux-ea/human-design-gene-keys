# Phase 2 · Offline astronomy

Install the dependencies in the [project setup](../../README.md#run-the-mcp-server). Run this Python example from the repository root in that environment. No server or network is needed after installation.

```python
from datetime import datetime
from birth_sky import calculate_birth_sky

sky = calculate_birth_sky(
    datetime(2024, 3, 21, 5, 45), "Asia/Kathmandu",
    birthplace="Kathmandu", latitude=27.7, longitude=85.3,
)
for key in ("personality", "design"):
    point = sky[key]
    print(key, point["utc"], round(point["longitude_deg"]["sun"], 6))
```

The synthetic example crosses 0° and produces the following results with the pinned model.

| Snapshot | UTC to nearest second | Solar longitude |
| --- | --- | --- |
| Personality | 2024-03-21 00:00:00 | 0.864644° |
| Design | 2023-12-24 22:58:32 | 272.864644° |

The forward distance between these angles is 88° modulo 360. The elapsed time here is about 87 days and one hour. Subtracting a fixed number of days would produce a different result.

## Input and privacy

- Supply a local datetime without an attached offset and an explicit IANA zone. The supported UTC birth years are 1900–2100. An unknown time must stay unknown. Do not default to midnight.
- [Clock conversion](../../birth_time.py) rejects nonexistent readings. For a repeated hour, pass fold=0 for the earlier occurrence or fold=1 for the later one. For example, 01:30 in New York on 7 November 2021 can mean 05:30 or 06:30 UTC.
- The optional place label and latitude/longitude pair are validated and discarded. This geocentric model requires no observer position. It neither geocodes cities nor verifies a zone against coordinates.
- Results contain precise instants and the zone. Treat them as sensitive. The calculation does not store or transmit them.

## Model and limits

[The solver](../../solar_system.py) brackets the earlier solar longitude between 94 and 84 days before birth. It retains unrounded positions. Each snapshot includes UTC, Julian date on the UTC convention and 13 tropical longitudes in degrees from 0 inclusive to 360 exclusive.

The Sun, Moon and eight other planets use the ecliptic and equinox of date. Earth denotes the point opposite the Sun. The north node is the true node, worked out from the Moon's position and velocity. The south node is opposite it. Jovian Archive's charts also fit the true node. Charts made with the mean node can differ in line, and sometimes in gate and type.

[Astronomy Engine 2.1.19](https://pypi.org/project/astronomy-engine/2.1.19/) is MIT licensed. It approximates UT with UTC and estimates terrestrial time using its Delta T model. Days have 86,400 seconds here. Leap-second input is unsupported. [tzdata 2025.2](https://pypi.org/project/tzdata/2025.2/) packages IANA 2025b under Apache-2.0. The resolver uses these packaged rules even if the operating system has different rules. Verify historical records, especially before 1970, and check for changes to local law after the data release.

The caller receives model versions and warnings in metadata. Numerical solver precision does not establish astronomical accuracy. Gate and line assignment, derived charts and interpretation are separate from this calculation. Human Design and Gene Keys have no established scientific predictive validity.

## Verification

Run `python -m unittest -v` in the project environment. [The reference report](../reference.md) describes the separate ephemeris, comparison method and limits. The [end-to-end tests](../../test_birth_sky.py) exercise the same local-time interface as the example.

For a repeatability check, calculate noon on the 15th of every month in America/New_York for 1900, 1942, 1970, 2000, 2024 and 2100. The 72 JSON results matched exactly across two Python 3.12.14 environments on one Linux machine. Other platforms have not been verified.

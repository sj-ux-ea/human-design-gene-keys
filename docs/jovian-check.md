# Jovian Archive check

Jovian Archive publishes the original Human Design charts, so we compare ours with theirs. The test runs on every pull request and every push to main.

| Chart | What it checks | Jovian's result |
|---|---|---|
| India's Independence, 1947 | Half-hour time zone, before 1970 | Manifesting Generator, 3/5 |
| Kathmandu, 2024 (invented birth) | Quarter-hour time zone | Projector, 3/5 |
| Moon landing, 1969 | Historical UK time | Generator, 2/4 |
| New York, 2021 (invented birth) | Northern summer time | Manifestor, 4/6 |
| Sydney, 1995 (invented birth) | Southern summer time | Generator, 6/2 |

For each chart the test compares the UTC time, type, authority, definition, profile, cross angle and all 26 gates and lines.

## What it found

On 29 December 2026 the first comparison matched 110 of 130 gates and lines. All 20 differences were the Moon's nodes. We used the mean node, and Jovian's charts fit the true node. In the Moon landing chart this changed the type: we said Manifesting Generator, and Jovian says Generator.

We moved to the true node, and all 130 now match. The new node was also checked against Swiss Ephemeris on 1,500 random dates from 1900 to 2100. The largest difference was 0.015 degrees. Three of the 1,500 landed on a different line, because the node was almost exactly on the edge.

## Add a chart

1. Use a public event or an invented birth time. Never use a real person's birth details.
2. Make the chart at [Jovian Archive](https://jovianarchive.com/pages/get-your-human-design-chart).
3. Copy a chart in [the data file](../reference/jovian-charts.json) and change the values. List the gates in the order shown under `bodies`. Write Jovian's "Solar Plexus" authority as "Emotional", which is our name for it.
4. Run `python -m unittest test_jovian`.

Five charts cannot prove that every chart is right. Add one whenever you find a case that looks wrong.

# Independent astronomy comparison

Run `python -m unittest -v test_ephemeris_reference` in the project environment.
The fixtures contain numeric results only. Reference generation used
[pyswisseph 2.10.3.2](https://pypi.org/project/pyswisseph/2.10.3.2/)
in a separate environment with no project imports. The runtime and tests
do not require Swiss Ephemeris or its data files.

## Reproducing the samples

1. Use the synthetic UTC instants in [the fixture table](../test_ephemeris_reference.py).
   Treat UTC as UT, extending it proleptically to 1900. Compute Julian day
   as 2440587.5 plus Unix seconds divided by 86400.
2. Request longitude from Swiss Ephemeris `calc_ut` with `FLG_MOSEPH`
   and verify that flag in the returned mode. Use apparent geocentric tropical
   ecliptic coordinates of date. For the ascending lunar node,
   request the true node (`TRUE_NODE`, body 11). Derive the opposite node
   and the chart Earth by adding 180° modulo 360° to the node and Sun.
   These two values test conventions and are not independent observations.
3. Bisect the interval 100 to 80 days before birth for 40 iterations.
   Where (birth Sun − trial Sun) modulo 360° exceeds 88°, move the lower
   time bound forward. Otherwise move the upper bound back. Record the
   midpoint to milliseconds and birth longitudes to eight decimal places.

The node values were replaced on 29 December 2026, when the project moved from
the mean node to the true node. They came from Swiss Ephemeris 2.10.03 built
from its public source. The other values are unchanged.

## Acceptance criteria

The angular threshold is 0.02° (72 arcseconds), about 2.1% of a 0.9375°
line. At roughly 1° per day of solar motion the corresponding time is
about 173 seconds, rounded to 180 seconds for the solar arc test. These
are regression limits for differences between models, not guaranteed
precision. A difference within tolerance can still change a boundary
assignment, especially for the Moon at a shifted design time.

## Observed differences

Astronomy Engine 2.1.19 compared with Swiss Ephemeris 2.10.03 (the C
library from the linked source distribution, called through ctypes).
The three test cases passed with eight synthetic birth instants and
104 longitude comparisons. The time column gives the project result
minus the reference. Each angular value is an absolute circular difference.

| Birth UTC | Largest difference | Body | Design time difference |
|---|---:|---|---:|
| 1900-01-01 00:00:00 | 0.001807° | Saturn | +0.305 s |
| 1987-08-15 06:30:00 | 0.001973° | Uranus | −11.463 s |
| 2000-01-01 12:00:00 | 0.003119° | Uranus | −9.710 s |
| 2017-11-05 05:30:00 | 0.004223° | Neptune | −8.058 s |
| 2017-11-05 06:30:00 | 0.004223° | Neptune | −7.910 s |
| 2024-03-20 03:00:00 | 0.003260° | Neptune | +7.739 s |
| 2024-03-20 03:15:00 | 0.003260° | Neptune | +7.722 s |
| 2100-12-31 23:59:59 | 0.018803° | Moon | −20.919 s |

The last sample approaches the angular limit. At this instant Astronomy
Engine estimates ΔT (TT − UT) at 205.008 s and Swiss Ephemeris at 93.646 s.
Advancing the reference UT input by the difference to approximately align
TT reduced the lunar discrepancy to 0.000219°. The test retains the
original UT input. Future ΔT remains uncertain. Residual model differences
have not been individually attributed.

The March samples straddle 0° solar longitude. The two November 2017
samples represent the two occurrences of 01:30 in New York, supplied
directly as UTC here. These checks do not validate timezone conversion,
positions at design time, gate assignment, derived chart properties or
Gene Keys sequences. Human Design and Gene Keys are interpretative systems
without established scientific predictive validity.

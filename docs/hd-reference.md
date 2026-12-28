# BodyGraph comparison

The independent comparator was the published npm archive for
[free-human-design 2.0.0](https://registry.npmjs.org/free-human-design/-/free-human-design-2.0.0.tgz).
Only factual data was compared. No dependency is needed to run
`python -m unittest -v test_hd_reference`.

- Comparing the gate assignments and unordered pairs in `src/hd/bodygraph.js`
  gave 64 matching centres and 36 matching channels after normalizing Heart to Ego.
- The sequence in `src/calc/mandala.js` agrees for all 64 gates after rotating the wheel.
  **The angular origin differs.** The comparator's offset within a gate is
  (2 − 1/6 − 1/36 + 3/180) × 0.9375° = 1.708333…°.
  It starts gate 25 at 358.291666…°, while this project starts it at 358.25°.
  The first 2.5 arcminutes of each project line can therefore disagree.
  The 0.062° review threshold covers this offset plus the 0.02° astronomy regression tolerance. It is a review aid, not a guaranteed error bound.
  Confirm the origin with a primary source before claiming agreement at boundaries.
- The package README example for 1972-08-02 14:30 in Asia/Bangkok matches
  all 20 active gates, six defined centres, six-channel count, the explicitly
  shown channel 10–34, Manifesting Generator, Sacral, Single and profile 3/5.
  The abbreviated example does not list every channel or every planetary line.

The tests exercise the project convention on and one floating-point step
either side of each of 384 boundaries, all line midpoints, 0°/360° and
2,016 distinct pairs of gates. The pair checks test internal consistency
with the lookup table. One example cannot validate every classification,
circuit, cross or interpretation. Human Design lacks established scientific
predictive validity.

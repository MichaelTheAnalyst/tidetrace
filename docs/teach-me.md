# Masood's guided walk-through

Start with a sketch. Metal conducts electrons from CS to SS. Conventional ionic current goes through the bath from CS to SS. The whole joined metal has one potential. Nearby liquid can have different potentials.

```
    insulated top
    ┌───────────────────────────┐
    │     ↗    →    ↘           │
    │   ↑              ↓        │
    └── CS ──┘ gap └── SS ─┘mask
         └──── electrons →┘
```

## Work one case by hand

Use only the invented verification pair. For each area 0.001 m² and each resistance 1 Ω m², solve 0.001(E + 0.60) + 0.001(E + 0.40) = 0. Hence E = −0.50 V, j₁ = 0.10 A/m² and j₂ = −0.10 A/m². Total current is 0.0001 A. Triple only the second area. The weighted average becomes (−0.60 − 1.20)/4 = −0.45 V. Now j₁ = 0.15 and j₂ = −0.05. Areas times densities still cancel. See tests/test_model.py.

Read src/tidetrace/model.py in order. check guards the reference and masks. uniform weights by area divided by resistance and checks the root numerically. field cuts the mesh at each change of boundary condition. Each triangle has three nodal potentials. Its slope gives a constant current vector. The laplace matrix penalises differences between nearby potentials. Boundary mass and unit_load impose how each metal exchanges current. Follow [the signs](physics.md) before changing the code.

Pick the bottom nodes in order. Add each pair's mean density times its separation and multiply by width for amperes. The final millimetre is a separate average, so refinement always examines the same physical patch. In loss, one day at 1 A/m² gives 86,400 C/m². Divide by twice 96,485.33212, multiply by 0.055845 and divide by 7,870. That gives about 3.18 × 10⁻⁶ m. Use this only for the declared surrogate.

## From measurements to forecasts

Read data.py then study.py beside Sheet1. Each endpoint in outputs/endpoints.csv has a cell pair. Follow I7 = −2.86 at 1.02 days through measured(). Multiply −2.86/1.02 by 7 to obtain −19.63. Subtract −13.85 to get −5.78. The signed error says the extrapolated surface lies too low.

In synthetic.py let r be the default FEM equivalent µm/day, g initially one. Before updating, save grt at elapsed day t. For each accepted cumulative reading z set g = z/(rt). This replaces the slope of a line through the origin and is sensitive to noisy readings. The control always saves rt. Day one gives g ≈ 0.799. Day three predicts 9.30 versus 9.50 observed, closer than the fixed 11.64. Day four predicts 12.67 versus 15.30, worse than the fixed 15.53. A ±20% multiplier is an assumed scenario. Step through app.py and check that event rejection preserves the previous gain. A live implementation would need calibrated and traceable sensors, synchronised clocks, specimen identity, drift checks, persistent event storage, latency and dropout handling, and independent prospective validation.

## Ten self-tests

1. Why is one metal potential enough?
2. Which electrode carries positive current?
3. Why weight by area divided by resistance?
4. Which way does the outward normal point at the bottom?
5. Why does the boundary mass matrix have positive sign?
6. What is 0.1 A/m² in µA/cm²?
7. What happens as κ grows very large?
8. Why average a strip?
9. Why exclude I7 from the test score?
10. Can a measured depth be accumulated across these exposures?

## Answers

1. The short has negligible voltage drop.
2. CS in these scenarios supplies current to solution.
3. That factor is the net current change per volt.
4. Downwards out of the liquid.
5. The unknown −φ/R moves to the left.
6. Ten.
7. Electrolyte voltage differences shrink towards the uniform limit.
8. A physical averaging length is reproducible across meshes.
9. It sets the empirical slope.
10. Grinding removed previous damage.

## Three changes to own

1. In a new test double width via dict(D, width=0.02). Check double I and unchanged mean.
2. Call field with strip=0.002 in a copy of D. Compare levels 2 and 4. Expect a lower strip average because it includes more distant surface.
3. Append a duplicate day four to a copy of events with a different value. Verify last_um and gain_after stay fixed. Run python -m pytest -q after each exercise and keep your results separately.


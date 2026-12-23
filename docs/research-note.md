# Does more exposed stainless steel increase carbon-steel loading?

## Question and method

For an ideally shorted pair, expose more stainless steel (SS) while holding carbon steel (CS), gap and bath fixed. Separately ask whether one endpoint helps extrapolate another. [Katona et al.](https://doi.org/10.1016/j.corsci.2026.113938) investigated real couples with evolving chemistry. Here the baseline solves ΣA(E−e)/R = 0. The spatial calculation solves ∇·κ∇φ = 0 with inward current (−φ−e)/R on each metal and insulating remainder. Continuous linear triangles resolve a 55 × 10 mm section extruded 10 mm. A mask controls the SS length beyond a 2 mm gap. The assumptions and weak form are in [physics](physics.md).

## Verification

At equal areas and 1 S/m, 1,100, 4,400 and 17,600 triangles gave 122.238, 122.173 and 122.154 µA. The final change was 0.0152%, below our 2% target. The largest scaled imbalance was 9.62 × 10⁻¹². At 10,000 S/m the mean differed from uniform theory by 0.00093%. Both algebra fixtures, the mirrored pair, equal potentials and an independent slab passed. See [checks](../outputs/checks.csv) and [timings, strip and peak](../outputs/verification.csv). These checks concern implementation, not alloy accuracy.

## Simulation

At 1 S/m the mean rose from 0.431 through 1.222 to 2.084 A/m² at ratios 0.25, 1 and 4. Quadrupling from equal areas raised mean current by 70.6%. Uniform theory predicted a doubling from 1.333 to 2.667. Remote cathode contributes less as solution paths lengthen. The last millimetre rose from 1.318 to 2.238 A/m² even as its ratio to the mean fell from 1.078 to 1.074. Absolute loading and relative concentration answer different questions. At ratio 4 the mean gives 6.62 µm galvanic-equivalent penetration over one day under the assumed Fe²⁺ conversion.

![Fifteen scenarios](../outputs/scenarios.png)

At equal areas, halving and doubling both resistances produced a 0.637–2.257 A/m² scenario envelope. Equivalent changes in κ gave 1.129–1.275 and area gave 0.760–1.725. Measure polarisation slopes first. These bounds depend on chosen ranges. A warning about linearisation is already visible at equal areas. The mean cathodic magnitude 1.222 A/m² exceeds the source case's 0.33 A/m² oxygen reduction limit. Different conditions and other reactions prevent interpreting this as a universal cap. It undermines an oxygen-only interpretation of this example.

## Observed evidence and failure

[Zenodo](https://zenodo.org/records/20270506) supplies 16 CS and two Zn depth endpoints. Near day one, the longer SS configuration had larger depth magnitudes at 0.1 M (5.96 versus 2.86) and 1 M (2.56 versus 1.254), Sheet1 C7, I7, F7 and L7. Both lengths and exact times differ. Higher salt coincides with lower magnitudes, consistent with the direction reported in paper §3.1. Simply increasing κ here increases mean current. Salt also affects oxygen solubility, reaction kinetics and films. Conduction alone cannot reproduce that chemistry.

For the 7 / 12.1 mm, 0.1 M pair, I7 divided by H7 gives −2.804 native Depth units/day. Extrapolating to the three reserved exposures reduced MAE from 6.067 for persistence to 4.149 but reversed signed bias from +6.067 to −4.149. At day seven it predicted −19.63 versus −13.85 observed. A fixed early rate overstates depth magnitude at every test duration. The source was inspected before split selection and one pair was repeatedly reground. These are exploratory errors, with no independent specimen replication.

![Endpoint residuals](../outputs/empirical.png)

The scalar statistic and units are insufficiently documented for matching to mean galvanic-equivalent penetration. A later search of public NaCl couple currents found no geometry and kinetic set that could drive the finite-element model. Chen and Ren (2017) measured Q345R/304 currents near 50 µA/cm², but their stainless scans stop more than 0.3 V above the mixed potential. No FEM calibration or numerical experimental validation is claimed. The next comparison is the coupon protocol in experiments/coupon-protocol.md. No coupon from that protocol has been measured. An illustrative oxygen cap of 0.33 A/m² on the cathode makes equal-area mean current 0.33 A/m², against 1.222 A/m² in the linear model. That cap is a teaching ceiling. Laboratory ingest takes i_L from a stainless cathodic plateau when every replicate shows one, and otherwise withholds the limit. That i_L is bound to the recorded temperature, dissolved oxygen, aeration and stirring. A couple current is scored only if 304L stayed passive: intact appearance, clear gap and mask edges, and open-circuit potential noble to carbon steel. Polarisation curves are used only with the recorded reference electrode, scan rate, Luggin distance and bath conditions, after a documented shift onto one laboratory scale and an IR record for the raw scans. No pit growth, occluded crevice chemistry, flow transport, wear, film evolution or time-dependent electromagnetic effects are solved. Next measure independent polarisation and integrated short-circuit currents on fresh replicate pairs, then compare area-averaged profiles with isolated controls as [proposed](engineering-handover.md).


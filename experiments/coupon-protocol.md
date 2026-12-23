# Independent coupon study · laboratory protocol

Written on 23 December 2026 before any TideTrace laboratory measurement. No coupon from this protocol has been exposed. Public literature remains insufficient for finite-element validation. This protocol defines the first comparison that could change that decision.

## Question

For a shorted CS1018 / 304L pair in 0.1 M NaCl, does the coplanar conduction model predict mean carbon-steel galvanic current when stainless area is changed and all other bath dimensions stay fixed?

## Specimens and geometry

Use documented CS1018 and 304L batches. Fix carbon steel at 10 × 10 mm, gap 2 mm, stainless width 10 mm and bath height 10 mm. Mask stainless length to area ratios 0.5, 1, 2 and 4 relative to carbon steel. Keep the tank length 55 mm. Include isolated carbon-steel controls and uncoupled stainless coupons. Start with at least three fresh independent pairs per coupled condition at one day. Do not regrind a used pair and treat it as a new specimen.

304L is the cathode only while it remains passive. Record open-circuit potential for carbon steel and stainless steel on the common reference. After exposure, inspect each stainless coupon. The appearance must stay intact. Record pits, crevices, and the condition of the gap and mask edges. Stainless open-circuit potential must remain noble to carbon steel. A stained, pitted, creviced, or active stainless coupon is withheld.

Randomise run order and bath position. Record exposed dimensions, finish, edges, contact resistance, temperature, dissolved oxygen, pH, conductivity, aeration and solution preparation.

## Independent inputs

On separate uncoupled coupons, record polarisation scans for both alloys with one documented reference electrode and filling solution. Record scan rate, Luggin distance, temperature, dissolved oxygen, pH, aeration and stirring. The scans must cover the later mixed potential of each metal. Continue each stainless scan cathodically until the current density flattens, or until a documented cathodic stop. Record at least two replicate scans per alloy and the instrument checks. The analysis reports the scan-to-scan spread as an input envelope, not as a confidence interval. Measure conductivity at the test temperature. Convert both potentials to one common reference with a documented laboratory offset before any model run. Do not invent a reference conversion constant. Record the uncompensated resistance and scan-coupon area, or record that the instrument already compensated the IR drop, or record that the laboratory judged the remaining drop negligible. Do not invent a resistance from conductivity or Luggin distance.

Record a numeric dissolved-oxygen value, temperature, aeration and stirring with the stainless scans. The analysis accepts an oxygen limit only from a cathodic plateau on those scans, and only for that recorded bath. Dissolved oxygen interprets that limit. It does not replace it. Do not insert 0.33 A/m² as a laboratory i_L. Do not reuse a measured i_L at another temperature, oxygen level or stirring condition.

Do not take kinetic inputs from the couple-current traces that will be scored.

## Couple measurements

Log short-circuit current with a zero-resistance ammeter. Keep the raw time series. Integrate charge from that series. Flag gaps, duplicate timestamps and unit errors. Do not fill missing intervals with zero. A gap longer than the declared `max_gap_s` withholds that specimen. Report isolated carbon-steel loss separately from galvanic-equivalent loss. A single late current is not a substitute for integrated charge.

Profilometry is optional in the pilot. Do not score depth until the scalar definition, units and background contribution are resolved.

## Split and freeze

Calibration conditions are ratios 0.5, 1 and 2, plus isolated controls. Ratio 4 is the withheld test group. Freeze geometry, conductivity and polarisation-derived inputs before ratio 4 currents are released to the analysis. Fit at most one effective scale on the calibration currents if the independent inputs leave a single unidentified factor. Do not fit both potentials and both resistances from the couple currents.

## Scoring

Primary outcome is mean carbon-steel galvanic current density in A/m², obtained from integrated charge, duration and measured carbon-steel area. Compare uncalibrated and, if used, one-parameter predictions with signed error, absolute error and MAE in A/m². Show every specimen. Do not use percentage error at zero, invented error bars or R² on this sample.

Pilot criteria, applied only after the freeze: correct ordering of mean current with ratio, and absolute error within 20% of the held-out group mean, provided that mean exceeds the quantification limit. Otherwise report absolute errors and mark the comparison inconclusive. Report replicate spread and failed runs.

## Exclusions

Reject a run if contact resistance, area, reference conversion, conductivity, polarisation coverage, scan-measurement metadata, IR record or the 304L passive-state record is missing. Withhold a specimen if the stainless appearance is not intact, a pit or crevice is recorded, the gap or mask edge is not clear, or the stainless open-circuit potential is not noble to carbon steel. Reject synthetic, literature or workbook depth rows as laboratory couple currents. A software fixture used only to test the ingest path is not a measurement.

## What this cannot decide

The model predicts net galvanic current under stationary linear kinetics. It does not predict pits, films, oxygen transport or service life. No design, inspection or safety recommendation follows from a pilot comparison.

# Independent FEM validation gate · Phase 6 continuation

Protocol written on 23 December 2026 after reading candidate papers and before computing gate scores. Original v1, endpoint and Varela screens stay unchanged. No fitted parameters. No random split. Public literature only. No contact with authors.

## Target

Independent finite-element validation of the coplanar carbon-steel / stainless-steel conduction model. The comparison quantity is measured net galvanic current or a documented spatial average of that current. Depth, weight loss, Tafel `i_corr` and polarisation-derived corrosion rate are different quantities and cannot be substituted.

## Pass rules

A candidate may enter a numerical FEM comparison only if every item below is true.

1. Carbon steel or low-alloy steel coupled to stainless steel. No third metal.
2. Aqueous NaCl. Natural seawater, mortar, concrete pore solution, CO2-saturated autoclave liquor and sulphide brines are excluded from this gate.
3. Measured short-circuit or zero-resistance current, with units, area normalisation and timing.
4. Reconstructable cell geometry: electrode sizes, separation or coplanar layout, insulation and bath dimensions sufficient to place the metals in the finite-element domain.
5. Independent boundary inputs that cover the measured mixed potential. Uncoupled polarisation scans or equivalent kinetic data must include the operating point of each metal. Extrapolating a stainless scan by hundreds of millivolts is not coverage.
6. Conductivity or enough solution metadata to justify a conductivity used only as a sensitivity, not as a fitted match.
7. Charge closure if spatial segment currents are used. Unknown section areas fail this check.
8. The implemented model must be able to represent the cell. A stacked autoclave, salt-bridge pair or two distant cylinders is not the coplanar mask geometry.

If any rule fails, withhold absolute error, MAE, R² and calibrated accuracy. Record the failed rules. Do not rescale observations to force agreement. Do not invent missing geometry.

## Diagnostics allowed after a failed gate

For a candidate that reports both uncoupled Tafel or scan limits and a mixed potential, report whether the published scan window covers that mixed potential. This is a coverage check, not a prediction. Do not convert Stern–Geary resistance from free-corrosion Tafel slopes into a galvanic-current forecast when the stainless operating point lies outside the scan.

## Decision

`quantitative_fem_validation` is `pass` only if at least one candidate clears every rule and a withheld comparison is then run without fitting to the test currents. Otherwise the decision remains `withheld`.

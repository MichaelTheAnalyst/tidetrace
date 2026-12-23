# Protocol v1 before analysis

Primary simulation outcome is mean CS net current density (A/m²), secondary total A and last 1 mm mean divided by full mean. Compare A and B from docs/physics.md with configs/default.json, 2 subdivisions/mm and five SS masks (0.25, 0.5, 1, 2, 4 times CS). Repeat at illustrative 0.3, 1 and 5 S/m. One-at-a-time 0.5× and 2× changes to both resistances together, κ or SS area about baseline. Deterministic exhaustive scenarios, no sampling. No parameter optimisation.

Before interpretation require <2% successive fine current change, |ΣI|/max(|I₁|,|I₂|,10⁻⁸ A) <10⁻⁶, high-κ agreement within 0.1%, mirrored current within 0.1%, slab flux within 10⁻⁹ A/m², equal intercept currents below 10⁻¹² A. These are project checks.

Only compare like-for-like galvanic currents for equivalent geometry and exposure. Exclude destructive total loss from quantitative fitting or validation. Preserve whole groups for descriptive trends if incompatible. Synthetic replay alone uses first valid endpoint as calibration, later observations for pre-update errors against fixed model. No random split.

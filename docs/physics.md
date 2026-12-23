# Connected metals, stationary electrolyte

```
         insulated lid
    |   electrolyte φ         |
    |        ↑ i       ↓ i    |
    +-- CS --+ gap +-- SS --+-mask
         ↓ n outward
         └── short, Vm = 0 ─┘
```

All potentials in V on one arbitrary common reference. Free corrosion potentials e are kinetic zero-net-current intercepts, not thermodynamic equilibria. With E = Vm − φ, linearisation near each intercept gives j = (E − e)/R in A/m², positive into solution, R in Ω m². The approximation can fail far from that intercept. With negligible solution drop, ΣAj = 0 gives E = Σ(Ae/R)/Σ(A/R), I = A₁j₁ = −A₂j₂. A scalar root supplies an independent check.

For constant conductivity κ in S/m, i = −κ∇φ and div i = 0. Outward i·n = −j gives κ∂ₙφ = j, zero elsewhere. Multiply by test v and integrate by parts. Moving the unknown boundary term left gives

∫Ω κ∇v·∇φ + Σ∫Γ vφ/R = Σ∫Γ v(−e)/R.

Robin terms fix the solution with one metal gauge. Use continuous affine triangles, exact edge mass matrices and integrate linear endpoint fluxes by trapezoids. Common out-of-plane width cancels in assembly and multiplies boundary integrals for amperes. Testing with unity gives current balance. Arrows follow negative gradient.

Charge per area q = ∫j_diss dt in C/m² gives h = η M q/(n F ρ) metres by molar mass and electron count. Use seconds, kg/mol and kg/m³. Multiply by 10⁶ for µm. 1 A/m² = 10⁶/10⁴ = 100 µA/cm². Here positive CS net current stands in for extra dissolution at assumed unit efficiency. Concurrent cathodic reactions and background loss are unresolved. A stationary field gives linear accumulation without film growth, passivation or shape evolution. The edge maximum is not a pit.

## Scan interpolation and an illustrative oxygen cap

A second boundary law interpolates a polarisation scan with a monotone cubic curve and refuses potentials outside the measured window. Electrode potential is E = −φ when the metal gauge is zero. Newton iteration replaces the linear Robin term. If the scan is the linear law itself, the nonlinear solve recovers the baseline current.

An optional cathode cap sets j = max(j_scan, −i_L). The value i_L = 0.33 A/m² is the oxygen limit quoted in the Katona companion reports for a different case. It is used here only as an illustrative ceiling. It is not a measurement on CS1018 or 304L in this project. Under that cap, equal-area mean current cannot exceed 0.33 A/m², and a larger cathode can raise current in proportion to cathode area. The linear model does not impose that ceiling.

## Measured oxygen limit from a stainless scan

Laboratory ingest looks for i_L on the uncoupled stainless scans. The cathodic window starts 20 mV below the stainless intercept and must span at least 80 mV. The most cathodic third of that window is accepted as a plateau only when |j| varies by at most 15%, the current has risen from the edge nearest the intercept, and that third is flatter than the earlier cathodic branch. A scan that is already flat across the whole cathodic window is also accepted. i_L is then the median |j| on the accepted window.

The cap is applied only when every stainless replicate shows a plateau. Each replicate keeps its own i_L in the envelope. The mean of those limits caps the mean stainless law. If any stainless scan lacks a plateau, the oxygen limit is withheld and 0.33 A/m² is not substituted. A measured i_L is also withheld unless dissolved oxygen is a numeric laboratory value. The accepted limit is bound to the recorded temperature, dissolved oxygen, aeration and stirring. It applies only to that bath. These plateau rules are frozen analysis choices. They are not fitted alloy parameters.

## Passive 304L gate

The coplanar model treats 304L as a passive cathode. Laboratory ingest therefore requires `passive.csv`. Each stainless coupon needs an open-circuit potential, an appearance record, and a pit or crevice check. Coupled stainless coupons also need a clear gap and mask edge. Stainless open-circuit potential must be noble to the carbon-steel open-circuit potential on the same reference. A failed stainless record withholds that specimen. An uncoupled stainless scan coupon that fails the same checks withholds the scan comparison. These checks are frozen laboratory rules. They are not a fitted potential threshold.

## Polarisation measurement record

A scan is usable only with the measurement record that produced it. Laboratory ingest requires temperature, dissolved oxygen, pH, aeration, stirring, reference electrode, filling solution, scan rate and Luggin distance. All scan, mixed and open-circuit potentials are shifted onto the common laboratory scale by the documented `reference_offset_V`. If the files are already on that scale, the offset is zero. The analysis does not insert a handbook conversion constant. Luggin distance is recorded with the scan.

## IR correction of polarisation scans

The finite-element model already includes electrolyte resistance. The polarisation curves need their own IR record. If `ir_method` is `resistance`, raw scan potentials are corrected by `E = E_meas - j A Ru`, using the laboratory uncompensated resistance and scan-coupon area. Positive `j` is anodic. If the instrument already compensated the drop, the scans are left unchanged. If the laboratory declared the remaining drop negligible, the scans are left unchanged and that choice is stored. A resistance is not invented from conductivity or Luggin distance. Open-circuit and zero-resistance mixed potentials are left uncorrected because the reference circuit carries negligible current. A correction that folds the scan is rejected.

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

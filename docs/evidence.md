# Evidence and departures

[Katona, Taylor & Schaller (2026), Corrosion Science 269, 113938](https://doi.org/10.1016/j.corsci.2026.113938), [article](https://www.sciencedirect.com/science/article/pii/S0010938X26003471), [Ryan Katona, companion model v1](https://doi.org/10.5281/zenodo.20270506), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retrieved 23 December 2026 according to the workstation. The manifest gives published MD5, computed SHA-256 and local write times. Derived endpoint tables reshape Sheet1 without sign conversion. The residual plot and forecasts are new analyses. Source files, extracted figures and report text remain local and ignored by Git. No journal figures reused.

See [audit](data-audit.md) for observations, paper locations and limits. After fetch, inspect outputs/audit/*docx.txt by heading and the extracted PNGs alongside the originals. READ_ME paragraphs 2–6 describe changing charge conservation, conductivity and reaction switches. Both CS_SS reports §1.1 give 7 and 12.1 mm, 0.1 M, 10 mm liquid layer, Fe valence 2 and oxygen limiting current 0.33 A/m². Reaction potentials and exchange currents there cannot simply replace linear intercepts and slopes.

LVK §§2.1, 2.3–2.6 use concentration-dependent calc_kappa, secondary current distribution, dissolved species, reactions and deformation. NPE §§2.3–2.5 use tertiary Nernst–Planck transport with electroneutrality. Embedded equations show electrolyte current down potential gradient in LVK, diffusion and migration in NPE, and interface motion from reaction rates. Both §3 studies initialise then evolve in time. The Python solver retains only steady conduction with constant κ, ideal short and linear net boundaries. No mesh motion, time solver, solution chemistry or COMSOL execution. No .mph comparison or licence assumed.

## Model card for configs/default.json

All numeric inputs must be finite. The bounds here are mathematical unless explicitly called scenarios. Defaults are teaching assumptions except where indicated. SI lengths in metres.

|Input|Default and allowed values|Origin|
|---|---|---|
|length, height, width|0.055, 0.010, 0.010, positive|Illustrative tank and extrusion, height matches WL §1.1|
|anode, gap, strip|0.010, 0.002, 0.001, positive, strip ≤ anode|Illustrative coplanar segments and fixed averaging region|
|ratio|1, positive, sum of lengths including gap ≤ length|Illustrative masks, no change to tank|
|ea, ec, reference|−0.55, −0.35 V, ea ≤ ec on common illustrative scale|Invented kinetic intercepts. Convert external potentials separately before use|
|ra, rc|0.05, 0.10 Ω m², positive|Illustrative differential resistances, no measured slopes fitted|
|k, days|1 S/m and 1 day, positive|Independent illustrative conductivity and integration horizon|
|M, rho|0.055845 kg/mol, 7870 kg/m³, positive|Illustrative iron approximation to steel|
|n, eta|2 positive integer, 1 in (0,1]|Fe²⁺ consistent with z_Fe in §1.1, efficiency assumed|
|F|96485.33212 C/mol, positive|Rounded Faraday constant from [NIST CODATA 2022](https://physics.nist.gov/cuu/pdf/JPCRD2022CODATA.pdf), elementary charge × Avogadro constant|
|level|2, positive integer|Numerical subdivisions per nominal mm, set in field()|

Independent current evidence and the finite-element gate are in [external validation](external-validation.md). Chen and Ren (2017) Table 4 currents were not used as model inputs.

Scan interpolation and the illustrative oxygen cap are documented in [physics](physics.md). `outputs/kinetics.csv` compares those laws on the default geometry. They are not laboratory alloy curves. A laboratory oxygen limit is taken only from a cathodic plateau on the stainless scans, and only for the recorded bath. A couple current is scored only after the 304L passive-state record shows an intact stainless surface, a clear gap and mask edge, and an open-circuit potential noble to carbon steel. Scan interpolation also requires the measurement record, a documented conversion onto one laboratory potential scale, and an IR record for the raw scans.

Equations in [physics](physics.md) implement the master brief §4. Mixed potential follows charge conservation and the assumed linear law. LVK §2.4 electrolyte equations motivate Ohm's law. Integrating by parts with our outward normal gives our boundary sign. The Faraday conversion follows charge per mole and is consistent with reaction-to-flux and deformation equations, using a different surrogate current. Scaling and scenario bounds in experiments/protocol.md are project choices. Synthetic readings, ±20% band and latest-rate update are invented in synthetic.py. No laboratory confidence interval or learnt coefficient.


# Phase 6 · independent current evidence

**Decision — spatial trend supported on carbon steel. Quantitative FEM validation withheld.** The external profile tests the direction of spatial variation. It cannot establish accuracy for absolute current, the area-ratio response, accumulated loss or the endpoint extrapolation. A later public search found no second data set that clears the finite-element gate.

## Search and selection

Public search on 23 December 2026 (workstation date). Searched publisher pages and indexed records including Zenodo, Figshare, Mendeley Data and OSTI. Search terms included “galvanic current”, “zero resistance ammeter”, “NaCl”, “area ratio”, “carbon steel”, “stainless steel”, SS400/SUS304, 1018/304L, Q235/304 and mild steel/316. Follow-up searches included Japanese and Chinese alloy terms. This was a targeted search, not a systematic review. No compatible independently parameterised area series was located among the results screened.

|Candidate|Assessment|
|---|---|
|[Varela, Kurata and Sanada, 1996](https://doi.org/10.2495/BT960351), [full paper](https://www.witpress.com/Secure/elibrary/papers/BT96/BT96035FU.pdf)|Direct segmented galvanic measurements. Select Figure 3 circles only. One configuration.|
|[Katona et al. and companion record](https://zenodo.org/records/20270506)|Reground depth endpoints, no individual segment current measurements in the workbook.|
|[1020/304L erosion study](https://www.sciencedirect.com/science/article/pii/S0043164810003133)|Relevant area trend, but flowing 3.5 wt% NaCl with 5 wt% sand introduces abrasion and transport.|
|[Journal Inovator, 2025](https://doi.org/10.37338/inovator.v8i1.475)|Carbon steel/316 with area variations. Accessible description reports polarisation-derived corrosion rates. No independently usable short-circuit profile established.|
|[VTRC 03-CR11](https://vtrc.virginia.gov/media/vtrc/vtrc-pdf/vtrc-pdf/03-cr11.pdf), Fig. 22|Predictions in chloride-bearing saturated calcium hydroxide. Cannot treat these curves as measured NaCl couple currents.|
|[2024/Q235/304](https://www.jmst.org/EN/10.1016/j.jmst.2019.04.022)|Third active metal changes charge balance.|
|[Elidrissi et al.](https://www.mdpi.com/2624-5558/7/1/11)|Numerical study and chloride–sulphide comparisons. Additional chemistry and simulated fields excluded.|

## What was actually read

Varela et al. §2 and §4.2 describe SS400 low-carbon steel and SUS304 stainless steel in 3.5 wt% NaCl at 50 °C after 24 hours. The methods describe CO₂ saturation, solution renewal at 0.6 L/h and an Ag/AgCl reference with 0.1 M KCl. Their 1 cm square coupons supplied polarisation curves. Those dimensions cannot be assigned to the current segments. Figure 1 shows a stacked segmented autoclave assembly, not a coplanar pair. Figure 3 gives current magnitudes by distance. The paper discusses uncertain exposed area at the insulation. The authors' Table 1 fits use log current in mA/cm² and potentials in mV. The dotted extrapolations in Figure 2 and §4.1 are not independent measurements throughout the operating range. They cannot be substituted for our linear intercepts and resistances.

The [digitisation record](../data/varela-1996.json) stores provenance, local SHA-256, axis landmarks and 20 manually read circle centres. The PDF was downloaded locally into ignored data/raw and checked for PDF content. WIT Press retains copyright. No original figure or PDF included in the tracked project. To audit visually, render PDF page 6 with the crop and scale in the record. The plotted squares are the authors’ boundary element calculations. Some circles overlap squares, particularly on the remote ends. Keep their approximate status.

## Reproduction

Run `python -m tidetrace study --external` from the project root. It uses the saved coordinates without a network call. See [protocol](../experiments/external-protocol.md), [implementation](../src/tidetrace/external.py), [readings](../outputs/external/circles.csv), [summary](../outputs/external/observed.csv), [FEM bands](../outputs/external/illustrative-fem.csv) and [decision](../outputs/external/decision.json).

At horizontal position x, interpolate the zero and top axis pixel rows. Multiply (zero − centre)/(zero − top) by 0.06 mA/cm² and by 10 to obtain A/m². Reflect the negative distance side for the plot. For sensitivity shift each near marker by 20 pixels in one direction and each far marker oppositely, then reverse. This is a graphical stress test, not a statistical confidence interval.

![Independent approximate profile readings](../outputs/external/profile.png)

|Side|Mean magnitude, A/m²|Nearest three minus furthest three, A/m²|Reading sensitivity for difference, A/m²|
|---|---:|---:|---:|
|SS400|0.149|+0.051|+0.020 to +0.082|
|SUS304|0.413|+0.024|−0.006 to +0.055|

For an isolated two-metal short, the sum of signed section currents must vanish. With equal active areas across all ten sections per side, the mean magnitudes would agree. Even moving every marker favourably gives at most 0.164 A/m² on CS and at least 0.397 A/m² on SS. The equal-area interpretation fails. This does **not** establish an error in the paper. Unequal areas, normalisation and measurement details cannot be reconstructed reliably. Do not rescale the observations to force agreement.

The original FEM predicts higher magnitude in the gap-facing 30% than the remote 30% on both electrodes in 15 of 15 illustrative scenarios on each mesh. Uniform theory predicts zero spatial contrast. The carbon-steel sign agrees with the independent reading. The stainless-steel sign cannot be resolved under the perturbation. Mesh repeats are numerical checks, not additional experiments. One profile inspected before this analysis supplies descriptive evidence only. No parameter was adjusted. Different active shapes, chemistry, missing section weights, unknown matched conductivity and unverified local slopes preclude a paired error calculation.

## Continued search and FEM gate

A further targeted search on 23 December 2026 looked for public carbon-steel / stainless-steel couple currents in aqueous NaCl. Repositories included Zenodo, Figshare, Mendeley Data, OSTI, PMC and J-STAGE. Fifteen candidates were read at abstract or full-text level. The [gate protocol](../experiments/fem-gate-protocol.md) was written after that reading and before the scores. `python -m tidetrace study --external` now writes [fem-gate.csv](../outputs/external/fem-gate.csv), [chen-coverage.csv](../outputs/external/chen-coverage.csv) and [fem-gate.json](../outputs/external/fem-gate.json). No candidate passed. No finite-element error was computed.

The closest new NaCl couple is [Chen and Ren (2017)](https://doi.org/10.1088/1757-899X/274/1/012099), CC BY 3.0. Q345R was coupled to 304, 201 or 316L at 1:1 area in 3.5% NaCl at 40 °C. Table 4 reports galvanic current densities of 48.0 to 51.6 µA/cm² for the 304 and 316L pairs after about 600 s. Methods §2.2 scanned polarisation only from −100 to +180 mV versus open circuit. Using Table 2 open-circuit values, the carbon-steel mixed potentials lie inside that window. The stainless mixed potentials lie 0.313 to 0.338 V below the scan floor. Figure 2 never reaches those operating points. Electrode separation, bath geometry and conductivity are omitted. Two distant 1 cm² cylinders are not the coplanar mask model. Table 2 and Table 3 also disagree on corrosion potential. These currents were therefore not used as a validation target, and Stern–Geary slopes from the free-corrosion fits were not converted into a forecast.

Other exclusions are recorded in the gate table. Katona endpoints remain depth, not current. Bardal et al. (1984) and Mansfeld and Kenkel (1975) could not be read in full. Sato et al. (2015) used natural seawater and calcareous deposits. Pore-solution, mortar, CO₂, sulphide, acidic inhibitor, flowing-sand and trimetallic studies fail the electrolyte or pair rules. Polarisation-derived `i_corr` is not a measured couple current.

## Evidence that would change the decision

Obtain signed segment currents, individual wetted areas and positions, insulation widths, bath dimensions, conductivity at temperature, reference-consistent independent polarisation scans and measurement timing. First check measured charge closure with documented uncertainty. Reconstruct the cell and compare segment integrals on withheld complete pairs. To test the area response, reserve an entire second mask ratio and independent specimens as in the [handover](engineering-handover.md) and [coupon protocol](../experiments/coupon-protocol.md). Drop completed laboratory files into `data/lab/incoming` and run `python -m tidetrace study --lab`. No external contact was made. No TideTrace coupon has been measured.

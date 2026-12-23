# Why TideTrace exists

A carbon-steel coupon and a stainless-steel coupon can sit in the same salt solution and look harmless on their own. Connect them with a wire and the picture changes. The stainless steel is the more noble metal. It becomes a cathode. The carbon steel becomes an anode and dissolves faster than it would alone. That extra attack is galvanic corrosion.

The practical question is simple to ask and easy to get wrong. If the carbon steel stays the same size and more stainless steel is uncovered, how much extra current does the steel have to supply, and where on the steel does that current leave the metal?

A single average number is not enough. Current prefers the short path through the liquid. The steel nearest the stainless steel can carry more load than the far end. A uniform mixed-potential calculation cannot show that. A spatial model can. The model still has to be checked against measurements of the same quantity. Depth after grinding, a photograph, or a corrosion rate taken from a polarisation fit is not the same thing as galvanic current.

TideTrace is a small laboratory teaching case for that question. It uses aqueous NaCl, not natural seawater. It does not size protection, set inspection intervals, or declare a design safe.

## The story in one pass

Two metals share one electrical potential because the wire shorts them. Ions carry the matching current through the liquid. Charge leaving the carbon steel must equal charge arriving at the stainless steel. That balance sets the mixed potential.

If the liquid drop is negligible, the mixed potential is a weighted average of the two free-corrosion intercepts. That is the hand calculation. It gives one current for the whole anode.

If the liquid drop matters, the potential in the bath is no longer uniform. The finite-element model solves Laplace's equation for that potential, with a current law on each metal and insulation everywhere else. The bath size stays fixed. A mask changes how much stainless steel is exposed.

After the equations are solved correctly, the work turns to evidence. Public depth tables and published couple currents were audited. None of them matched the model closely enough for a numerical validation score. The honest result is a verified calculator, a clear list of failed comparisons, and a laboratory protocol for the measurement that is still missing.

## Step 1. Fix the question before writing code

The first decision was to keep one pair and one mechanism. Carbon steel against stainless steel in NaCl. Change exposed cathode area. Ask whether an early reading helps a later prediction.

That limit matters. Pitting, crevices, flow, wear, films and electromagnetic effects are real, and they are out of scope. A project that sketches five mechanisms usually checks none of them.

The audience is a corrosion engineer who needs to see the assumptions, not a dashboard of invented live values.

## Step 2. Build a slice that can be checked by hand

Before any mesh, the code solves the two-electrode mixed-potential problem. The invented check case uses equal areas, equal resistances and intercepts of −0.60 V and −0.40 V. The mixed potential must be −0.50 V and the current 0.0001 A. Triple the cathode area and the anode current density must rise from 0.10 to 0.15 A/m².

Those numbers are not alloy data. They prove the algebra, the signs and the units. One ampere per square metre is 100 microamperes per square centimetre. If that conversion is wrong, every later plot is wrong.

A graph of one verified case came next. The point was to have a working path from equations to a figure before adding data or a user interface.

## Step 3. Read the public evidence before choosing a target

The primary published study is Katona, Taylor and Schaller, Corrosion Science 269 (2026) 113938, with a Zenodo companion record. The files were downloaded, checksummed and audited before any target was chosen.

The workbook is smaller than the paper. It has depth endpoints, not time series, not raw profiles, and not galvanic currents. The depth column has no stated unit or spatial definition in the sheet itself. Blank cells are not zeros. One pair was reground between exposures, so the rows are not a continuous history of one surface.

That audit decided the later split. Depth could be used only as an exploratory empirical comparison. It could not be treated as finite-element validation.

## Step 4. Write the physics with signs and units

The spatial model is a rectangle of electrolyte above two adjacent metal strips and an insulating gap. The metal potential is common. The electrolyte potential is unknown.

Inside the liquid, conductivity times the potential gradient gives ionic current. On a metal, the net current follows a local law. In the baseline that law is linear: current density equals the departure from the free-corrosion intercept, divided by polarisation resistance. Positive current leaves the metal and enters the solution.

The weak form is written before assembly so the boundary sign is not guessed from a plot. Integrated anode current must cancel integrated cathode current. A peak on the mesh is a numerical boundary value. It is not a pit.

Faraday's law can turn a constant anodic current into an equivalent penetration. That conversion assumes the net galvanic current is the extra dissolution current. Isolated steel also corrodes. The model reports a galvanic-equivalent estimate, not total measured loss.

## Step 5. Verify the solver before comparing it with anyone's data

Verification asks whether the code solves the stated equations. Validation asks whether those equations describe a real couple. Mixing the two is the usual way a corrosion model becomes overconfident.

The checks include the hand cases, sign reversal when the geometry is mirrored, negligible current when both intercepts are equal, current balance, a high-conductivity limit against the uniform theory, and an independent slab with a known gradient. Three meshes are run with the geometry held fixed. Total current changed by 0.0152% between the finest two levels. The project target was 2%. That number checks the mesh. It is not an industry acceptance standard.

A mesh-sensitive peak is recorded and then not used as a design metric.

## Step 6. Run the numerical study, then try to validate it

The offline study varies the stainless-to-carbon area ratio and the conductivity, with the illustrative inputs held fixed. At 1 S/m, raising the ratio from 1 to 4 increased mean carbon-steel current by about 71%. Uniform theory predicted a doubling. The remote cathode contributes less once the liquid path is long. The last millimetre still carried more current than the mean.

Sensitivity runs show that the invented polarisation resistances move the mean more than conductivity or area over the chosen ranges. Those ranges are scenario envelopes. They are not measured confidence intervals.

The Katona depth rows were then compared with a simple empirical forecast. Using the first reserved condition to set a rate beat repeating the first depth on average, and it overstated the magnitude at every later exposure. One reground pair cannot support a claim of predictive accuracy.

A search for public carbon-steel / stainless-steel couple currents in NaCl followed. Fifteen candidates were screened against a written gate: matching metals, aqueous NaCl, measured galvanic current, reconstructable geometry, and polarisation data that cover the mixed potential. None passed. Chen and Ren (2017) measured couple currents near 50 µA/cm², but their stainless scans stop more than 0.3 V above the mixed potential, and the cell geometry is incomplete. Varela et al. (1996) measured a segmented profile. The carbon-steel side is higher near the joint. Equal section areas cannot balance the two sides, so absolute current was not scored.

No finite-element error against experiment is reported, because the inputs and the observations do not describe the same cell.

## Step 7. Keep invented replay separate from real coupons

A digital replay is useful only if a future reading cannot rewrite an earlier forecast. TideTrace stores the prediction first, then reveals the reading, then optionally updates one rate.

The public depth rows cannot be animated as sensor data from one specimen. The replay therefore uses invented readings, including a stale stamp, a duplicate time, the wrong units and a missing interval. Bad inputs are rejected. They are not filled with zero.

## Step 8. Show the calculation to someone who did not write it

The Streamlit app is an offline research prototype. It compares two masks on the same colour scale, shows the mesh and current arrows, and keeps evidence, replay and the engineering brief on separate pages. The Physics page now names the geometry, the illustrative kinetics and the Faraday conversion in cards, so the numbers are not buried in a raw parameter dump. The Evidence page lists the nine laboratory gates beside the withheld validation. The brief exports assumptions, inputs, figures and the validation status. It does not recommend a real design.

The colours follow the same reading. Copper is the anode. Teal is the cathode. Amber is withheld evidence. Navy and warm paper keep the page readable.

The interface uses computed results. A changed mask must change the cached case. An invalid input must not leave a stale plot on the screen.

## Step 9. Make the next measurement possible

The missing evidence is a fresh CS1018 / 304L pair in 0.1 M NaCl, with conductivity, uncoupled scans that cover the mixed potential, and zero-resistance current. Ratio 4 stays hidden until those inputs are frozen. Isolated carbon-steel controls are recorded separately.

The laboratory templates accept raw scan points, more than one scan per alloy, a 304L passive-state record, optional control coupons, and optional zero-resistance traces. Repeated scans produce an input envelope. That envelope is the spread of the measured curves. A couple current is integrated from a time series. A missing interval is not filled with zero.

## Step 10. Add the checks a real couple file still needs

After the solver was verified and the public files had been refused, the remaining risk was a laboratory record that looked complete and still described the wrong experiment. Two corrosion handbooks were used as a checklist: Ahmad, *Principles of Corrosion Engineering and Corrosion Control*, and Roberge, *Handbook of Corrosion Engineering*. They were not used as a source of alloy numbers.

The useful points were practical. Stainless steel must still be passive. A scan needs its reference, scan rate and IR record. An oxygen limit belongs to a named bath. Those points became gates.

Stainless scans that flatten on the cathodic branch supply a measured oxygen limit from the same coupons, bound to the recorded temperature, dissolved oxygen, aeration and stirring. The stainless steel must stay intact and noble to carbon steel, with a clear gap and mask edge, before a couple current is scored. The scan record must name the reference electrode, scan rate, Luggin distance and bath conditions. Every potential must sit on one documented laboratory scale. Raw scans are IR-corrected from a measured uncompensated resistance, unless the laboratory recorded that the drop was already compensated or negligible. A folded corrected scan is rejected.

Until those files exist, `study --lab` stops. It does not fill the gap with synthetic current. The Evidence page shows each gate as waiting for laboratory files.

## What the linear model can still get wrong

The baseline current law is local. Stainless steel at the couple potential is often far from its own free-corrosion intercept, in the oxygen-reduction region. An illustrative cathode cap of 0.33 A/m², borrowed from a different published case, drops the equal-area mean from 1.222 A/m² to 0.330 A/m². That cap is a warning about oxygen supply.

Scan interpolation is ready for real curves. If a scan is simply the linear law written as points, the nonlinear solver recovers the baseline. That checks the solver. Laboratory ingest then looks for a cathodic plateau on the stainless scans. A measured plateau replaces the borrowed cap. A scan that never flattens leaves the oxygen limit withheld.

## How to walk through the project

Start with this page, then [physics](physics.md) and [the research note](research-note.md). Run the verification command, then the offline study, then open the app and change the stainless mask from 1 to 4. Read the evidence page before quoting any comparison with published data. The remaining gap is experimental: measure couple current on fresh pairs, with independent scans, and only then score the model.

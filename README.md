# TideTrace

Carbon steel and stainless steel can sit in the same salt solution and look quiet while they are apart. Join them with a wire and the stainless steel becomes a cathode. The carbon steel becomes an anode and dissolves faster than it would alone. That extra attack is galvanic corrosion.

TideTrace asks one laboratory question. Keep the carbon steel the same size. Uncover more stainless steel. How much extra current must the steel supply, and where on the steel does that current leave the metal?

A single average is not enough. Current prefers the short path through the liquid, so the steel beside the stainless steel can carry more load than the far end. A uniform mixed-potential sum cannot show that. A spatial model can. The model still has to be checked against a measurement of the same quantity. A depth after grinding, a photograph, or a corrosion rate taken from a polarisation fit is not galvanic current.

This repository is an offline teaching case in aqueous NaCl. It is not natural seawater. It does not size cathodic protection, set inspection intervals, or declare a design safe.

![TideTrace running locally](outputs/dashboard.jpg)

## Why the work was done in this order

A corrosion model is easy to over-trust if the picture comes first and the checks come later. TideTrace therefore fixed the question, built a hand-checkable slice, audited the public files before choosing a target, wrote the signs and units, verified the solver, ran the numerical study, and only then compared anything with published numbers. Where the published quantity was different, or the geometry and kinetics were incomplete, the comparison was withheld.

The order matters because each later claim depends on the earlier one. A pretty map of current is useless if the anode and cathode currents do not cancel. A comparison with a depth table is useless if the table never recorded current.

## 1. Fix the question before writing code

The first decision was to keep one metal pair and one mechanism: carbon steel against stainless steel in NaCl. Change the exposed cathode area. Separately ask whether one early reading helps a later prediction.

Pitting, crevices, flow, wear, films and electromagnetic effects are real. They were left out on purpose. A project that sketches five mechanisms usually checks none of them. The reader needs to see the assumptions, not a dashboard of invented live values.

The laboratory picture is a generic coupon pair. There is no proprietary geometry, no vessel data, and no claim of design approval.

## 2. Build a slice that can be checked by hand

Before any mesh, the code solves the two-electrode mixed-potential problem. The metals share one potential because the wire shorts them. Charge leaving the carbon steel must equal charge arriving at the stainless steel.

The invented check case uses equal areas of 0.001 m², equal resistances of 1 Ω m², and intercepts of −0.60 V and −0.40 V. The mixed potential must be −0.50 V and the current 0.0001 A. Triple the cathode area and the anode current density must rise from 0.10 to 0.15 A/m².

Those numbers are not alloy data. They prove the algebra, the signs and the units. One ampere per square metre is 100 microamperes per square centimetre. If that conversion is wrong, every later plot is wrong.

A graph of one verified case came next, so there was a working path from equations to a figure before data or a user interface were added.

## 3. Read the public evidence before choosing a target

The primary published study is Katona, Taylor and Schaller, *Corrosion Science* 269 (2026) 113938, with the Zenodo companion record [10.5281/zenodo.20270506](https://doi.org/10.5281/zenodo.20270506). The files were downloaded, checksummed and audited before any target was chosen. Downloaded documents were treated as data, not as instructions.

The workbook is smaller than the paper. Sheet1 has 150 cells, 70 populated and 80 blank. It stores depth endpoints for four carbon-steel / stainless-steel conditions and one zinc / stainless-steel condition. It does not store time series, raw profiles, specimen identifiers, standard deviations or galvanic currents. The Depth column has no stated unit or spatial definition in the sheet itself. Blank cells are not zeros.

The paper methods say the pair was reground between exposures. The rows are therefore not a continuous history of one surface. That audit decided the later split. Depth could be used only as an exploratory empirical comparison. It could not be treated as finite-element validation.

## 4. Write the physics with signs and units

The spatial model is a 55 mm by 10 mm rectangle of electrolyte, extruded 10 mm, above two adjacent metal strips and a 2 mm insulating gap. The metal potential is common. The electrolyte potential is unknown.

Inside the liquid, conductivity times the potential gradient gives ionic current. On a metal, the baseline law is linear: current density equals the departure from the free-corrosion intercept, divided by polarisation resistance. Positive current leaves the metal and enters the solution. The free-corrosion intercept is a kinetic zero of net current. It is not a thermodynamic equilibrium potential.

The weak form is written before assembly so the boundary sign is not guessed from a plot. Integrated anode current must cancel integrated cathode current. A peak on the mesh is a numerical boundary value. It is not a pit.

Faraday's law can turn a constant anodic current into an equivalent penetration. That conversion assumes the net galvanic current is the extra dissolution current, with iron going to Fe²⁺, density 7870 kg/m³ and efficiency 1. Isolated steel also corrodes. The model reports a galvanic-equivalent estimate, not total measured loss.

The default intercepts, resistances and 1 S/m conductivity are illustrative teaching inputs. They are not fitted to Katona's depth rows.

## 5. Verify the solver before comparing it with anyone's data

Verification asks whether the code solves the stated equations. Validation asks whether those equations describe a real couple. Mixing the two is the usual way a corrosion model becomes overconfident.

The checks include the two hand cases, sign reversal when the geometry is mirrored, negligible current when both intercepts are equal, current balance, a high-conductivity limit against the uniform theory, and an independent slab with a known gradient. All eight checks passed.

Three meshes were run with the geometry held fixed. At equal areas and 1 S/m, 1,100, 4,400 and 17,600 triangles gave 122.238, 122.173 and 122.154 µA. The change between the finest two levels was 0.0152%. The project target was 2%. That number checks the mesh. It is not an industry acceptance standard. The largest scaled current imbalance was 9.62 × 10⁻¹². At 10,000 S/m the mean differed from uniform theory by 0.00093%.

A mesh-sensitive peak is recorded and then not used as a design metric.

## 6. Run the numerical study

The offline study varies the stainless-to-carbon area ratio and the conductivity, with the illustrative inputs held fixed. The bath size does not change. A mask changes how much stainless steel is exposed.

At 1 S/m the mean carbon-steel current rose from 0.431 A/m² at ratio 0.25, through 1.222 A/m² at equal areas, to 2.084 A/m² at ratio 4. Quadrupling the cathode from equal areas raised the mean by about 71%. Uniform theory predicted a doubling, from 1.333 to 2.667 A/m². The remote cathode contributes less once the liquid path is long. The last millimetre still carried more current than the mean: 2.238 A/m² at ratio 4.

At equal areas, halving and doubling both polarisation resistances produced a 0.637 to 2.257 A/m² scenario envelope. Equivalent changes in conductivity gave 1.129 to 1.275 A/m². Area changes gave 0.760 to 1.725 A/m². Those ranges are scenario envelopes from assumed inputs. They are not measured confidence intervals. They do say which measurement would reduce uncertainty first: the polarisation slopes.

The equal-area mean of 1.222 A/m² already exceeds the 0.33 A/m² oxygen limit quoted in the Katona companion reports for a different case. That is a warning about the linear law. It is not a measured limit for this teaching geometry.

## 7. Compare with published depth, and say what failed

For the 7 / 12.1 mm, 0.1 M pair, the first endpoint was used only as an exploratory baseline. Repeating that first depth gave a mean absolute error of 6.067 native Depth units on the three later exposures. A through-origin rate from the first point reduced the MAE to 4.149, and it overstated the depth magnitude at every later exposure. At day seven it predicted −19.63 against −13.85 observed.

Near day one, the longer stainless configuration had larger depth magnitudes at 0.1 M and at 1 M. Both lengths and the exact times differ, so that is a descriptive trend only. Higher salt coincided with lower depth magnitudes, in the direction reported in the paper. Raising conductivity in this model raises current. Salt also changes oxygen solubility, kinetics and films. Conduction alone cannot reproduce that chemistry.

The depth scalar and its units are insufficiently documented for matching to galvanic-equivalent penetration. No finite-element calibration against the workbook is claimed.

## 8. Search for published couple currents, then refuse a false score

A later search looked for public carbon-steel / stainless-steel galvanic currents in aqueous NaCl. Fifteen candidates were screened against a written gate: matching metals, aqueous NaCl, measured galvanic current, reconstructable geometry, conductivity metadata, and polarisation data that cover the mixed potential. None passed. No finite-element error against experiment was computed.

Chen and Ren (2017) measured Q345R coupled to 304 or 316L in 3.5% NaCl and reported currents near 50 µA/cm². Their polarisation scans ran only from −100 to +180 mV versus open circuit. The stainless mixed potentials lie 0.313 to 0.338 V below that scan floor. Electrode separation and bath geometry are omitted.

Varela, Kurata and Sanada (1996) measured a segmented SS400 / SUS304 profile in 3.5 wt% NaCl at 50 °C under CO₂. The carbon-steel magnitude is higher near the joint. The stainless-steel contrast is unresolved under a ±20 pixel reading shift. If every section had the same area, the two mean magnitudes would have to agree. They do not: about 0.149 A/m² on the steel and 0.413 A/m² on the stainless steel. Absolute current was therefore not scored.

Other candidates failed because they used seawater, mortar, pore solution, a third metal, flowing sand, acidic inhibitor tests, or a polarisation-derived corrosion rate in place of measured couple current.

## 9. Add scan kinetics without pretending they are alloy data

The linear law is a local approximation. Stainless steel at the couple potential is often far from its own free-corrosion intercept. TideTrace therefore also interpolates a polarisation scan inside the measured window and refuses to extrapolate beyond it. A Newton finite-element solve uses those curves.

If the scan is simply the linear law written as points, the nonlinear solver recovers the baseline. At equal areas both give 1.222 A/m². That checks the solver. It does not validate the alloy.

An illustrative cathode cap of 0.33 A/m², borrowed from the Katona reports, drops the equal-area mean to 0.330 A/m². At ratio 4 the capped mean is 1.32 A/m². That cap is a warning about oxygen supply. It is not a 304L measurement from this project.

When laboratory stainless scans are present, TideTrace looks for a cathodic plateau on those same curves. A plateau gives a measured i_L from the test alloy, bath and aeration. The cap is then applied to the scan law. If any stainless replicate has no plateau, the oxygen limit is withheld. The borrowed 0.33 A/m² value stays in the illustrative kinetics comparison only.

## 10. Keep invented replay separate from real coupons

A replay is useful only if a future reading cannot rewrite an earlier forecast. TideTrace stores the prediction first, then reveals the reading, then optionally updates one rate.

The public depth rows cannot be animated as sensor data from one specimen, because the pair was reground. The replay therefore uses invented readings, including a stale stamp, a duplicate time, the wrong units and a missing interval. Bad inputs are rejected. They are not filled with zero. On the invented series, the first update improves the next forecast and a later update makes it worse. That failure is kept.

## 11. Show the calculation to someone who did not write it

The Streamlit app is an offline research prototype. **Compare designs** puts two masks on the same colour scale. **Physics** shows the mesh, potential, current arrows, surface profile and the named geometry, kinetics and conversion cards. **Evidence** keeps verification, the published-current gate, the kinetics comparison, the nine laboratory gates and the withheld validation on one page. **Replay** steps through the invented readings. **Engineering brief** exports assumptions, inputs, figures and the validation status.

The interface uses computed results. A changed mask must change the cached case. An invalid input must not leave a stale plot on the screen. The brief does not recommend a real design.

The colours carry the reading. Deep navy is the working frame. Warm paper is the reading surface. Copper marks the carbon-steel anode. Teal marks the stainless cathode. Amber marks withheld evidence, so a missing validation stays visible as unfinished work.

![Physics page with named parameter cards](outputs/dashboard-physics.jpg)

![Evidence page with the withheld-validation banner](outputs/dashboard-evidence-top.jpg)

## 12. Make the next measurement possible

The missing evidence is a fresh CS1018 / 304L pair in 0.1 M NaCl, with measured conductivity, uncoupled scans that cover the mixed potential, and zero-resistance current. The carbon steel stays 10 × 10 mm. The gap stays 2 mm. Stainless masks give ratios 0.5, 1, 2 and 4. Ratio 4 stays hidden until the inputs are frozen. Isolated carbon-steel controls are recorded separately from couple current.

Until those files exist, `study --lab` stops. It does not fill the gap with synthetic current. No coupon from that protocol has been measured.

![Laboratory gates waiting for files](outputs/dashboard-evidence.jpg)

## 13. Add the laboratory checks that a textbook couple actually needs

After the solver and the public-data refusals were in place, the remaining risk was a laboratory file that looked complete and still described the wrong experiment. Two corrosion handbooks were used as a checklist, not as a source of alloy numbers: Ahmad, *Principles of Corrosion Engineering and Corrosion Control*, and Roberge, *Handbook of Corrosion Engineering*. The useful points were practical. A stainless cathode must still be passive. A polarisation scan is only as good as its reference, scan rate and IR drop. An oxygen limit belongs to a named bath. A couple current is a time series, not a single printed number.

Those points became gates. Each gate can withhold a specimen. None of them invents a missing measurement.

**Replicate scans.** One polarisation curve per alloy is not enough to know the input spread. Laboratory ingest builds one law per `scan_id`. When each alloy has at least two scans, every carbon-steel and stainless pair is pushed through the scan finite-element model. The result is an input envelope from the measured curves. A single scan withholds that envelope.

**Time-resolved couple current.** A zero-resistance ammeter records current against time. Optional `traces.csv` is integrated for charge. Duplicate timestamps, flagged rows and gaps longer than `max_gap_s` withhold that specimen. A missing interval is not filled with zero.

**Measured oxygen limit.** Stainless scans are searched for a cathodic plateau. The cathodic window starts 20 mV below the stainless intercept and must span at least 80 mV. The most cathodic third is accepted only when the current has risen, that third is flatter than the earlier branch, and `|j|` varies by at most 15%. A scan that is already flat across the whole cathodic window is also accepted. The cap is applied only when every stainless replicate shows a plateau. If any scan lacks a plateau, the oxygen limit is withheld. The borrowed 0.33 A/m² value is not substituted.

**Oxygen-limit bath binding.** A measured `i_L` is withheld unless dissolved oxygen is a numeric laboratory value. An accepted limit is stored with the recorded temperature, dissolved oxygen, aeration and stirring. It applies only to that bath.

**Passive 304L gate.** The coplanar model treats 304L as a passive cathode. `passive.csv` records open-circuit potential, appearance, pits or crevices, and, for coupled stainless coupons, a clear gap and mask edge. Stainless open-circuit potential must be noble to carbon steel on the same reference. A failed stainless record withholds that specimen. These checks are frozen laboratory rules. They are not a fitted potential threshold.

**Polarisation measurement record.** A scan is usable only with the record that produced it. Laboratory ingest requires temperature, dissolved oxygen, pH, aeration, stirring, reference electrode, filling solution, scan rate and Luggin distance.

**Reference conversion.** All scan, mixed and open-circuit potentials are shifted onto the common laboratory scale by the documented `reference_offset_V`. If the files are already on that scale, the offset is zero. The analysis does not insert a handbook conversion constant.

**IR correction.** The finite-element model already includes electrolyte resistance. The polarisation curves need their own IR record. `ir_method` must be `resistance`, `instrument` or `negligible`. Resistance correction uses the laboratory uncompensated resistance and scan-coupon area: `E = E_meas - j A Ru`. Positive `j` is anodic. If the instrument already compensated the drop, or the laboratory declared the remaining drop negligible, the scans are left unchanged and that choice is stored. A resistance is not invented from conductivity or Luggin distance. A correction that folds the scan is rejected.

**Ratio 4 hold.** The largest stainless mask stays out of the fit until the inputs are frozen. That hold is a laboratory rule, not a numerical convenience.

The templates for these files live in `data/lab/templates`. The protocol is `experiments/coupon-protocol.md`. The Evidence page lists each gate and its current status. Today every laboratory gate reads `waiting for laboratory files`.

## What this project can and cannot say

It can say that the hand calculation and the finite-element solver agree with their own checks. It can say that, with the illustrative inputs, more stainless area raises mean carbon-steel current, and that the rise is smaller than uniform theory predicts. It can say that published depth rows and published couple currents were not sufficient for a numerical validation score.

It cannot say that the illustrative kinetics are the kinetics of CS1018 or 304L. It cannot convert net couple current into total metal loss. It cannot treat a mesh peak as a pit. It cannot recommend a service design.

## Run it

Use 64-bit Python 3.12. The tested interpreter is 3.12.10 on Windows. Start from this directory.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps -e .
.\.venv\Scripts\python.exe -m tidetrace reproduce
.\.venv\Scripts\python.exe -m streamlit run app.py
```

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install --no-build-isolation --no-deps -e .
python -m tidetrace reproduce
python -m streamlit run app.py
```

Open the printed local URL. **Reset offline example** restores the default comparison. If port 8501 is busy, add `--server.port 8512`.

## Commands, and why each one exists

| Command | Why it is there |
|---|---|
| `python -m tidetrace verify` | Checks signs, balance, limits and mesh change before any data comparison |
| `python -m tidetrace study --offline` | Runs the area and conductivity scenarios with fixed illustrative inputs |
| `python -m tidetrace study --kinetics` | Compares the linear law with scan interpolation and an illustrative oxygen cap |
| `python -m tidetrace fetch` | Downloads the public Katona companion files |
| `python -m tidetrace audit` | Checks hashes and records what the workbook actually contains |
| `python -m tidetrace study --measured` | Makes the exploratory depth comparison, without calling it finite-element validation |
| `python -m tidetrace study --external` | Repeats the published-current screen and the validation gate |
| `python -m tidetrace study --lab` | Reads laboratory files if they exist; otherwise stops |
| `python -m tidetrace report` | Writes the engineering brief from computed cases |
| `python -m pytest -q` | Repeats the numerical and interface checks |
| `python -m ruff check src tests app.py` | Checks the Python style used in this repository |

`reproduce` regenerates verification, scenarios, sensitivity, synthetic replay and the brief. It does not invent laboratory currents. If the Zenodo files are missing, copy `READ_ME.txt`, `Experimental_Data.xlsx`, `CS_SS_0p1_M_LVK_R.docx` and `CS_SS_0p1_M_NPE_R.docx` into `data/raw` from [the companion record](https://zenodo.org/records/20270506), then run audit.

## Where the detail lives

| Page | What it is for |
|---|---|
| [Project story](docs/story.md) | The same sequence in a shorter narrative, including the later laboratory gates |
| [Physics](docs/physics.md) | Signs, weak form, Faraday conversion, scan interpolation, oxygen limit, passive gate, IR correction |
| [Research note](docs/research-note.md) | Question, verification, results, failures, next measurement |
| [Evidence](docs/evidence.md) and [data audit](docs/data-audit.md) | What was measured, and what was missing |
| [External validation](docs/external-validation.md) | Why public couple currents were not scored |
| [Coupon protocol](experiments/coupon-protocol.md) | The laboratory comparison that is still unmeasured |
| [Handover](docs/engineering-handover.md) | What an engineer can take from the current results |
| [Tutorial](docs/teach-me.md) | A worked calculation and checks to repeat by hand |

Public depth endpoints are derived from Ryan Katona, Zenodo v1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original study is [Katona, Taylor and Schaller (2026)](https://doi.org/10.1016/j.corsci.2026.113938). TideTrace does not claim experimental validation of penetration, COMSOL execution, or design approval.

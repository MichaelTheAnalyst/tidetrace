# Interview rehearsal

## About 90 seconds

TideTrace asks what happens to a fixed carbon-steel coupon when more connected stainless steel is exposed in salt solution. My starting point is charge balance. A larger cathode can support more reduction, so the steel has to supply more current. The simplest calculation treats each surface as uniform. It cannot tell us where that current enters the liquid.

The Python finite element model solves for the electrolyte potential. It lets me vary a mask while keeping the bath fixed. In one illustrative case, quadrupling cathode area raised mean current by about 71%. The last millimetre of steel carried more than the mean. To check the calculation, I can show the hand solution, current balance and a mesh refinement that changed total current by only 0.015%.

The difficult part was deciding what counted as evidence. The public workbook has depth endpoints. The paper explains that surfaces were reground. A separate extrapolation from the first endpoint beat repeating it on average but overstated damage at every later exposure. That is a useful failure. The model calculates net current, so I cannot claim validated total loss. My next experiment would measure coupled current and background corrosion separately on replicate coupons. This is an AI-assisted portfolio study using published data.

## Five-minute demonstration

|Elapsed|Actions and explanation|
|---|---|
|0–1 min|Click **Reset offline example**. Show 208.391 µA for 4×. Change **Exposed SS / CS area** to 1.0. Both maps coincide. Return to 4.0.|
|1–2 min|Select **Physics**, tick **Show triangular mesh**. Compare the dashed uniform line with the rising CS profile. Read the current balance. Select **Conductivity (S/m)** 0.3 and explain solution drop.|
|2–3 min|Select **Evidence**. Read the last relative change and show the three negative linear residuals. Explain the difference between net current and profile depth.|
|3–4 min|Select **Replay**, click **Restart replay**, then **Next reading** four times for duplicate, stale, wrong units and missing. Click twice more for improvement and failure.|
|4–5 min|Click **Reset offline example**, **Engineering brief**, **Generate brief**, **Download HTML**, then **Download CSV**. Explain the proposed laboratory comparison.|

## Twelve challenges

1. **Why does more cathode matter?** More area supports reduction at the same local overpotential. The shared potential shifts until total anodic and cathodic currents cancel.
2. **Why does current grow less than area?** Both electrodes polarise. Longer liquid paths also reduce the driving force at remote sites.
3. **What do finite elements add?** They resolve local voltage drop and strip loading. Uniform theory gives a useful limiting check.
4. **How do you know the sign is right?** Positive CS flux enters solution against the bottom outward normal. The integrated SS current cancels it. A slab checks the gradient independently.
5. **Verification or validation?** Hand calculations and convergence verify implementation. Validation requires an independent measurement of the same quantity with matching conditions.
6. **Why is the peak not a pit?** It is a boundary current value affected by geometry and mesh. Pit initiation and chemistry are absent.
7. **What could be seriously wrong?** Linear extrapolation may exceed oxygen supply. Conductivity alone ignores oxygen availability and changing films. A laboratory cap has to come from the stainless scans in the same bath.
8. **How would this transfer to COMSOL?** Set up secondary current distribution, common metal potential, insulating masks and equivalent boundary laws. Compare integrals after matching units, gauge and mesh. The source reports add reactions, deformation and transport. No COMSOL run is claimed.
9. **Why avoid fitting everything?** One scalar cannot identify both intercepts and both slopes. Independent polarisation curves would help.
10. **Is replay genuinely predictive?** Forecasts are saved before updates, and future changes cannot affect earlier forecasts. The illustrative readings are synthetic and the last update hurts.
11. **How would you teach a colleague?** Fix the bath, vary one mask, ask them to predict the sign, compare the mean and strip, then have them explain the limitation on the exported report.
12. **What did AI do?** It implemented and tested the project and drafted these notes. Describe only the checks and changes you personally repeated. Credit the original researchers for the measurements.


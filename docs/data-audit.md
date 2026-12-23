# Workbook audit before target selection

Ryan Katona, [Zenodo v1](https://zenodo.org/records/20270506), CC BY 4.0. See data/manifest.json and outputs/audit/grid.txt after audit. READ_ME points to the 0.1 M case, rounded 7:12. Use the 7 and 12.1 mm values in both Global Definitions tables and Sheet1.

Only Sheet1, A1:O10, 150 cells, 70 populated, 80 blank, no merges, formulas or formula caches. A1:A4 name Material, L_A, L_C and NaCl. Each block begins with those four values, then row 5 blank, row 6 Day and Depth, rows 7–10 paired values. D, G, J and M are spacers. N9:O10 empty. No zeros or duplicate times within a condition. No specimen identifiers, standard deviations, replicate columns, profiles, currents or explicit group-mean flag. Do not pool identical days across conditions.

|columns|couple|lengths mm|NaCl M|days|n|
|---|---|---|---|---|---|
|B:C|CS/SS|5.9 / 22.2|0.1|0.94–7.56|4|
|E:F|CS/SS|5.9 / 22.2|1|0.96–13|4|
|H:I|CS/SS|7 / 12.1|0.1|1.02–7|4|
|K:L|CS/SS|7 / 12.1|1|0.945–6.73|4|
|N:O|Zn/SS|13 / 13|1|5.3858–6.54|2|

The workbook omits depth units and spatial definition. Keep signed negative Depth in original units. The paper uses µm for depth but Table 1 gives modelled maxima. Do not import that table as observations or assume which statistic the workbook stores.

[Katona, Taylor and Schaller, Methods §§2.3–2.4](https://www.sciencedirect.com/science/article/pii/S0010938X26003471) supplies length and concentration units. CS1018 or commercially pure Zn against 304L, 6.35 mm wide, ≥6 mm thick, epoxy mounted, copper tape connection checked below 1 Ω, surfaces ground. Roughly 250 mL reagent NaCl in ultrapure water at room temperature. Rinsed, wiped and nitrogen dried, optical profilometry with levelling, nearest-neighbour filling and transverse scan averaging. One replicate per exposure, same pair reground to remove prior damage. No continuous accumulation. Exact temperature, reference for electrochemical inputs, surface finish and mapping from profile to workbook scalar unconfirmed here. Depth itself needs no reference electrode.


# Laboratory drop-in

No TideTrace coupon has been measured. Copy the templates, fill them from the laboratory record, and place the completed files in `data/lab/incoming/`.

Required files:

- `metadata.json`
- `currents.csv`
- `polarisation.csv` with raw `E_V` and `j_A_m2` points on one common reference. Use a distinct `scan_id` for each replicate. Two or more scans per alloy are required before a scan-replicate envelope is reported. Continue each stainless scan far enough cathodically for a current plateau if a measured oxygen limit is required.

Optional: `controls.csv` for isolated carbon-steel loss. Report that loss separately. Do not treat couple current as total dissolution.

Optional: `traces.csv` for the raw zero-resistance record. Columns are `specimen_id`, `time_s`, `current_A`, `mixed_V` and `flag`. The analysis integrates charge from that trace. Duplicate timestamps, non-increasing time, flagged rows and gaps longer than `max_gap_s` withhold that specimen. Missing intervals are not filled with zero. If `traces.csv` is absent, the summary charge in `currents.csv` is used and the decision records that choice.

Then run `python -m tidetrace study --lab` from the project root. Kinetics are taken from the uncoupled scans. Typed `ea`, `ec`, `ra` and `rc` are not required when raw scan points are present. A cathode cap is applied only when every stainless scan shows a cathodic plateau. The borrowed 0.33 A/m² value is not used as a laboratory limit. Record `dissolved_oxygen` in the metadata when it was measured.

The command stops if any required file is missing. It does not invent currents, fill gaps with zero, or substitute literature or synthetic rows. Keep ratio 4 currents out of the analysis until `ratio4_released` is true in the metadata. See [the coupon protocol](../../experiments/coupon-protocol.md).

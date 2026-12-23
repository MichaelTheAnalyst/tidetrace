# Laboratory drop-in

No TideTrace coupon has been measured. Copy the templates, fill them from the laboratory record, and place the completed files in `data/lab/incoming/`.

Required files:

- `metadata.json`
- `currents.csv`
- `polarisation.csv` with raw `E_V` and `j_A_m2` points on one common reference. Use a distinct `scan_id` for each replicate. Two or more scans per alloy are required before a scan-replicate envelope is reported.

Optional: `controls.csv` for isolated carbon-steel loss. Report that loss separately. Do not treat couple current as total dissolution.

Then run `python -m tidetrace study --lab` from the project root. Kinetics are taken from the uncoupled scans. Typed `ea`, `ec`, `ra` and `rc` are not required when raw scan points are present.

The command stops if any required file is missing. It does not invent currents, fill gaps with zero, or substitute literature or synthetic rows. Keep ratio 4 currents out of the analysis until `ratio4_released` is true in the metadata. See [the coupon protocol](../../experiments/coupon-protocol.md).

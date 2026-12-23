# TideTrace progress · 23 December 2026

Next runnable action from the project root is `.\.venv\Scripts\python.exe -m streamlit run app.py`. For a reproducibility run use `.\.venv\Scripts\python.exe -m tidetrace reproduce`. The latest tested browser session used port 8515.

|Phase|Status|Evidence|
|---|---|---|
|1 Laboratory question|PASS|PLAN.md and docs/research-note.md|
|2 Repository and vertical slice|PASS|pyproject.toml, requirements.txt, outputs/slice.png and tests/test_model.py|
|3 Evidence acquisition|PASS|data/manifest.json, docs/data-audit.md, docs/evidence.md, local outputs/audit/grid.txt and DOCX exports|
|4 Physics|PASS|docs/physics.md and src/tidetrace/model.py|
|5 Verification|PASS|outputs/checks.csv (8/8), outputs/verification.csv (0.0152% fine change)|
|6 Study|PARTIAL|experiments/coupon-protocol.md, outputs/kinetics.csv, outputs/external/fem-gate.json. Scan interpolation recovers the linear baseline. Illustrative oxygen cap lowers equal-area current from 1.222 to 0.330 A/m². No coupon has been measured|
|7 Replay|PASS|src/tidetrace/synthetic.py, outputs/synthetic-replay.csv and tests/test_replay.py|
|8 Interface|PASS|app.py, outputs/dashboard.jpg, outputs/brief.html, outputs/brief.csv and tests/test_app.py|
|9 Packaging and teaching|PASS|README.md, docs/engineering-handover.md, docs/teach-me.md, docs/interview.md, docs/ownership.md and tests/|

## Execution log

- git status found no repository. git init required sandbox approval. Final git status --short -uall showed project assets only, with raw data, audit extracts and environments ignored. No commits, pushes or publication.
- python -m venv .venv, uv pip install --python .venv/Scripts/python.exe numpy scipy pandas openpyxl scikit-fem matplotlib plotly streamlit pytest ruff python-docx requests setuptools, python -m pip freeze > requirements.txt, python -m pip install --no-build-isolation --no-deps -e . Cache permissions and braces in the sandbox temp path required approved retries. python -m pip check passed.
- python -m pytest -q passed 3 tests for the initial case, then 11 after verification and 13 with replay. Graph created with field() and Matplotlib. First hand and spatial results in outputs/checks.csv and verification.csv.
- python -m tidetrace fetch needed network approval after DNS failure. Alternate file URL resolved an NPE timeout. python -m tidetrace audit verified all four checksums. Inspected grid, source text, report tables and embedded equation images. Measured Depth has no explicit scalar definition or units in the workbook.
- python -m tidetrace verify passed. python -m tidetrace study --measured produced 18 source rows and 3 empirical test predictions. python -m tidetrace study --offline initially exposed a duplicate strip key. Renamed the input strip_m and reran successfully with 15 scenarios and 6 sensitivities. python -m tidetrace report and python -m tidetrace reproduce succeeded. Inspected scenario and residual plots and corrected tick overlap.
- python -m streamlit run app.py started. Browser timed out on sandbox port 8501. Retried on loopback with --server.port 8512 outside the sandbox, verified the maps and captured outputs/dashboard.jpg. Adjusted AppTest path relative to tests. 14 tests passed including changed mask, reset, replay and downloads.
- uv venv .venv/smoke --python .venv/Scripts/python.exe and uv pip install --offline --python .venv/smoke/Scripts/python.exe -r requirements.txt restored 54 packages. After adding regression tests, python -m pytest -q passed 17/17 in the main environment and 17/17 in the clean environment with PYTHONPATH=src. Ruff check src tests app.py passed. Local logs in outputs/tests.log, endpoint.log and reproduce.log.
- Continued Phase 6. Searched public CS/SS NaCl couple data. Downloaded Chen and Ren 2017, Nejneru 2019 and Sato 2015 PDFs into ignored data/raw and checked PDF headers and SHA-256. Wrote experiments/fem-gate-protocol.md before scoring. python -m tidetrace study --external withheld FEM validation: 15 candidates, 0 passed. Chen stainless scans miss the mixed potential by 0.313 to 0.338 V. No FEM error was reported. python -m pytest -q passed 22/22. ruff check src tests app.py passed.
- Repeated verify, study --offline, study --measured, study --external, report, pytest and ruff. All checks passed again. Wrote experiments/coupon-protocol.md and data/lab templates. python -m tidetrace study --lab stopped because incoming laboratory files are absent and did not substitute synthetic currents. After adding lab ingest tests, python -m pytest -q passed 26/26. ruff check src tests app.py passed. No laboratory coupon was exposed.
- Added scan interpolation, Newton finite elements and an illustrative 0.33 A/m² cathode cap. python -m tidetrace study --kinetics wrote outputs/kinetics.csv and kinetics.png. Scan means matched the linear baseline. Limited equal-area mean was 0.330 A/m². Lab ingest now derives ea, ec, ra and rc from raw scans and reports isolated control loss separately. python -m pytest -q passed 31/31. ruff check src tests app.py passed. WSL reported a Linux kernel, but bash/python3 were not available for a Linux package test.
- First authenticity increment: replicate polarisation scans. Lab ingest now builds one law per scan_id, reports Ecorr and Rp per replicate, and, when each alloy has at least two scans, propagates every CS×SS pair through the scan FEM as an input envelope. A single scan withholds that envelope. python -m pytest -q passed 32/32.

## Remaining work

No software blocker. Physical validation still needs the coupon measurements defined in experiments/coupon-protocol.md. Drop completed files into data/lab/incoming and run `.\.venv\Scripts\python.exe -m tidetrace study --lab`. The empirical endpoint comparison uses only one reground pair. Default linear kinetics, geometry, scenario envelopes and the oxygen cap remain illustrative. Optional nonlinear transport and COMSOL comparisons were not run. Windows Python 3.12.10 tested. WSL on this machine has only a stopped docker-desktop distribution, so Linux package instructions remain untested. Masood's personal review and the laboratory exposures remain outstanding. Next runnable action remains `.\.venv\Scripts\python.exe -m streamlit run app.py`.

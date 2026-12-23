# TideTrace

Carbon steel and stainless steel can share a salt bath and still behave quietly until a wire connects them. After that connection the stainless steel supports reduction, and the carbon steel supplies the matching dissolution current. TideTrace asks what happens when the carbon steel stays the same size and more stainless steel is uncovered: how large the current becomes, and where it leaves the steel.

The short answer from the illustrative model is that more cathode raises the load, but not in proportion to area, and the steel beside the gap carries more than the average. The longer answer is in [the project story](docs/story.md). That page starts with the reason for the work, then walks through each step and why it was done in that order.

![TideTrace running locally](outputs/dashboard.jpg)

This is an offline laboratory teaching case in aqueous NaCl. It is not natural seawater, not a protection design, and not a validated prediction of service life.

## Why the work is ordered this way

A spatial corrosion model is easy to over-trust. TideTrace therefore checks the algebra first, reads the public data before choosing a target, verifies the finite-element solver, and only then compares anything with measurements. Where the published numbers are a different quantity, or the geometry and kinetics are incomplete, the comparison is withheld.

At 1 S/m, quadrupling the exposed stainless area from the equal-area case raised simulated mean carbon-steel current by about 71%. Uniform theory predicted a doubling. That difference is why the spatial model exists. It is not evidence that the illustrative kinetics are right for a real alloy.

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

Open the printed local URL. **Reset offline example** restores the default comparison.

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

`reproduce` regenerates verification, scenarios, sensitivity, synthetic replay and the brief. It does not invent laboratory currents. If the Zenodo files are missing, copy them into `data/raw` from [the companion record](https://zenodo.org/records/20270506), then audit.

## Where to read next

| Page | What it is for |
|---|---|
| [Project story](docs/story.md) | Why the project exists, and why each step is in that order |
| [Physics](docs/physics.md) | Signs, weak form, Faraday conversion, scan interpolation |
| [Research note](docs/research-note.md) | Question, verification, results, failures, next measurement |
| [Evidence](docs/evidence.md) and [data audit](docs/data-audit.md) | What was measured, and what was missing |
| [External validation](docs/external-validation.md) | Why public couple currents were not scored |
| [Coupon protocol](experiments/coupon-protocol.md) | The laboratory comparison that is still unmeasured |
| [Handover](docs/engineering-handover.md) | What an engineer can take from the current results |

Public depth endpoints are derived from Ryan Katona, Zenodo v1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original study is [Katona, Taylor and Schaller (2026)](https://doi.org/10.1016/j.corsci.2026.113938). TideTrace does not claim experimental validation of penetration, COMSOL execution, or design approval.

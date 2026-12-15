# MBS — Model-Based Simulation of a Rotary Blood Pump

Research reconstruction of:

> Bakouri et al. (2022), *In Silico Evaluation of a Physiological Controller for a Rotary Blood Pump Based on a Sensorless Estimator*, Applied Sciences 12(22), 11537.  
> DOI: https://doi.org/10.3390/app122211537

## Start here

Run [MBS Paper Simulation](notebooks/MBS_PAPER_SIMULATION.ipynb), the repository’s single notebook. In Kaggle, enable Internet, select a CPU runtime and run all cells. Each run places its diagnostics in a fresh directory under `MBS_END_TO_END_OUTPUTS/` and writes `MBS_END_TO_END_RESULTS.zip`.

The notebook verifies the pinned model, shows the paper baselines and schedules, and runs open-loop and sampled closed-loop smoke checks. It also runs Constant Speed, HF/Rest and HF/Exercise through 80 s with a documented engineering approximation. The selected engineering trial prioritizes Rest pressure and Exercise flow. Exercise flow still changes in the wrong direction. Read `paper_comparison.csv` in the ZIP. The CLI equivalent is `python scripts/run_paper_simulation.py --motor-observer --paper-reference --shared-aortic-trial`. The unflagged CLI retains the original baseline.

For the verified Kaggle status and new-chat handoff, start with [NEXT_STEPS.md](NEXT_STEPS.md). See the [paper-to-code map](paper/REFERENCE.md), [reference data](paper/REFERENCE_DATA.md) and [runtime map](PROJECT_STATUS.md).

## Repository map

| Path | Purpose |
|---|---|
| `src/mbs/` | Reusable model, estimator, controller, integration and scenario modules |
| `scripts/` | Command-line research diagnostics and simulation runners |
| `tests/` | Unit and integration regression tests |
| `tools/` | Evidence and Notebook validation utilities |
| `config/` | Target-paper schedules, provenance records and clearly labelled smoke/reference fixtures |
| `paper/` | Equation, parameter, source and paper-evidence audits |
| `reports/` | Curated, dated scientific and software audit reports |
| `notebooks/` | Paper simulation notebook for Kaggle and CI |
| `legacy/` | Compressed, SHA-verified selected V1.0.15 CVS source |
| `artifacts/` | Portable V1.0.21 provenance and integrity manifest |

See the README files inside `config/`, `paper/`, `reports/` and `notebooks/` for the detailed indexes.

## Local setup and checks

Python 3.11 is the CI reference runtime.

```bash
python -m venv .venv
# Activate the environment, then:
python -m pip install -r requirements-dev.txt
python tools/validate_evidence.py
python tools/validate_notebooks.py
PYTHONPATH=src python -m unittest discover -s tests -v
```

The end-to-end Notebook is executed headlessly in GitHub Actions using `nbclient`. The CI workflow also stores generated diagnostics and the result bundle as run artifacts.

## Reuse and citation

The repository currently has no `LICENSE` file. No open-source reuse license is implied; add an explicit license only after the repository owner selects one. Cite the target article above when discussing the scientific method being reconstructed.

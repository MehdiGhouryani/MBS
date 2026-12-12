# MBS — Model-Based Simulation of a Rotary Blood Pump

Research reconstruction of:

> Bakouri et al. (2022), *In Silico Evaluation of a Physiological Controller for a Rotary Blood Pump Based on a Sensorless Estimator*, Applied Sciences 12(22), 11537.  
> DOI: https://doi.org/10.3390/app122211537

## What this repository contains

A modular research implementation of the cardiovascular system (CVS), rotary blood-pump and motor coupling, estimator structure, Fuzzy-PI controller, scenario schedules, numerical integration tools, source-evidence records, and reproducible software diagnostics.

**Scientific status:** the software stack is substantially implemented and its automated checks pass. Full physiological reproduction is not established. Target pump/motor parameters, numeric ARX and Kalman settings, PWM-to-voltage mapping, source-calibrated full-system initial states, and the target V_total-to-compartment transition mapping remain unresolved. Synthetic actuator fixtures are used only for software smoke tests.

## Start here

### Main research Notebook

[**MBS End-to-End Kaggle Research Notebook**](notebooks/MBS_END_TO_END_KAGGLE_NOTEBOOK.ipynb)

This is the primary interactive execution and analysis entry point. It pins a source commit and performs:

1. Environment bootstrap and legacy CVS source-integrity verification.
2. Evidence-register validation and unit tests.
3. Table 3 baseline construction and Table 4 reference-target inspection.
4. Scenario schedule and pre-transition initial-state provenance audits.
5. Static V_total allocation sensitivity diagnostics.
6. Short open-loop and sampled closed-loop software smoke tests.
7. Full 16-state HF/Rest and HF/Exercise periodic software smoke tests.
8. Figures, machine-readable run manifest, report, and ZIP export.

The Notebook has executed successfully in GitHub Actions (run [49007583903](https://github.com/MehdiGhouryani/MBS/actions/runs/49007583903)); the resulting artifact is retained for 90 days. This is a GitHub-hosted execution, **not** a Kaggle-hosted execution receipt.

For Kaggle: open the Notebook, enable Internet for the initial source clone, select a CPU runtime, and run all cells. Outputs are written under `/kaggle/working/MBS_END_TO_END_OUTPUTS` and `/kaggle/working/MBS_END_TO_END_RESULTS.zip`.

### Compact smoke runner

[MBS GitHub Reproduction Runner](notebooks/MBS_GITHUB_REPRODUCTION_RUNNER.ipynb) is a smaller diagnostic notebook for source bootstrap, evidence/tests, short integration checks, and the full coupled periodic smoke script. It is not the primary analysis Notebook.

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
| `notebooks/` | Primary research Notebook and compact smoke runner |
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

## Provenance and scientific interpretation

- Source-derived values, related-paper references, provisional digitizations and synthetic test fixtures are kept distinct.
- The selected CVS source is compressed in `legacy/`; its decompressed SHA-256 is checked by the loader.
- The recovered V1.0.21 portable Core archive contains 90 source files and passed its recorded 199/199 package QA, but the full archive and its self-contained original Notebook are not yet committed as separate source files here.
- A passing software test, converged smoke run or executable Notebook does not establish physiological validity or reproduce the target paper's 60–70 s transitions.

Current state and scientific blockers: [PROJECT_STATUS.md](PROJECT_STATUS.md) and [NEXT_STEPS.md](NEXT_STEPS.md). Development constraints: [DEVELOPMENT_RULES.md](DEVELOPMENT_RULES.md).

## Reuse and citation

The repository currently has no `LICENSE` file. No open-source reuse license is implied; add an explicit license only after the repository owner selects one. Cite the target article above when discussing the scientific method being reconstructed.

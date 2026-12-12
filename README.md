# MBS — Model-Based Simulation of a Rotary Blood Pump

Research reconstruction of:

> Bakouri et al. (2022), *In Silico Evaluation of a Physiological Controller for a Rotary Blood Pump Based on a Sensorless Estimator*, Applied Sciences 12(22), 11537.  
> DOI: https://doi.org/10.3390/app122211537

## Repository scope

This repository contains a modular reconstruction of the CVS–pump model, estimator architecture, Fuzzy-PI controller, scenario schedules, integration harnesses and scientific evidence notes.

The V1.0.21 portable Core and its self-contained Notebook were recovered from an earlier project conversation and independently revalidated locally:
- 90 Core source files.
- 199/199 package QA checks pass.
- 10/10 portable-manifest payloads verify by SHA-256.
- The original four-cell Notebook executes locally without an external dataset.

The original full Core ZIP and its self-contained V1.0.21 Notebook are not yet committed to this repository; the maintained GitHub-based reproduction runner is committed under notebooks/. The repository currently includes the selected V1.0.15 CVS kernel from that package, stored in compressed SHA-verified form under legacy/. See artifacts/V1_0_21_ARTIFACT_MANIFEST.json.

## Current scientific status

The software architecture is substantially implemented, but full paper reproduction is not complete. Target motor/pump parameters, ARX coefficients, Kalman noise/gain data, PWM voltage mapping and validated transition initial states remain unavailable or unresolved. The synthetic HF/Rest and HF/Exercise diagnostics are documented as engineering smoke tests, not scientific validation.

See:
- Project status: PROJECT_STATUS.md
- Next steps: NEXT_STEPS.md
- Full-source re-execution and transition audit: reports/FULL_SOURCE_REEXECUTION_AND_TRANSITION_AUDIT.md

## Reproducible notebook

Open [MBS GitHub Reproduction Runner](notebooks/MBS_GITHUB_REPRODUCTION_RUNNER.ipynb). It clones a pinned repository commit, runs evidence validation and the test suite, then executes short open-loop CVS–pump and sampled closed-loop smoke tests. Enable the optional long HF/Rest diagnostic only when you want to inspect the known synthetic-parameter domain failure. Kaggle Internet must be enabled for the initial clone.

## Install and test

    python -m pip install -r requirements.txt
    python tools/validate_evidence.py
    PYTHONPATH=src python -m unittest discover -s tests -v

GitHub Actions checks evidence validation and the repository unit tests. These checks do not substitute for physiological validation.

## Development rules

- Work on main as specified by the project.
- Keep source-derived values separate from engineering assumptions.
- Never invent unpublished parameters.
- Report software tests and scientific validation separately.

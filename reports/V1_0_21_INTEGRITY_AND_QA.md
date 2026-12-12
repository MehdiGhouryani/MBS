# V1.0.21 portable snapshot verification

Date: 2026-12-12

## Integrity

The supplied portable archive manifest was checked against every listed payload:

- Manifest entries verified: 10/10
- Core archive SHA-256: c6d9d2586953979e65c0af535e3442dd60b8b7c94995a2503c179e9b85b1ca0f
- Self-contained Notebook SHA-256: 99559e7ba1b394e62890a4cf24d9b920ba8418048a4821770bd0214661ac1142
- Core archive size: 232,892 bytes
- Notebook size: 319,359 bytes

## Package QA

Command: python run_package_checks.py
Working directory: extracted MBS_V1_0_21_CORE
Exit code: 0

Result: 199/199 checks passed.

| Component | Result |
|---|---:|
| Core | 42/42 |
| Topology structure | 6/6 |
| Figure 1 branch evidence | 15/15 |
| Numeric provenance policy | 6/6 |
| Three-scenario screen | 15/15 |
| Poincare candidate audit | 19/19 |
| Poincare reproducibility | 14/14 |
| Archived long-run evidence | 15/15 |
| Multi-scenario self-tests | 9/9 |
| Multi-scenario evidence audit | 24/24 |
| Paper evidence objective contract | 26/26 |
| Objective utility tests | 8/8 |

Baseline status: PASS_WITH_PHYSIOLOGY_WARNINGS
Automatic fit: BLOCKED_FOR_AUTOMATIC_FIT

## Scope and limitations

This verifies the integrity and package-level checks of the supplied V1.0.21
portable snapshot. It does not establish that the entire snapshot has been
imported into this GitHub repository, that the notebook has run in Kaggle,
that all long-duration replays were recomputed, or that the paper has been
fully reproduced.

The package runner also emitted a host spreadsheet-runtime warmup traceback
during Python startup; the project command itself exited with code 0 and
reported all 199 checks as passed.

# Snapshot provenance — MBS V1.0.21

The original portable archive supplied for this project contained 12 top-level entries:

- `MBS_V1_0_21_CORE.zip` (92 files)
- `MBS_V1_0_21_KAGGLE_SELF_CONTAINED.ipynb`
- `MBS_V1_0_21_EVIDENCE_QA.json`
- `MBS_V1_0_21_OBJECTIVE_READINESS.json`
- `MBS_V1_0_21_PACKAGE_QA.json`
- `MBS_V1_0_21_PAPER_EVIDENCE.csv`
- `MBS_V1_0_21_SOURCE_CONFLICTS.csv`
- `MBS_V1_0_21_TECHNICAL_REPORT_FA.md`
- `MBS_V1_0_21_EXECUTION_REPORT_FA.md`
- `PORTABLE_MANIFEST.json`
- `README_FA.md`
- `SHA256SUMS.txt`

The source Core includes Plant, time-domain integration, topology audits, periodic initial-state analysis, multi-scenario identifiability, paper-evidence objective utilities, scripts, tests, configuration, and archived reports.

## Transfer state

The archive has been inspected and its package QA has been executed locally in this session (199/199 PASS). The source snapshot has **not yet been committed byte-for-byte into this repository**. Do not treat the repository bootstrap as a complete code migration.

The next migration action is to add the source modules, configs, tests, reports and the self-contained Kaggle notebook while preserving their original checksums. Then rerun the package tests from the repository checkout.

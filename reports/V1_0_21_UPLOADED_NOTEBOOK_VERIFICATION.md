# Uploaded V1.0.21 Notebook Verification

Date: 2026-12-12

## Artifact identity

- Uploaded file: MBS_V1_0_21_KAGGLE_SELF_CONTAINED.ipynb
- Notebook size: 319,359 bytes
- Notebook SHA-256: 99559e7ba1b394e62890a4cf24d9b920ba8418048a4821770bd0214661ac1142
- Release: V1.0.21
- Scientific core: 1.0.15+instance-parameter-injection+independent-pulmonary-branch-injection+paper-evidence-objective-contract
- Embedded Core ZIP size: 232,892 bytes
- Embedded Core ZIP SHA-256: c6d9d2586953979e65c0af535e3442dd60b8b7c94995a2503c179e9b85b1ca0f

## Integrity and local execution

The notebook's embedded Core archive was extracted and independently checked:

- Manifest-declared files: 90
- Manifest files verified by exact size and SHA-256: 90/90
- Missing or mismatched files: 0
- `python run_package_checks.py`: exit code 0
- Package QA: 199/199
- Release status: PASS_WITH_PHYSIOLOGY_WARNINGS
- Calibration decision: BLOCKED_FOR_AUTOMATIC_FIT

A host spreadsheet-runtime warmup traceback appeared during Python startup, but the package runner itself exited successfully and reported all checks passed.

## Important scope limits

- The notebook release metadata explicitly records Kaggle V1.0.21 execution as NOT_YET_RUN. Local execution does not establish a Kaggle run.
- The notebook's optional Poincare recomputation, full 60-second scenario replay and multi-scenario sensitivity rerun switches are all False by default.
- The archived 84 finite-difference integrations are audited as evidence; they are not recomputed by the default quick QA.
- Therefore, 199/199 is package/evidence QA, not proof of full paper reproduction or fresh completion of all long numerical workloads.

## Relationship to the current GitHub audit

The embedded `src/MBS_TARGET_PLANT_V1_0_15.py` is 58,352 bytes and has SHA-256:

`1ce938e851034e12d08427e36c3c1c4b3fa89de41e5e73ae5fa89f9d245c90b3`

This exactly matches the selected V1.0.15 CVS source already audited in this repository. Accordingly, the earlier runtime finding remains applicable: V_total_ml is present in the scenario schedule, but it is not consumed by pressure_state() or volume_rhs(); the actual total-storage-volume change is introduced through the separate proportional external sink. V1.0.21 does not fix this physiological model-wiring gap.

## Repository handling

This report records verification of the user-supplied self-contained notebook. The complete 90-file Core payload and notebook have not yet been committed as standalone repository files; source migration remains a separate repository task.

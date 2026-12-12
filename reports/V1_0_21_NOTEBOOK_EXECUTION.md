# V1.0.21 self-contained Notebook execution

Date: 2026-12-12

## Execution

Notebook: MBS_V1_0_21_KAGGLE_SELF_CONTAINED.ipynb
Execution method: local Jupyter kernel via nbclient
Cells: 4
Elapsed time: 18.66 seconds
Result: PASS

## Bootstrap verification

- Bootstrap status: SELF_CONTAINED_PASS
- External dataset required: false
- Embedded core payload: 232,892 bytes
- Embedded payload SHA-256: c6d9d2586953979e65c0af535e3442dd60b8b7c94995a2503c179e9b85b1ca0f
- Embedded core files verified: 90

## Package QA

- Core QA: 42/42
- V1.0.21 package QA: 199/199
- Release status: PASS_WITH_PHYSIOLOGY_WARNINGS
- Automatic fit: BLOCKED_FOR_AUTOMATIC_FIT

## Optional workloads

The following switches remained false, as configured in the supplied notebook:

- Poincare recomputation
- Full 60-second scenario replay
- Multi-scenario sensitivity rerun

Therefore this execution confirms the self-contained bootstrap and quick package QA,
not the long-duration scientific replays.

## Environment note

The host Python startup emitted a spreadsheet-runtime warmup traceback before
and during kernel startup. All four notebook cells still executed successfully,
and the notebook's own bootstrap and QA commands returned success.

## Scope

This was a local kernel execution. It does not confirm execution in a Kaggle
account/runtime, and it does not establish full reproduction of the target paper.

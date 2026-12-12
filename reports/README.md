# Curated research and execution reports

This directory stores durable Markdown audit reports. Runtime-generated JSON diagnostics and Notebook exports are intentionally excluded from version control and are retained as local outputs or GitHub Actions artifacts instead.

## Baselines and package provenance

- `BASELINE_2026-12-12.md`: original portable-package baseline.
- `V1_0_21_BASELINE.md`: compact summary of the V1.0.21 package baseline.
- `V1_0_21_INTEGRITY_AND_QA.md`: portable manifest and 199-check verification.
- `V1_0_21_UPLOADED_NOTEBOOK_VERIFICATION.md`: original user-supplied self-contained Notebook verification.
- `V1_0_21_NOTEBOOK_EXECUTION.md`: local execution record for the original four-cell Notebook.
- `MBS_V1_0_21_CORE_RECOVERY_AUDIT.md`: recovered Core archive audit.

## Runtime and transition evidence

- `FULL_SOURCE_REEXECUTION_AND_TRANSITION_AUDIT.md`
- `LEGACY_CORE_SCIENTIFIC_AUDIT.md`
- `V1_0_15_RUNTIME_PARAMETER_AUDIT.md`
- `V1_0_21_FRESH_REEXECUTION_AUDIT.md`
- `V1_0_21_HF_PRETRANSITION_POINCARE_CANDIDATES.md`

## Coupled software diagnostics

- `REAL_CVS_COUPLING_SMOKE_TEST.md`
- `V1_0_21_FULL_COUPLED_POINCARE_SOLVER.md`
- `V1_0_21_VTOTAL_ALLOCATION_SENSITIVITY.md`

## Reading rule

Reports are dated evidence snapshots, not interchangeable current-status summaries. For the current implementation state and remaining scientific blockers, start with the root `PROJECT_STATUS.md`; for the active work queue, use `NEXT_STEPS.md`. A successful software run is not a physiological validation claim.

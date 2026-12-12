# MBS project status

Last updated: 2026-12-12

## Verified baseline (supplied portable snapshot)

- Baseline version: V1.0.21
- Local package QA: 199/199 PASS (re-run in the supplied package)
- Scientific status: PASS_WITH_PHYSIOLOGY_WARNINGS
- Automatic calibration: BLOCKED_FOR_AUTOMATIC_FIT
- Kaggle V1.0.21: not yet independently confirmed
- Repository CI bootstrap: passing

The V1.0.21 snapshot contains a 10-storage / 2-algebraic-node cardiovascular plant, 15 circuit branches, scenario and time-domain runners, Poincare initial-state tools, multi-scenario sensitivity analysis, 34 paper evidence anchors, and 8 source conflicts.

## Current reconstruction gaps

1. Pump flow in the baseline plant is prescribed; the full motor/pump dynamics are not coupled to the CVS.
2. ARX/RLS and Kalman estimator coefficients are not published in the target paper and the complete estimator is not reconstructed.
3. The complete Mamdani Fuzzy-PI membership functions and rule base are not yet connected to the physical loop.
4. Table 4 pressure statistics are not explicitly defined by the paper.
5. Full compartment initial volumes and raw waveforms are not available in the paper materials reviewed.
6. Several motor/pump coefficients and estimator matrices are not numerically published.
7. Figures 5–7 still require traceable digitization and uncertainty estimates.
8. Source conflicts (including Qr amplitude and exercise reference-flow transcription) must remain explicit until resolved by evidence.

## Work completed in the current repository

- Repository bootstrap and evidence-register validation.
- Explicit-parameter implementations of motor Eq. (1), mechanical Eq. (2), and pump-head Eq. (3) in src/mbs/pump_motor.py.
- Six unit tests covering the equation forms, input domains, finite outputs, and the absence of guessed defaults.
- CI now runs the unit-test suite.

Important: the new motor/pump functions are component-level only. They are not yet connected to the cardiovascular ODE and do not constitute closed-loop reproduction.

## Next steps

1. Transfer the complete V1.0.21 source snapshot and re-run its 199 checks from the repository.
2. Map and simplify the baseline module/API structure without changing validated behaviour.
3. Establish a consistent SI/internal-unit boundary for the coupled pump/cannula model.
4. Reconstruct the hydraulic flow state and couple it to the CVS.
5. Reconstruct the estimator and Fuzzy-PI with traceable coefficient provenance.
6. Reproduce the three paper scenarios and compare waveforms and reported metrics.
7. Deliver a self-contained Kaggle notebook and validation report.

## Completion standard

Passing software tests or executing a notebook is not sufficient. Completion requires an integrated closed-loop model, three scenario runs, comparison against paper evidence, and an explicit account of limitations caused by unpublished source data.

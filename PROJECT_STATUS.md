# MBS project status

Last updated: 2026-12-12

## Verified baseline (supplied portable snapshot)

- Baseline version: V1.0.21
- Local package QA: 199/199 PASS (re-run in the supplied package)
- Scientific status: PASS_WITH_PHYSIOLOGY_WARNINGS
- Automatic calibration: BLOCKED_FOR_AUTOMATIC_FIT
- Kaggle V1.0.21: not yet independently confirmed

The V1.0.21 snapshot contains a 10-storage / 2-algebraic-node cardiovascular plant, 15 circuit branches, scenario and time-domain runners, Poincare initial-state tools, multi-scenario sensitivity analysis, 34 paper evidence anchors, and 8 source conflicts.

## Repository implementation completed

- Repository bootstrap and evidence-register validation.
- Explicit-parameter implementations of motor Eq. (1), mechanical Eq. (2), and pump-head Eq. (3).
- Six unit tests for motor/pump equation forms, input domains, finite outputs, and no guessed defaults.
- Generic SISO ARX predictor with explicit orders, delays, histories and coefficients.
- Recursive least-squares updates and a two-stage ARX cascade interface.
- Fixed-gain state observer implementing target-paper Eq. (5).
- Seven-set Mamdani inference using the target paper's Table 2 rule matrix and discrete Center-of-Area defuzzification.
- Nine new estimator/FIS tests pass locally using synthetic fixtures.
- GitHub Actions runs evidence validation and unit tests.

## Current reconstruction gaps

1. The full V1.0.21 source snapshot and self-contained Notebook are not yet imported into this repository.
2. Pump flow in the baseline plant is prescribed; motor/pump dynamics are not yet coupled to the CVS.
3. The target article does not publish numerical ARX coefficients, orders, delays, sampling interval, or A/B/C/Kf matrices.
4. A related paper details a two-stage PWM -> rotor-speed pulsatility -> pump-flow ARX architecture with RLS; this is an architectural cross-reference only.
5. The target Fuzzy-PI rule table is available, but exact membership-function vertices are not tabulated and require digitization from Figure 3.
6. Table 4 pressure statistics are not explicitly defined by the paper.
7. Full compartment initial volumes and raw waveforms are not available in the paper materials reviewed.
8. Several motor/pump coefficients are not numerically published.
9. Figures 5–7 still require traceable digitization and uncertainty estimates.
10. Source conflicts (including Qr amplitude and exercise reference-flow transcription) must remain explicit until resolved by evidence.

## Scientific interpretation

The generic estimator and FIS algorithms are now implemented and unit-tested, but they are not parameterized as the target paper's fitted estimator/controller. Synthetic test coefficients and membership vertices are not article parameters. The motor/pump equation functions are also not yet coupled to the cardiovascular ODE. Software test success is not scientific validation.

## Next steps

1. Import the complete V1.0.21 source snapshot and Notebook; verify checksums and re-run all 199 package checks from the repository.
2. Map and simplify the baseline module/API structure without changing validated behaviour.
3. Establish a consistent unit boundary for the coupled pump/cannula model.
4. Couple the pump-flow state and motor dynamics to the CVS.
5. Digitize Figure 3 membership functions with documented uncertainty and seek the estimator's missing identification data.
6. Reproduce the three paper scenarios and compare waveforms and reported metrics.
7. Deliver a self-contained Kaggle notebook and validation report.

## Completion standard

Passing software tests or executing a notebook is not sufficient. Completion requires an integrated closed-loop model, three scenario runs, comparison against paper evidence, and an explicit account of limitations caused by unpublished source data.

# MBS project status

Last updated: 2026-12-12

## Verified baseline (supplied portable snapshot)

- Baseline version: V1.0.21
- Local package QA: 199/199 PASS (re-run in the supplied package)
- Scientific status: PASS_WITH_PHYSIOLOGY_WARNINGS
- Automatic calibration: BLOCKED_FOR_AUTOMATIC_FIT
- Kaggle V1.0.21: not yet independently confirmed

The supplied snapshot contains a 10-storage / 2-algebraic-node CVS plant, 15 circuit
branches, scenario and time-domain runners, Poincare initial-state tools, sensitivity
analysis, 34 paper evidence anchors, and 8 source conflicts.

## Repository implementation completed

- Repository bootstrap and evidence-register validation.
- Explicit-parameter implementations of motor Eq. (1), mechanical Eq. (2), and pump-head Eq. (3).
- Generic SISO ARX predictor, RLS update, two-stage cascade interface, and fixed-gain observer.
- Seven-set Mamdani min/max inference using the target Table 2 rule matrix and discrete COA.
- A 16-state CVS–motor–pump ODE interface: 10 CVS volumes, 3 valve flows, Qp, rotor speed, and motor current.
- Pump flow is converted from L/min to the CVS internal mL/s at the volume-balance boundary.
- Fifteen local algorithm/coupling tests pass using synthetic fixtures; GitHub CI also checks
  the existing motor/pump tests and evidence register.

## Current reconstruction gaps

1. The full V1.0.21 source snapshot and self-contained Notebook are not yet imported into this repository.
2. The new coupled ODE has only been tested against a synthetic CVS interface, not the complete target CVS kernel.
3. One-way valve active-set event handling and paper scenario schedules are not yet wired into the new coupled integrator.
4. The target article does not publish numerical ARX coefficients, orders, delays, sampling interval, or A/B/C/Kf matrices.
5. Figure 3 membership vertices are not tabulated and require traceable digitization.
6. The target article does not fully publish motor/pump coefficients, Kt, PWM-to-voltage mapping, or target-human cannula/suction coefficients.
7. Table 4 pressure-statistic conventions and state-wise initial compartment volumes remain unresolved.
8. Figures 5–7 require traceable digitization and uncertainty estimates.
9. Source conflicts (including Qr amplitude and exercise reference-flow transcription) remain explicit.

## Scientific interpretation

The repository now contains the individual equation/algorithm building blocks and an explicit
16-state coupling interface. It is not yet an integrated reproduction: the complete CVS kernel
is not imported, physical parameters are not identified, and estimator/FIS settings are generic.
Synthetic tests validate code mechanics only, not physiological accuracy or paper agreement.

## Next steps

1. Import the complete V1.0.21 source snapshot and Notebook; verify checksums and re-run all 199 package checks.
2. Connect the 16-state ODE to the real CVS kernel and add valve active-set handling.
3. Re-run mass balance, solver stability, and the existing 60-second scenario diagnostics.
4. Establish source-backed motor/pump/cannula parameters or a defensible identification protocol.
5. Digitize Figure 3 membership vertices and recover estimator identification details where possible.
6. Connect estimator, Fuzzy-PI, voltage actuation and CVS into the closed loop.
7. Reproduce the three paper scenarios and deliver a self-contained Kaggle notebook.

## Completion standard

Passing software tests or executing a notebook is not sufficient. Completion requires an integrated
closed-loop model, three scenario runs, comparison against paper evidence, and an explicit account
of limitations caused by unpublished source data.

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

- Explicit-parameter motor Eq. (1), mechanical Eq. (2), and pump-head Eq. (3) functions.
- Generic SISO ARX/RLS, two-stage cascade, and fixed-gain state-observer components.
- Seven-set Mamdani inference using the target Table 2 rule matrix and discrete COA.
- Stateful Fuzzy-PI controller: Figure 2 gain-scaled inputs and Eq. (12) PWM accumulation.
- Provisional visual approximation of Figure 3 membership vertices, explicitly labelled
  as approximate with unquantified uncertainty.
- A 16-state CVS–motor–pump ODE interface and explicit L/min to mL/s boundary conversion.
- A sampled-data closed-loop runner connecting the two-stage estimator, Fuzzy-PI, voltage map and coupled ODE.
- Twenty-three local tests pass across motor/pump, estimator/FIS, and synthetic coupling tests.
- GitHub Actions verifies repository tests and the paper-evidence register.

## Current reconstruction gaps

1. The full V1.0.21 source snapshot and self-contained Notebook are not yet imported into this repository.
2. The new coupled ODE has passed a short smoke test against the V1.0.21 CVS kernel, but the initial state is model-derived and pump/motor parameters are synthetic.
3. One-way valve active-set event handling, hard 2.5–6 L/min pump-flow limits, and paper scenario schedules are not yet wired into the new coupled integrator.
4. A synthetic closed-loop smoke test exceeded the published 6 L/min pump-flow cap, confirming that the estimator parameters and actuator/flow constraints must be identified and enforced before meaningful scenario runs.
5. The target article does not publish numerical ARX coefficients, orders, delays, sampling interval, or A/B/C/Kf matrices.
6. Figure 3 vertices are visually approximated; uncertainty is not quantified and exact MATLAB FIS vertices are unavailable.
6. Figure 2 input scaling and PWM accumulation are implemented; PWM saturation and PWM-to-terminal-voltage mapping remain unspecified.
7. The target article does not fully publish motor/pump coefficients, Kt, PWM-to-voltage mapping, or target-human cannula/suction coefficients.
8. Table 4 pressure-statistic conventions and state-wise initial compartment volumes remain unresolved.
9. Figures 5–7 require traceable digitization and uncertainty estimates.
10. Source conflicts (including Qr amplitude and exercise reference-flow transcription) remain explicit.

## Scientific interpretation

The repository contains equation/algorithm building blocks and a 16-state coupling interface.
The FIS can run using provisional Figure 3 vertices, but they are not exact published
parameters. The 16-state RHS and short ODE integration have now been smoke-tested against the actual V1.0.21 CVS kernel using a Poincare candidate and explicitly synthetic pump/motor parameters. A short sampled closed-loop run also completed, but its zero-coefficient estimator caused true pump flow to rise above the paper's 6 L/min limit. This is a wiring test, not physiological validation. One-way valve active-set handling and hard pump-flow limits remain pending. This is not
yet an integrated reproduction. Synthetic tests validate software mechanics only.

## Next steps

1. Import the complete V1.0.21 source snapshot and Notebook; verify checksums and re-run all 199 package checks.
2. Connect the 16-state ODE interface to the actual V1.0.21 CVS kernel and add valve active-set handling.
3. Apply the 60–70 s paper schedules and re-run mass-balance, periodic-state, and long-run diagnostics.
4. Establish source-backed motor/pump/cannula parameters or a defensible identification protocol.
5. Refine Figure 3 digitization and reconcile the Figure 2 PI/FLC signal scaling.
6. Recover estimator identification details where possible and connect estimator, controller, actuation and CVS.
7. Reproduce the three paper scenarios and deliver a self-contained Kaggle notebook.

## Completion standard

Passing software tests or executing a notebook is not sufficient. Completion requires an integrated
closed-loop model, three scenario runs, comparison against paper evidence, and an explicit account
of limitations caused by unpublished source data.

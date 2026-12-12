# Next steps

## Batch 0 — Repository bootstrap
- [x] Confirm repository and write access
- [x] Initialize main with project scope
- [x] Record V1.0.21 scientific status
- [x] Execute supplied package QA locally (199/199)
- [ ] Transfer complete portable snapshot and preserve provenance
- [ ] Re-run checks from repository checkout

## Batch 1 — Equation and algorithm foundations
- [x] Explicit-parameter motor electrical, mechanical and pump-head equations
- [x] Generic SISO ARX predictor and RLS update
- [x] Two-stage ARX cascade interface and fixed-gain observer
- [x] Mamdani min/max inference, Table 2 rule matrix and Center-of-Area output
- [x] Provisional visual approximation of Figure 3 membership vertices
- [x] Figure 2 Fuzzy-PI gain scaling and Eq. (12) PWM accumulation
- [x] Explicit 16-state CVS–motor–pump ODE interface
- [x] Sampled-data loop joining estimator, Fuzzy-PI, voltage map and coupled ODE (synthetic validation only)
- [x] Synthetic unit tests for algorithms and coupling
- [ ] Identify target ARX orders, delays, coefficients and Kalman matrices
- [ ] Refine/quantify Figure 3 digitization
- [ ] Establish PWM saturation and PWM-to-terminal-voltage mapping
- [ ] Identify motor, pump, torque and cannula parameters from traceable data

## Batch 2 — Baseline stabilization and integration
- [ ] Import and checksum the complete V1.0.21 package and Notebook
- [x] Smoke-test the 16-state ODE against the actual V1.0.21 CVS kernel (synthetic motor/pump parameters only)
- [ ] Validate the sampled closed-loop runner against identified estimator and pump parameters
- [ ] Validate sampled closed-loop runner against the real CVS kernel and identified estimator
- [ ] Add one-way valve active-set event handling
- [ ] Enforce the paper's 2.5–6 L/min pump-flow operating bounds
- [ ] Apply the 60–70 s paper scenario schedules
- [ ] Re-run mass-balance, periodic-state and long-run diagnostics
- [ ] Simplify version-suffixed duplication only where safe

## Batch 3 — Closed-loop reconstruction
- [ ] Parameterize the two-stage estimator from traceable identification data
- [ ] Complete target Fuzzy-PI scaling from Figures 2 and 3
- [ ] Connect PWM, motor, pump, estimator, controller and CVS
- [ ] Reproduce Healthy, HF/Rest and HF/Exercise
- [ ] Compare pressure, flow, speed, stroke volume and pressure-volume loops

## Batch 4 — Final deliverable
- [ ] Generate comparison plots and metrics
- [ ] Build self-contained Kaggle notebook
- [ ] Run end-to-end validation
- [ ] Deliver notebook, source package and validation report

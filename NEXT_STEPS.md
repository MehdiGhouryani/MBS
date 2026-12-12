# Next steps

## Batch 0 — Baseline and repository
- [x] Verify V1.0.21 portable manifest (10/10)
- [x] Re-run package QA (199/199)
- [x] Execute the original self-contained V1.0.21 Notebook locally end-to-end
- [x] Import the selected V1.0.15 CVS kernel carried in the supplied V1.0.21 snapshot (compressed, SHA-verified)
- [ ] Import the remaining V1.0.21 source files and self-contained Notebook into MBS
- [ ] Confirm the Notebook in a Kaggle runtime

## Batch 1 — Model and control foundations
- [x] Motor, mechanical-load and pump-head equations
- [x] ARX/RLS, two-stage estimator interface and fixed-gain observer
- [x] Mamdani FIS and target Table 2 rule matrix
- [x] Provisional visual digitization of Figure 3
- [x] Figure 2 Fuzzy-PI gain scaling and PWM accumulation
- [x] 16-state CVS–motor–pump ODE interface
- [x] Event-based one-way valve closure
- [x] Enforce 2.5–6 L/min pump-flow operating limits
- [x] Sampled-data closed-loop runner
- [x] Smoke-test coupling and sampled loop against the archived V1.0.15 CVS kernel
- [x] Port source-backed scenario schedules and total-volume ramp functions
- [x] Add proportional external volume source/sink input to coupled ODE

## Batch 2 — Scientific parameterization
- [x] Recover related 2010 VentrAssist cannula/suction equations and pig parameter values as an opt-in reference profile
- [x] Implement the 2008 VentrAssist steady-flow dimensionless estimator fits as a separate benchmark
- [ ] Verify impeller geometry and Table II conversion constants before converting the 2008 estimator to L/min and mmHg
- [ ] Identify target 2022 motor, pump, torque, cannula and suction coefficients; synthetic 10-second HF/Rest run currently collapses P_ra
- [ ] Resolve literal Qr amplitude 4 L/min versus the resulting infeasible reference envelope and Figure 6/7 waveform evidence
- [ ] Resolve the methods 2.5 L/min minimum versus HF/Rest result 2.0 L/min conflict
- [x] Recover two-stage ARX order 1/1, delay 1, 10-second averaging and A/B/C mapping from the 2014 thesis
- [x] Map the live two-stage RLS coefficient vectors into time-varying A/B/C matrices without sign ambiguity
- [x] Add explicit non-overlapping block averaging for the source's 10-second identification windows
- [ ] Verify whether 10-second averaging applies to online estimator inference or only offline identification
- [ ] Recover numeric time-varying ARX coefficients and forgetting factor from original animal data; then resolve the thesis's continuous/discrete Riccati equation mismatch before target Kf synthesis
- [x] Refine Figure 3 central Z membership widths and record conservative raster digitization uncertainty
- [ ] Sensitivity-test controller response against Figure 3 vertex uncertainty and original MATLAB FIS export if recovered
- [ ] Digitize Figure 4 phase alignment and identify the cardiac period used in the target simulations
- [x] Add reusable pixel-axis calibration and uncertainty propagation for figure digitization
- [ ] Obtain higher-resolution Figure 6/7 artwork/PDF; then digitize each panel independently with uncertainty
- [ ] Validate reconstructed Fuzzy-PI/PWM traces against Figures 6–7 and quantify waveform error
- [ ] Establish PWM-to-terminal-voltage mapping and actuator saturation
- [ ] Validate estimator against pump-flow truth in offline training only, then sensorless inference

## Batch 3 — Paper scenario reconstruction
- [ ] Implement the exact Healthy / HF-Rest / HF-Exercise schedules
- [ ] Run constant-speed, HF/Rest and HF/Exercise with the integrated loop
- [ ] Compare pressure, flow, speed, stroke volume and PV loops
- [ ] Reconcile source conflicts without silently changing the paper protocol

## Batch 4 — Final deliverable
- [ ] Produce paper-comparison figures and quantitative metrics
- [ ] Build self-contained Kaggle notebook
- [ ] Run end-to-end validation
- [ ] Deliver notebook, source package and validation report


## External artifact dependency

- [ ] Import and independently validate the complete V1.0.21 Core ZIP, its SHA-256 manifest, and the self-contained Kaggle notebook when those original artifacts are available. The current repository contains only the selected V1.0.15 CVS kernel from that bundle; no full ZIP or notebook is currently attached or committed.

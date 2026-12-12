# MBS project status

Last updated: 2026-12-12

## Verified baseline

- Supplied portable snapshot: V1.0.21
- Manifest integrity: 10/10 payloads verified
- Package QA: 199/199 PASS
- Scientific status: PASS_WITH_PHYSIOLOGY_WARNINGS
- Automatic calibration: BLOCKED_FOR_AUTOMATIC_FIT
- Self-contained V1.0.21 Notebook: executed locally end-to-end (4 cells, 18.66 s, bootstrap PASS, 199/199 QA)
- Kaggle account/runtime execution: not independently confirmed

## Implemented in this repository

- Explicit-parameter motor Eq. (1), mechanical Eq. (2), and pump-head Eq. (3).
- Generic ARX/RLS, two-stage estimator interface, discrete Kalman filter, steady-state Kalman gain synthesis, and fixed-gain state observer.
- Regression test for the separately published 2009 pulsatile-flow ARX model (stable poles and unity steady-state gain).
- Seven-set Mamdani FIS, Table 2 rule matrix, COA defuzzification, and provisional
  Figure 3 membership vertices.
- Figure 2 Fuzzy-PI signal scaling (Ki*error, Kp*delta-error) and Eq. (12) PWM accumulation.
- 16-state CVS–motor–pump ODE interface with L/min to mL/s conversion.
- Event-based one-way valve closure and configurable pump-flow limits (default 2.5–6 L/min from methods).
- Scenario schedules ported from the selected V1.0.15 CVS kernel in the V1.0.21 snapshot; sinusoidal Qr reference exposed explicitly.
- External total-volume source/sink schedule with explicit proportional compartment allocation assumption.
- Sampled-data loop joining estimator, controller, voltage map, scenario schedules and coupled ODE.
- 65 local tests passed in CI after adding the time-varying state-space observer; two additional ARX-to-state-space integration tests are pending CI validation;  with the digitization transform assertions using numerical tolerances appropriate for floating-point least-squares calibration. GitHub Actions checks evidence validation and unit tests.

## Estimator structure recovered from the 2014 thesis

The 2014 Bakouri thesis (arXiv:1405.2419, Chapter 2) provides the exact two-stage ARX structure: both stages use order 1/1 and one-sample delays, with time-varying RLS coefficients; it also gives the state-space A/B/C mapping. The repository now constructs those matrices from explicit coefficients and supports time-varying fixed-gain observation. Numerical ARX coefficients remain unpublished. The thesis's Kalman Riccati equation appears continuous-time although its state model is discrete-time; this mismatch is documented, not silently reconciled.

## Related VentrAssist pump evidence recovered

The 2008 steady-flow dimensional-analysis estimator is also captured as a separate dimensionless reference implementation. Its published viscosity/speed corrections and flow/head coefficient fits are unit-tested; conversion to physical flow/head remains blocked on verifying the impeller geometry and Table II unit constants. It is not used as the target dynamic estimator.


Lim et al. (2010) Table I reports VentrAssist cannula and suction-model parameters for two pig experiments: k_R=0.006 mmHg·s²/mL², total cannula inertance L_f=0.054 mmHg·s²/mL, k_s1=0.5, k_s2=-1.3 mL⁻¹, and suction time constant 0.05 s. The same table's healthy baseline values (V_total=5300 mL, Ees,LV=3.54, Ees,RV=1.75, R_sa=0.740) match the 2022 target paper's Table 3. These are stored as a related-source baseline, not silently promoted to target-patient parameters. The suction equation and its first-order dynamics are implemented as standalone, opt-in functions; the unknown threshold volume remains explicit.

## Verified integration evidence

The 16-state RHS and 0.1-second ODE integration were run against the archived
V1.0.15 CVS kernel selected from the supplied V1.0.21 portable snapshot, using
a model-derived Poincare candidate and synthetic motor/pump parameters. The run preserved total blood volume to numerical
precision, enforced 2.5–6 L/min pump-flow bounds, and projected closing valve
flows to zero.

A sampled closed-loop smoke test also ran against that archived V1.0.15 CVS
kernel. Its
estimator coefficients and PWM-to-voltage map were deliberately synthetic;
therefore this is a wiring test, not physiological validation.

## Remaining scientific gaps

A 0.1-second HF/Rest schedule integration against the archived V1.0.15 CVS
kernel applied the expected -29 mL volume change. A 10-second run using synthetic pump/motor parameters failed near 69.5 s as right-atrial storage approached zero; this is a warning that the synthetic actuator parameters are not suitable for a full physiological run, not a paper-reproduction result.


1. The full V1.0.21 source snapshot and self-contained Notebook are not yet imported; the selected V1.0.15 CVS plant kernel from that snapshot is archived in compressed,
SHA-verified form.
2. Motor, pump, torque, cannula and suction parameters still need traceable identification.
3. The target ARX orders, delays, coefficients, sampling interval, and A/B/C/Kf matrices are unpublished.
4. Figure 3 has a second-pass manual raster digitization with conservative uncertainty metadata; the original MATLAB FIS export is unavailable, so the vertices remain provisional.
5. Figure 2 explicitly shows Ki*error and Kp*delta-error entering the FIS, whose output is delta-PWM; the implementation follows that block diagram. Membership vertices remain approximate.
6. The PWM-to-terminal-voltage map and actuator saturation are not published.
7. Table 4 pressure-statistic conventions and state-wise initial compartment volumes remain unresolved.
8. Figures 5–7 require traceable digitization and uncertainty estimates. Publisher Figure 6/7 raster panels are located; the reusable pixel-to-data calibration and uncertainty utility is now implemented, but no trace points have been promoted to raw paper data.
9. The sinusoidal reference equation includes phase phi and cycle T, but the target article does not numerically specify either; the current default T=0.8 s and phi=0 are explicit baseline-model settings, not proven target values.
10. The methods minimum flow (2.5 L/min) conflicts with the HF/Rest results and Table 4 (2.0 L/min); the lower bound is configurable and this conflict remains unresolved.
11. The literal Qr amplitude of 4 L/min yields mathematical envelopes of -2 to 6 L/min for final HF/Rest and -1 to 7 L/min for final HF/Exercise, extending below zero and beyond the stated 2.5–6 L/min pump range. This is flagged, not clipped or silently changed.
12. Source conflicts, including Qr amplitude and exercise reference-flow transcription, remain explicit.
13. The 2010 VentrAssist suction/cannula parameter set is a pig-model reference. The target paper's exact patient-specific cannula and suction parameter transfer remains unverified.

## Figure digitization tooling

A reusable axis-calibration utility now supports linear/log axes, inverted pixel directions, multi-tick least-squares calibration, and propagated pixel uncertainty. It is tooling only: no Figure 6/7 time series have yet been digitized. The publisher HTML exposes Figure 6 and Figure 7 as split 550-pixel raster panels; precise extraction should wait for higher-resolution source artwork/PDF or a traceable original dataset.

## Next steps

1. Import/checksum the complete V1.0.21 source and Notebook, then re-run all 199 package checks from the repository.
2. Run the three paper scenarios using source-backed motor/pump and estimator parameters.
3. Resolve the 2.5-versus-2.0 L/min HF/Rest minimum-flow conflict; use scenario-specific limits transparently.
4. Refine Figure 3 digitization and establish PWM-to-voltage/saturation behavior.
5. Compare pressure, flow, speed, stroke volume, and pressure-volume loops against the paper.
6. Build the self-contained Kaggle Notebook and final validation report.

## Completion standard

Passing tests or running a notebook is not sufficient. Completion requires
integrated closed-loop results for all three scenarios, quantitative comparison
with paper evidence, and a clear account of limitations from unpublished data.

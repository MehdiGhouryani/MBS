# Real CVS coupling smoke test

Date: 2026-12-12

## Source model and initial state

- CVS implementation: V1.0.15 kernel contained in the supplied V1.0.21 portable archive.
- Plant class: TargetPlant10Storage2Algebraic.
- Initial state: healthy scenario's periodic Poincare candidate from the V1.0.19 report.
- The candidate is explicitly marked in its source report as a scaled engineering fixture, not a paper-published initial state.
- Total blood volume: 5300 mL.
- Diagnostic prescribed-flow value used to construct the candidate: 5.5 L/min.
- Pump speed for the coupling smoke test: 3000 rpm.
- Motor current: 0.1 A (synthetic).

## Synthetic physical parameters

The following values were used only to exercise the coupling interface; they are not identified VentrAssist or target-paper parameters:

- Motor: k=0.01 V s/rad, R=1 ohm, L=0.1 H.
- Mechanical: J=0.01 kg m^2; a=b=c=d=0; torque constant Kt=0.01 N m/A.
- Pump head: e=1, f=-0.001, g=0.001 in the code's documented units.
- Cannula: k_R=0.0005, L_total=0.1, Rsuc=0.
- Terminal voltage: 4.0 V.

## Results

### Coupled RHS

- State dimension: 16.
- Derivative dimension: 16.
- All derivatives finite: yes.
- Sum of ten CVS volume derivatives: -2.84e-14 mL/s (numerical zero).

### 0.1-second integration

- Solver: RK45.
- Output points: 51.
- Solver function evaluations: 632.
- Solver success: yes.
- Total-volume drift: 1.82e-12 mL.
- Minimum storage volume: 89.8357 mL.
- Minimum valve-flow state: -8.76e-7 mL/s (small numerical undershoot; active-set event handling is still required).

### Sampled closed-loop smoke test

- Duration: 0.1 s; sample period: 0.05 s; two controller samples.
- Estimator coefficients: all zero (synthetic software fixture, not a fitted estimator).
- Reference flow: 4.0 L/min.
- PWM-to-terminal-voltage map: V = 4.0 + 0.01*PWM (synthetic).
- Estimated flow: 0 L/min at both samples, by construction of the zero-coefficient estimator.
- True pump flow at sample times: 5.5 then 6.06095 L/min.
- PWM commands: 0.9 then 1.4.
- Total-volume drift: -9.09e-13 mL.

## Interpretation

This is the first smoke test of the new coupling interface against the actual
V1.0.21 CVS kernel, rather than a synthetic CVS stub. The volume balance is
conservative to numerical precision and the sampled-data loop executes.

It is not a physiological or paper-reproduction result. The deliberately
unidentified estimator and synthetic voltage map caused pump flow to exceed
the article's stated 6 L/min maximum. The next implementation step must add
the 2.5–6 L/min operating bounds and one-way valve active-set event handling,
then repeat the run using traceable motor/pump and estimator parameters.

# Real CVS coupling and active-set smoke test

Date: 2026-12-12

## Source model and initial state

- CVS implementation: V1.0.15 kernel from the supplied V1.0.21 portable archive.
- Plant class: TargetPlant10Storage2Algebraic.
- Initial state: healthy scenario's periodic Poincare candidate from the V1.0.19 report.
- Provenance: model-derived scaled engineering fixture, not paper-published.
- Total volume: 5300 mL; diagnostic pump flow at candidate generation: 5.5 L/min.
- Initial pump speed: 3000 rpm; motor current: 0.1 A (synthetic).

## Synthetic physical parameters

These values are software fixtures only, not identified VentrAssist or target-paper values:

- Motor: k=0.01 V s/rad, R=1 ohm, L=0.1 H.
- Mechanical: J=0.01 kg m^2; a=b=c=d=0; torque constant Kt=0.01 N m/A.
- Pump head: e=1, f=-0.001, g=0.001 in the code's documented units.
- Cannula: k_R=0.0005, L_total=0.1, Rsuc=0.
- Terminal voltage: 4.0 V.

## Coupled ODE result

- State dimension: 16; derivative dimension: 16.
- All derivatives finite: yes.
- Sum of CVS volume derivatives at initial state: -2.84e-14 mL/s.
- Integration duration: 0.1 s; 51 requested output points.
- Solver: RK45; function evaluations: 572; success: yes.
- Pump flow range: 5.5–6.0 L/min (methods-section limits used for this smoke test).
- Minimum storage volume: 89.8357 mL.
- Minimum valve flow: 0 mL/s.
- Total-volume drift: 0 mL.
- Active-set events: RA_TO_RV closure at 0.03083599 s; LA_TO_LV closure at
  0.03290597 s; pump upper limit at 0.04572619 s.

## Sampled closed-loop smoke test

- Duration: 0.1 s; sample period: 0.05 s; two controller samples.
- Estimator coefficients: all zero (synthetic software fixture).
- Reference flow: 4.0 L/min.
- PWM-to-terminal-voltage map: V = 4.0 + 0.01*PWM (synthetic).
- Estimated flow: 0 L/min at both samples, by construction of the zero-coefficient estimator.
- True pump flow at sample times: 5.5 then 6.0 L/min.
- PWM commands: 0.9 then 1.4.
- Terminal voltage: 4.009 and 4.014 V.
- Final pump flow: 6.0 L/min.
- Total-volume drift: -9.09e-13 mL.

## Interpretation

This is an integration smoke test against the actual V1.0.21 CVS kernel. It
confirms the state interface, mass-conserving pump-flow coupling, one-way valve
closure events, 2.5–6 L/min pump-flow limits, and sampled-data software loop.

It is not physiological validation or a reproduction of the paper. The
estimator coefficients, membership vertices, and PWM-to-voltage map used here
are synthetic/provisional. The next step is source-backed parameter
identification followed by the three paper scenarios.


## Lower-bound source conflict

The 2.5 L/min lower limit used above comes from Section 2.5 (methods).
However, Section 3.2 and Table 4 report 2.0 L/min for HF/Rest. MBS therefore
keeps the lower limit configurable: use 2.0 L/min when reproducing the
reported HF/Rest result, while preserving the 2.5 L/min methods setting as a
separate protocol interpretation. This discrepancy is unresolved in the paper.



## CI regression coverage

The standalone V1.0.15 CVS kernel is now included in the repository as a
compressed, SHA-verified legacy source file. Two CI tests instantiate this real
kernel and exercise the coupled ODE for Healthy and HF/Rest candidate states.
The tests use synthetic motor/pump coefficients and verify mass conservation,
finite states, active-set constraints, and the scenario-specific lower flow
limit. They are integration regression tests, not paper-result validation.

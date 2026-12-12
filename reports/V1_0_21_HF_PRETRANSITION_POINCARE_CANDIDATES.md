# HF Pre-transition CVS Periodic-State Candidates

Date: 2026-12-12

## Result

The V1.0.21 periodic-state solver was rerun with the HF Table 3 baseline and explicit pump-flow overrides equal to the Section 2.5 pre-transition reference-flow means. Both CVS-only Poincare fixed points converged:

| Candidate | Prescribed-flow proxy | Cycles | Max volume delta/cycle | Max valve-flow delta/cycle | Mass error |
|---|---:|---:|---:|---:|---:|
| HF/Rest pre-transition | 4.5 L/min | 39 | 0.043395 mL | 0.024772 mL/s | 1.18e-7 mL |
| HF/Exercise pre-transition | 2.5 L/min | 83 | 0.046508 mL | 0.000248 mL/s | -3.39e-9 mL |

Both use V_total=5800 mL and the HF Table 3 baseline Ees_lv=0.71, Ees_rv=0.53 and R_sa=1.11. All final compartment volumes are positive.

Machine-readable compartment volumes, valve flows, phase-zero pressures and validation metrics are stored in:
`config/transition_initial_state_candidates_v1_0_21.json`.

## Why this is useful

The previous HF/Rest periodic candidate was generated at the Table 4 prescribed Qp=2.0 L/min, which is not the Section 2.5 pre-transition reference mean (4.5 L/min). The new HF/Rest candidate addresses that operating-point mismatch.

The previous HF/Exercise candidate used the Table 4 prescribed Qp=2.8 L/min. The new candidate uses the Section 2.5 pre-transition reference mean of 2.5 L/min.

## Critical interpretation boundary

The paper specifies Qr mean values, not a measured or guaranteed actual Qp at the pre-transition steady state. Setting constant prescribed Qp equal to the Qr mean is therefore an explicit operating-point proxy, not a source-reported equality.

These are CVS-only states. The Poincare state includes ten storage volumes and three valve flows, while pump flow is prescribed. It does not include rotor speed, motor current, hydraulic pump/cannula dynamics, estimator, or controller. They are not yet valid 16-state initial conditions for the coupled CVS–motor–pump simulation.

The printed reference waveform amplitude of 4 L/min creates mathematical values outside the stated pump-flow interval of 2.5–6 L/min. No clipping is assumed because the article does not specify a clipping rule.

The Constant Speed transition still needs a distinct coupled baseline with a source-grounded fixed rotor-speed operating point. It must not be equated with the Healthy 5300 mL Table 3 reference.

## Next implementation gate

1. Recover or identify source-grounded target pump/motor coefficients and PWM-to-voltage mapping.
2. Add the pump and motor states to the periodic fixed-point solve (full 16-state or 17-state model).
3. Establish rotor-speed/current periodic conditions for HF/Rest and HF/Exercise; use the two CVS states only as initial guesses.
4. Solve the Constant Speed HF-baseline state with the controller disabled and a fixed rotor speed.
5. Run the 60–70 s transitions while preserving state continuity and recording all failure diagnostics.
6. Compare the resulting waveforms with Figures 5–7 only after the full coupled states and signal semantics are validated.

## Evidence

Bakouri et al. (2022), Section 2.5: HF Table 3 condition is the baseline; HF/Rest Qr mean transitions 4.5 -> 2.0 L/min; HF/Exercise Qr mean transitions 2.5 -> 3.0 L/min. DOI: https://doi.org/10.3390/app122211537.

No physiological validation claim is made by these numerical fixed points.

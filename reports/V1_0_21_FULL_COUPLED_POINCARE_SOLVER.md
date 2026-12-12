# Full 16-State Coupled Poincare Initializer

Date: 2026-12-12

## What was implemented

A new module, `src/mbs/periodic_coupled.py`, implements a reusable one-cycle Poincare iteration for the complete coupled state contract:

1. Ten CVS storage volumes.
2. Three one-way valve flows.
3. Dynamic pump flow.
4. Rotor angular speed.
5. Motor current.

The solver iterates:

```
x_(k+1) = Phi_T(x_k)
```

for a fixed cardiac period and phase. Unlike the existing V1.0.19 CVS-only initializer, Qp is not prescribed; it is integrated as part of the 16-state system.

## Numerical safeguards

- Uses the existing coupled integrator and valve/pump active-set event handling.
- Requires caller-supplied motor, mechanical, pump-head, torque, cannula and voltage parameters.
- Keeps the pre-transition baseline free of an external total-volume source/sink.
- Does not renormalize or rescale the state between cycles.
- Checks convergence separately for volume, valve flow, pump flow, rotor speed and motor current.
- Checks the initial total volume against an optional expected V_total, then checks both per-cycle and cumulative mass drift.
- Checks compartment positivity, pump-flow bounds, rotor-speed non-negativity and cycle mass conservation.
- Returns the full state, residual history, solver diagnostics and structured failure reasons.

## Validation

### Unit contract test

A deterministic synthetic equilibrium plant verifies the full 16-state return-map contract and the convergence diagnostics.

### Real CVS integration smoke test

The integration tests use the SHA-verified V1.0.15 CVS kernel, corrected HF-baseline CVS-only candidates and the complete 16-state coupled solver. Both HF/Rest and HF/Exercise full coupled smoke tests pass. Before accepting this result, two baseline regression tests were added: both protocols must start from the same HF baseline at t<60 s, and the Exercise Ees/Rsa changes must occur only over the 60–70 s ramp. The HF/Exercise CVS-only candidate is the corrected 72-cycle HF-baseline state (V_total=5800 mL, Qp proxy=2.5 L/min, minimum compartment volume 116.861 mL, mass error 3.56e-10 mL).

GitHub Actions run 48989466172 on commit 922521e82d63a5d7ce49c97a1a9256f3518a64f4 passed all 97 unit tests, ran both full coupled smoke scenarios, validated the reproduction Notebook and package checks, and uploaded the two JSON diagnostics as artifact 16622619826. HF/Rest converged in 15 cycles at Qp=4.500566605 L/min, rotor speed=200 rad/s, current=1 A and cumulative mass error=-1.82e-10 mL. HF/Exercise converged in 3 cycles at Qp=2.500615594 L/min, rotor speed=200 rad/s, current=1 A and cumulative mass error=3.64e-12 mL. Both runs kept pump flow inside the configured target 2.5–6.0 L/min interval. These are software smoke results using synthetic actuator coefficients, not physiological calibration.

The motor/pump coefficients in this smoke test are explicitly synthetic numerical fixtures:

- Motor electrical: k_emf=0.01 V·s/rad, R=1 ohm, L=0.01 H.
- Motor mechanical: J=0.01 kg·m²; c=0.001; a=b=d=0.
- Torque constant: Kt=0.2 N·m/A.
- HF/Rest pump head: e=60, f=-0.001, g=0.001; cannula resistance coefficient=0.0005.
- HF/Exercise smoke-only pump head: e=85, f=-0.001, g=0.0005; cannula resistance coefficient=0.02.
- Both smoke fixtures enforce the configured 2.5–6.0 L/min flow interval.
- Cannula inertance: 10000 mmHg·s²/mL.
- Suction resistance: 0.
- Terminal voltage: 3 V.
- Initial rotor speed/current: 200 rad/s and 1 A.

These values were chosen only to exercise stable numerical coupling paths. HF/Exercise uses a separate synthetic pump-head/cannula-loss pair to keep the 2.5 L/min proxy stationary while preserving the configured 2.5–6.0 L/min operating interval. None of these actuator coefficients are identified target-paper or target-device parameters; they must not be used to claim physiological accuracy or to generate final paper-comparison results.

## Reproducible runner

The command-line runner `scripts/run_full_coupled_poincare_smoke.py` reproduces the two CVS-based HF smoke initializations and writes full 16-state JSON diagnostics under `reports/`. It marks all actuator values as synthetic and fails if either return map does not converge. CI executes this runner on every main/PR validation and uploads both JSON files as a 90-day GitHub Actions artifact. Latest completed artifact: [run 48989199309](https://github.com/MehdiGhouryani/MBS/actions/runs/48989199309/artifacts/16622853512).

## Current boundary

This is a validated software path and a real-CVS integration smoke test, not yet a source-calibrated full coupled physiological orbit.

Still required:

1. Recover or identify target-relevant motor/pump coefficients and PWM-to-voltage mapping.
2. Recompute HF/Rest and HF/Exercise full 16-state orbits with those coefficients.
3. Solve Constant Speed separately with controller disabled and a justified fixed-speed operating condition.
4. Apply the 60–70 s transitions continuously from the accepted coupled pre-transition states.
5. Resolve the V_total runtime representation before treating the volume-change schedule as physiologically validated.

No physiological accuracy claim is made.

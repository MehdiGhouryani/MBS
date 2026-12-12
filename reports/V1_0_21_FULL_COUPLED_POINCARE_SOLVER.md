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
- Checks compartment positivity, pump-flow bounds, rotor-speed non-negativity and cycle mass conservation.
- Returns the full state, residual history, solver diagnostics and structured failure reasons.

## Validation

### Unit contract test

A deterministic synthetic equilibrium plant verifies the full 16-state return-map contract and the convergence diagnostics.

### Real CVS integration smoke test

The new integration test uses the SHA-verified V1.0.15 CVS kernel, the HF/Rest CVS-only candidate as the initial guess, and the complete 16-state coupled solver. It converges in GitHub Actions run 48982153983.

The motor/pump coefficients in this smoke test are explicitly synthetic numerical fixtures:

- Motor electrical: k_emf=0.01 V·s/rad, R=1 ohm, L=0.01 H.
- Motor mechanical: J=0.01 kg·m²; c=0.001; a=b=d=0.
- Torque constant: Kt=0.2 N·m/A.
- Pump head: e=60, f=-0.001, g=0.001 in the code's documented units.
- Cannula resistance coefficient: 0.0005.
- Cannula inertance: 10000 mmHg·s²/mL.
- Suction resistance: 0.
- Terminal voltage: 3 V.
- Initial rotor speed/current: 200 rad/s and 1 A.

These values were chosen only to exercise a stable numerical coupling path. They are not identified target-paper or target-device parameters and must not be used to claim physiological accuracy or to generate final paper-comparison results.

## Current boundary

This is a validated software path and a real-CVS integration smoke test, not yet a source-calibrated full coupled physiological orbit.

Still required:

1. Recover or identify target-relevant motor/pump coefficients and PWM-to-voltage mapping.
2. Recompute HF/Rest and HF/Exercise full 16-state orbits with those coefficients.
3. Solve Constant Speed separately with controller disabled and a justified fixed-speed operating condition.
4. Apply the 60–70 s transitions continuously from the accepted coupled pre-transition states.
5. Resolve the V_total runtime representation before treating the volume-change schedule as physiologically validated.

No physiological accuracy claim is made.

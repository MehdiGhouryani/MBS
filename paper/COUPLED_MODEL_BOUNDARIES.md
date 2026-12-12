# Coupled CVS–motor–pump ODE interface

## State contract

The coupled state vector has 16 entries:

1. Ten CVS storage volumes in the V1.0.21 order: P_pu, P_pa, P_la, P_lv,
   P_rv, P_ra, P_ao, P_sa, P_sv, P_vc.
2. Three one-way valve flows in mL/s: LA_TO_LV, RA_TO_RV, RV_TO_PA.
3. Pump flow Qp in L/min.
4. Rotor speed omega in rad/s.
5. Motor current I in A.

The CVS volume balance receives pump flow converted to internal units:
Qp[mL/s] = Qp[L/min] * 1000/60.

## Coupled relations

- Motor winding: target-paper Eq. (1).
- Motor speed/load: target-paper Eq. (2), with electromagnetic torque represented
  by an explicit Kt*I relation.
- Pump head: target-paper Eq. (3).
- Pump/cannula flow acceleration: lumped inertance balance with explicit cannula
  resistance, suction resistance and inertance coefficients.
- CVS storage derivatives use the dynamic pump-flow state, not a prescribed Qp.

## Operating limits and events

The integrator enforces the article's stated pump-flow range of 2.5–6 L/min
using terminal events and state projection. It also enforces one-way valve
closure by projecting valve flow to zero at the active-set event. Scenario
parameters may be supplied as a time-varying callable.

## Additional assumptions and limitations

The target paper does not publish all motor/pump coefficients, Kt, a PWM-to-
terminal-voltage map, or target-human cannula/suction coefficients. These are
required explicit inputs. The torque relation T=Kt*I and cannula inertance/
resistance closure are additional relations, not fully specified by the paper.

The 16-state interface and event handling have been smoke-tested against the
archived V1.0.15 CVS kernel carried in the supplied V1.0.21 portable snapshot,
using a model-derived periodic initial state and synthetic motor/pump parameters. The sampled closed-loop runner has also been
executed against that kernel, but its estimator coefficients and voltage map
were synthetic. This is software integration evidence, not physiological
validation or a reproduction of the paper's results.


## Scenario volume source/sink

The coupled RHS accepts an explicit total-volume rate in mL/s. The archived
V1.0.21 scenario schedule supplies -30 mL/s for the 300 mL constant-speed
volume reduction and -290 mL/s for the 5800 -> 2900 mL HF/Rest reduction
during 60–70 s. The rate is distributed proportionally across the ten storage
volumes, matching the documented V1.0.21 benchmark assumption. The target paper
does not specify how removed volume is allocated among compartments; this
remains a modelling assumption, not a physiological mechanism.

Scenario parameter and Qr providers are exposed in src/mbs/scenarios.py. The
exercise reference mean supports both the Section 2.5 interpretation (2.5 ->
3.0 L/min) and the results-text alternative (3.0 -> 3.0 L/min).


## Full coupled periodic initialization

A reusable 16-state Poincare initializer is implemented in `src/mbs/periodic_coupled.py`. It iterates one complete cardiac period while keeping Qp, rotor speed and motor current dynamic. The initializer checks per-group return-map residuals, storage-volume positivity, pump-flow bounds and cycle mass balance. It does not apply an external total-volume sink or numerical state renormalization during the baseline orbit.

The implementation and CI validation are documented in `reports/V1_0_21_FULL_COUPLED_POINCARE_SOLVER.md`. A real-CVS HF/Rest integration smoke test converges using explicit synthetic actuator coefficients. This is evidence that the complete state interface can be integrated and phase-locked numerically; it is not evidence that the synthetic coefficients are physiological or that the target paper has been reproduced.

The next gate is to replace the smoke-test coefficients with source-backed/identified values, generate full coupled HF/Rest and HF/Exercise states, and solve Constant Speed separately with the controller disabled and a justified fixed-speed operating condition.

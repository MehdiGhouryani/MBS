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
actual V1.0.21 CVS kernel using a model-derived periodic initial state and
synthetic motor/pump parameters. The sampled closed-loop runner has also been
executed against that kernel, but its estimator coefficients and voltage map
were synthetic. This is software integration evidence, not physiological
validation or a reproduction of the paper's results.

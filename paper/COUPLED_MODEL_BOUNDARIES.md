# Coupled CVS–motor–pump ODE interface

## State contract

The coupled state vector has 16 entries in this order:

1. Ten CVS storage volumes in the V1.0.21 order:
   P_pu, P_pa, P_la, P_lv, P_rv, P_ra, P_ao, P_sa, P_sv, P_vc.
2. Three one-way valve flows in mL/s:
   LA_TO_LV, RA_TO_RV, RV_TO_PA.
3. Pump flow Qp in L/min.
4. Rotor speed omega in rad/s.
5. Motor current I in A.

The CVS volume balance receives pump flow converted to internal units:
Qp[mL/s] = Qp[L/min] * 1000/60.

## Coupled relations

- Motor winding: Eq. (1) of Bakouri et al. (2022).
- Motor load/speed: Eq. (2), with electromagnetic torque represented as Kt*I.
- Pump head: Eq. (3).
- Pump/cannula flow acceleration: a lumped inertance balance using explicit cannula
  resistance, suction resistance and inertance coefficients.
- CVS storage-volume derivatives use the pump-flow state, not a prescribed Qp.

## Additional assumptions and limitations

The target paper does not publish all motor/pump coefficients, Kt, a PWM-to-terminal-
voltage map, or target-human cannula/suction coefficients. These are required explicit
inputs. The torque relation T=Kt*I and the cannula inertance/resistance closure are
additional model relations, not claimed as fully specified by the target article.

The current integrator is an interface-level coupling prototype. It has been tested
against a synthetic CVS protocol object, not yet against the complete V1.0.21 CVS
kernel. One-way valve active-set event handling, scenario schedules, and closed-loop
estimator/controller integration remain to be completed. No synthetic test parameter
may be used as a paper-reproduction parameter.


## Sampled-data closed-loop interface

A sampled-data runner now connects the two-stage ARX estimator, Figure-2-scaled
Fuzzy-PI controller, an explicit PWM-to-terminal-voltage mapping, and the
16-state coupled ODE. The estimator receives only the applied PWM command;
true pump flow is retained in the trace solely for post-run validation.

The PWM-to-voltage mapping and actuator saturation remain caller-supplied.
The runner has been tested with synthetic CVS and estimator fixtures only; it
is not yet a target-paper reproduction.

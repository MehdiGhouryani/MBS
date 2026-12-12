# PWM saturation and estimator signal audit

## Issue found

Before this change, the sampled loop accumulated the Fuzzy-PI command and
passed that value to the PWM-to-voltage callback. If the callback clipped the
voltage, the estimator still received the unsaturated command at the next
sample. The controller accumulator could also continue integrating while the
actuator was saturated. This violated the intended signal contract: the
sensorless estimator should receive the PWM signal actually applied to the
motor, not an internal request that the actuator did not deliver.

## Change

The sampled runner now accepts an optional pwm_saturation callback:
- The initial PWM command is saturated before the first estimator update.
- Each new Fuzzy-PI request is recorded separately from the applied PWM.
- The applied PWM is passed to the voltage mapping and to the estimator at
  the next sample.
- When saturation is enabled, the controller accumulator is back-calculated
  to the applied PWM (simple anti-windup).
- ClosedLoopTrace retains both requested_pwm_command and pwm_command
  (applied).

The default remains unchanged when no saturation callback is supplied.
No target PWM minimum/maximum is invented. The target paper does not publish
a numeric duty range, supply voltage mapping or anti-windup policy, so a
caller must provide a source-grounded rule before a physical closed-loop run.

## Verification

A regression test applies a synthetic [0, 0.25] PWM clamp and verifies that
the estimator receives 0.25 rather than the unsaturated request, the voltage
mapping uses 0.25, and the controller accumulator is back-calculated.


## Target-paper signal units

The target article's Eq. (12) calls u_PWM the "PWM voltage signal" and uses
u_PWM(k+1)=u_PWM(k)+delta-u_PWM(k). It does not publish a duty-cycle range,
carrier amplitude, battery/supply voltage, or numeric mapping from u_PWM to
the motor terminal voltage V in the electrical ODE. Therefore, the API keeps
PWM-to-terminal-voltage conversion as an explicit callback. Do not assume
that u_PWM is a 0–100 percent duty cycle or a 0–1 fraction without a source.


## FIS input coverage safeguard

The Figure 3 membership functions have finite supports. The controller's
scaled error or scaled delta-error can leave those supports, causing Mamdani
inference to raise "no rule fired". The FuzzyPIController now has an optional
`clip_fis_inputs` flag. When enabled, it clips the scaled inputs to the
outer membership plateau bounds, guaranteeing at least one edge linguistic
set remains active. The default is False because the target paper does not
specify this clipping rule. A dedicated unit test covers the option.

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

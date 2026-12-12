# Estimator and Fuzzy inference implementation status

## What this batch adds

- A generic SISO ARX predictor with explicit model orders, delays, coefficients,
  history initialization, and covariance.
- Recursive least-squares coefficient updates with an explicit forgetting factor.
- A two-stage ARX cascade interface for PWM -> rotor-speed pulsatility -> pump flow.
- A fixed-gain state observer implementing the structure of target-paper Eq. (5).
- A generic seven-set Mamdani FIS using the target article's Table 2 rule matrix.
- A discrete Center-of-Area defuzzifier and the incremental PI equation (8).

## Strict scientific boundary

The target article does not publish its ARX coefficients, orders, delays,
sampling interval, A/B/C/Kf matrices, or numeric membership vertices. Therefore
this batch implements reusable algorithms, not fitted target-paper models.
The two-stage cascade arrangement is supported by a related publication from
the same group and is treated as an architectural cross-reference only.

Membership vertices are caller-supplied. The synthetic vertices in unit tests
exist only to verify the algorithm; they are not used as project defaults and
must not be used to claim exact reproduction.

## Verification

The tests verify algorithm mechanics, dimensions, rule-table shape, and
synthetic ARX identification. They do not establish physiological validity,
target-paper parameter identification, or closed-loop performance.

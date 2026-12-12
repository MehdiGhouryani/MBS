# Estimator and Fuzzy inference implementation status

## Implemented

- Generic SISO ARX predictor with explicit model orders, delays, coefficients,
  history initialization, and covariance.
- Recursive least-squares updates with explicit forgetting factor.
- Two-stage ARX cascade interface for PWM -> rotor-speed pulsatility -> pump flow.
- Fixed-gain state observer implementing the target-paper Eq. (5) structure.
- Seven-set Mamdani min/max inference using the target article's Table 2 rule matrix.
- Discrete Center-of-Area defuzzification and target Eq. (8) incremental PI equation.
- A provisional visual digitization of Figure 3 is stored in
  config/figure3_membership_visual_approximation.json and can be loaded directly.

## Scientific boundary

The target article does not publish the ARX coefficients, model orders, delays,
sampling interval, A/B/C/Kf matrices, or numeric membership vertices. The two-stage
cascade arrangement is an architectural cross-reference, not proof of the exact
target estimator's internal realization.

Figure 3 was inspected from the publisher's raster image. The JSON vertices are
manual visual estimates from the plotted axes, not exact extracted MATLAB FIS
parameters. Their uncertainty has not yet been quantified. They are useful for
a provisional simulation only and must not be represented as exact reproduction.

The article describes the PI increment in Eq. (8), the fuzzy rule base, and a
fuzzy adjustment of the PI scaling factor. The exact signal scaling/combination
between these blocks still needs to be reconciled with Figure 2 before claiming
an exact controller reconstruction. Accordingly, the FIS output and Eq. (8)
function are currently exposed separately.

## Verification

Unit tests verify the generic algorithms, rule-table shape, visual-config loading,
and synthetic ARX identification. They do not establish target parameter
identification, physiological validity, or closed-loop performance.

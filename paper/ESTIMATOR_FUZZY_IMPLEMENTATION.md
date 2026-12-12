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

The publisher's Figure 2 shows Ki*error and Kp*delta-error entering the FIS,
whose delta-PWM output is accumulated according to Eq. (12). This signal order
is now implemented. The article still does not specify PWM saturation or the
PWM-to-motor-terminal-voltage conversion, so those remain explicit caller inputs.

## Verification

Unit tests verify the generic algorithms, rule-table shape, visual-config loading,
and synthetic ARX identification. They do not establish target parameter
identification, physiological validity, or closed-loop performance.


## Additional literature cross-check

The 2018 Bakouri et al. IET Systems Biology paper describes a two-stage ARX
flow estimator: PWM -> rotor-speed pulsatility index -> average pump flow.
The 2014 related paper supports a linear mean-flow/pulsatility relationship,
but the accessible sources do not expose the numerical ARX coefficients.
This architecture is therefore a supporting cross-reference, not proof that
the exact target-paper estimator matrices are known.

The repository's RLS routine is a generic optional identification tool. It is
not claimed to be the exact coefficient-estimation method used in the target
paper. See paper/RELATED_ESTIMATOR_REFERENCE.md for source separation.

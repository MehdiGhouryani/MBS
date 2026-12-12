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


## Controller interpretation caveat

The current controller applies Ki*error and Kp*delta-error as the two scaled
FIS inputs, consistent with the gain blocks shown in Figure 2 and the Figure 3
input universes. The text also writes the PI increment as a weighted sum in
Eq. (8) and describes the FLC as adjusting PI scaling. The paper does not
fully specify the algebraic relationship between the weighted PI expression
and the FIS output. The implemented signal ordering is therefore a transparent
Figure-2 interpretation, not yet proven to be the only faithful realization.
Both the direct weighted-PI and gain-scaled-FIS interpretations should be
compared against the published controller waveforms before final acceptance.


## Figure 2 signal-order confirmation

The original Figure 2 block diagram explicitly routes the error through the
Ki gain and the error difference through the Kp gain before the FIS. The FIS
output is delta-uPWM, which is accumulated with the previous PWM value as in
Eq. (12). This confirms the implementation order:

- FIS input 1: Ki * err(k)
- FIS input 2: Kp * delta_err(k)
- FIS output: delta_uPWM(k)
- PWM update: uPWM(k+1) = uPWM(k) + delta_uPWM(k)

Figure 2 image: https://mdpi-res.com/applsci/applsci-12-11537/article_deploy/html/images/applsci-12-11537-g002-550.jpg

This resolves the signal-order question. The remaining uncertainty is the
visual digitization accuracy of Figure 3 membership vertices and the exact
normalization/quantization used by the original MATLAB Fuzzy Logic Toolbox.


## State-space interpretation from the 2015 predecessor

The target paper cites Bakouri et al. (2015), whose accessible text defines
the two-state estimator vector as q = [PIv, Qest]^T and PWM as its input.
The model is q(k+1) = A q(k) + deltaA q(k) + B u(k) + zeta(k),
y(k) = C q(k). This gives the state meaning/order for MBS. The target paper
then describes a Kalman-filter correction in its estimator equations.

MBS now provides both:
- FixedGainStateEstimator for an explicitly supplied Kf matrix in the paper's
  observer equation.
- DiscreteKalmanFilter for explicit A/B/C, process covariance Q, measurement
  covariance R, and initial covariance P0.

The discrete Kalman implementation is generic and mathematically tested.
It is not yet a target-paper numerical reproduction because the matrices,
covariances, and ARX coefficients are not published in the target article.


## Secondary ARX regression benchmark

The repository also stores the 2009 AlOmari et al. pulsatile-flow ARX
coefficients (n=3, m=2, 50 Hz) as a separate regression test. That model uses
a static motor-power/speed/hematocrit map as input, unlike the target paper's
PWM -> PIv -> Qest cascade. Its coefficients are used only to test ARX
stability and steady-state gain, never as target-paper coefficients.


## Steady-state Kalman gain for the target observer equation

Eq. (5) uses a fixed Kf in the correction term. MBS provides
steady_state_kalman_gain(A, C, Q, R), using a discrete algebraic Riccati
equation to derive the steady-state gain, plus a time-varying
DiscreteKalmanFilter implementation.

This gives a principled way to derive Kf once A, C and the noise covariances
are known. The target paper does not publish Q/R, so no target Kf is generated
or hard-coded. The scalar unit test validates the mathematics only.


## Second-pass Figure 3 digitization

The publisher raster is 550 pixels wide. A second visual pass calibrated the
three x-axes against the printed ticks (-10 to 10, -0.05 to 0.05, and -1 to 1).
The central Z set appears visibly narrower than the adjacent NG1/PO1 sets in
the first input, and slightly wider in the output. The provisional Z vertices
were therefore refined to:

- Error input: [-0.5, 0, 0, 0.5], estimated absolute vertex uncertainty ±0.1.
- Delta-error input: [-0.01, 0, 0, 0.01], estimated absolute uncertainty ±0.002.
- Delta-PWM output: [-0.3, 0, 0, 0.3], estimated absolute uncertainty ±0.05.

These are manual raster-reading uncertainties, not statistical confidence
intervals. The original MATLAB Fuzzy Logic Toolbox project or high-resolution
figure artwork is still needed for exact membership vertices.


## Time-varying two-stage estimator state-space

The 2014 Bakouri thesis (arXiv:1405.2419, Chapter 2) specifies the best
reported structure as two first-order ARX models with one-sample delays:
PWM -> (PI_\omega), then (PI_\omega) -> (\bar Q_p). Its state-space
conversion is implemented by `two_stage_arx_state_space_matrices(a,b,c,d)`,
and `TimeVaryingFixedGainStateEstimator` accepts the current A/B/C/Kf at
each sample. Coefficients remain explicit inputs because the thesis reports
time-varying RLS estimates rather than a fixed numeric coefficient set.

The thesis states 10-second signal averaging, 150 Hz raw recording, and
50 Hz downsampling as a future-study detail. The exact effective sample
interval for the ARX regressions should be verified before coupling this
structure to the controller loop.


The `TwoStageARXFlowEstimator.state_space_matrices()` method now converts its
live first-order RLS coefficient vectors directly into the thesis A/B/C form.
It explicitly applies the sign mapping (a=-\theta_{1,y}) and
(c=-\theta_{2,y}); non-first-order structures are rejected rather than
silently mis-mapped.


## Fuzzy-PI gain placement remains a source ambiguity

The target paper gives the incremental PI expression
Delta u_PWM = Kp*Delta err + Ki*err and says the fuzzification inputs are
Delta err and err. It also describes the fuzzy system as adjusting the PI
scaling factor. The current implementation interprets the gains as input
scales and calls the FIS with (Ki*err, Kp*Delta err), then uses the FIS output
as Delta PWM. This is a reasonable implementation hypothesis, but the text
does not unambiguously establish whether Kp/Ki are applied before the FIS,
inside the rule/output scaling, or as a separate incremental PI term.

The reported gains Kp=0.66 and Ki=2.20 are source-backed. Their exact placement
relative to the FIS is not. Keep the current placement labelled provisional
until the original MATLAB FIS/controller or a higher-detail source resolves it.

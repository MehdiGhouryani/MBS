# Literal Qr amplitude and feasible-range audit

## Source expression

Section 2.5 of Bakouri et al. (2022) writes the sinusoidal reference as
`mean + 4 sin(2πt/T)` for both HF/Rest and HF/Exercise. The article states
pump-flow limits of 2.5–6 L/min in the same methods section.

Taking that printed amplitude literally gives:

| Scenario at end of transition | Mean (L/min) | Amplitude (L/min) | Mathematical Qr envelope (L/min) |
|---|---:|---:|---:|
| HF/Rest | 2.0 | 4.0 | -2.0 to 6.0 |
| HF/Exercise | 3.0 | 4.0 | -1.0 to 7.0 |

Both mathematical envelopes extend below zero; the exercise envelope also
exceeds the stated 6 L/min pump upper limit. If Qr is interpreted as the
physical pump flow, exact tracking is impossible over those portions. However,
a related 2019 Bakouri paper explicitly prints delta>alpha for its sinusoidal
controller reference while reporting actual estimated flow constrained to
3.35–5.2 L/min. This suggests Qr may be an internal controller demand with
separate actuator/flow saturation, not a physically realized waveform. The
2022 paper does not specify this signal semantics or clipping rule clearly.

## Implementation policy

- `reference_flow_lpm` preserves the article's printed expression.
- `reference_flow_envelope_lpm` reports the unmodified mathematical range.
- No clipping, absolute value, or replacement of 4 by 0.4 is applied.
- The article's Figure 6/7 publisher HTML images are available only as split
  550-pixel-wide composites in this workspace. They suggest a waveform that
  should be checked against the literal amplitude, but are not yet a
  sufficiently precise quantitative source to justify correcting the text.
- A decimal-point transcription error is a possible hypothesis, not an
  established correction. It remains a source conflict until higher-resolution
  figure artwork, the original Simulink model, or author-supplied data resolve it.

The audit function and tests are in `src/mbs/scenarios.py` and
`tests/test_scenarios.py`.


## Cross-check against the directly cited 2015 predecessor

Bakouri et al. (2015), which is reference [20] in the target 2022 paper,
uses the same sinusoidal form Q_pr=alpha+beta*sin(2*pi*t/T+phi), but
explicitly requires alpha>beta. Its examples use beta=2.7 L/min with
alpha=4.0 L/min at rest and alpha=5.5 L/min during exercise. This keeps the
reference nonnegative.

By contrast, the target 2022 paper prints an amplitude of 4 L/min while
reporting final reference means of 2.0 L/min (HF/Rest) and 3.0 L/min
(HF/Exercise). Those values violate the predecessor's alpha>beta condition
and yield negative mathematical reference values. The 2015 values and the 2019 delta>alpha example show conflicting reference-
signal conventions in the related literature. Neither proves the intended
2022 amplitude or its clipping rule. The 2022 value remains unchanged in the
implementation pending the original MATLAB model or author data.


## Phase alignment recovered from Figure 4

The target paper does not print a numeric value for phi, but Figure 4 gives a
clear quarter-cycle relationship: elastance E(t) reaches its maximum at about
T/4, while Qr is at its mean at that instant; Qr is at its minimum at t=0 and
its maximum at t=T/2. For the published sine convention this corresponds to
an image-derived phase estimate phi = -pi/2.

The scenario helper now uses -pi/2 when phase_rad is omitted. An explicit
phase_rad still overrides it. The estimate is grounded in the 550-pixel
Figure 4 raster; exact phase precision is limited by the published raster and
should be refined if higher-resolution artwork or the original Simulink model
becomes available. This phase changes waveform alignment but not the
mathematical min/max envelope.

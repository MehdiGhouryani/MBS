# Figure 3 membership-function digitization record

Source: Bakouri et al. (2022), Figure 3, publisher raster:
https://mdpi-res.com/applsci/applsci-12-11537/article_deploy/html/images/applsci-12-11537-g003-550.jpg

## Axis calibration

The publisher image is a 550 × 550 pixel composite. The three panels show:

- Error input: -10 to 10.
- Delta-error input: -0.05 to 0.05.
- Delta-PWM output: -1 to 1.

Tick labels and curve vertices were manually read from the publisher raster.
The central Z membership was visibly much narrower in the first input than
the adjacent NG1/PO1 triangles, and slightly wider in the output. The
configuration was updated accordingly.

## Updated provisional central Z vertices

| Panel | Provisional vertices | Estimated absolute vertex uncertainty |
|---|---|---:|
| Error input | -0.5, 0, 0, 0.5 | ±0.1 |
| Delta-error input | -0.01, 0, 0, 0.01 | ±0.002 |
| Delta-PWM output | -0.3, 0, 0, 0.3 | ±0.05 |

All other vertices remain as in
`config/figure3_membership_visual_approximation.json`.

## Interpretation and limits

- This is a second-pass manual visual digitization, not an original FIS export.
- Uncertainty estimates are conservative raster-reading allowances for line
  thickness and axis calibration, not statistical confidence intervals.
- The original MATLAB Fuzzy Logic Toolbox project or higher-resolution
  artwork is required before claiming exact replication.
- The FIS sensitivity to these uncertainty intervals must be tested before
  treating the controller waveform as validated.

The calibration helper in `src/mbs/figure_digitization.py` is available for
future point-by-point extraction with explicit propagated pixel uncertainty.

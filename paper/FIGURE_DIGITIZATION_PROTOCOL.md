# Figure 5–7 digitization protocol

## Publisher sources

Target article: Bakouri et al. (2022), *Applied Sciences* 12(22), 11537,
DOI: 10.3390/app122211537.

The publisher HTML exposes the figures as split raster panels:

- Figure 6, panels (a)–(f): https://mdpi-res.com/applsci/applsci-12-11537/article_deploy/html/images/applsci-12-11537-g006a-550.jpg
- Figure 6, panels (g)–(h): https://mdpi-res.com/applsci/applsci-12-11537/article_deploy/html/images/applsci-12-11537-g006b-550.jpg
- Figure 7, panels (a)–(b): https://mdpi-res.com/applsci/applsci-12-11537/article_deploy/html/images/applsci-12-11537-g007a-550.jpg
- Figure 7, panels (c)–(h): https://mdpi-res.com/applsci/applsci-12-11537/article_deploy/html/images/applsci-12-11537-g007b-550.jpg

The 550-pixel publisher composites are the source of the [raster calibration](evidence/figure_raster_calibration.json), [reference windows](evidence/figure_reference_windows.csv), and [Figure 5 loop bounds](evidence/figure5_pv_bounds.csv). The manifest stores the exact URLs, SHA-256 hashes, labelled tick coordinates, masks and thresholds. Preserve each source as `<asset>-550.jpg` in one directory and run:

```bash
python scripts/digitize_paper_figures.py --source-dir path/to/rasters
```

The raster center for each window is the mean of the per-column medians of retained ink. The min/max describe the retained raster band. The two-pixel uncertainty is an axis-resolution allowance. Line overlaps, phase and raster threshold selection add uncertainty. The 6g/7g values describe the combined ink of the two curves and are excluded from per-signal comparisons. Figure 5 keeps the printed legend labels. Its labelled before loop spans about 10–84 mL and its labelled after loop about 417–461 mL. Section 3.1 describes a leftward shift. The signed shift is excluded from fitting.

## Traceable extraction procedure

1. Obtain the highest-resolution publisher PDF or figure artwork available.
2. Record the exact file URL, retrieval date, byte size and SHA-256.
3. Crop each panel independently; retain the uncropped source image.
4. Calibrate both axes from at least three labelled ticks using
   `AxisCalibration.from_ticks`. Use a logarithmic calibration only when the
   printed axis is explicitly logarithmic. Pixel direction may be inverted.
5. Digitize each curve independently in time order with `digitize_trace`.
   Store pixel coordinates, calibrated values, axis fit residuals, and
   propagated pixel uncertainty.
6. Record line thickness, overlap, gridline ambiguity, crop uncertainty and
   any manual point edits. Keep the trace as VISUAL_DIGITIZATION, not as
   publisher-supplied raw data.
7. Compare digitized anchors against explicit numerical statements in the
   article. Do not force the trace to match the text; report discrepancies.
8. Keep Qs, Qp, Qr and Qhat as separate series. Do not substitute one for
   another or infer estimator truth from the plotted Qr trace.

## Text anchors for cross-checking

### Figure 6 — relaxation / HF-Rest

The article text states that Qs changes from 4.5 to 2.0 L/min and pump speed
from 2950 to 2100 rpm during the transition. The LV pressure-volume loop shifts
left by about 300 mL. P_la decreases while P_ao and P_lv increase as
fluctuation signals. The estimator/reference tracking error is reported as
0.25 L/min; Qhat-vs-Qp regression slope 1.13, MAE 0.2637 L/min and R² 0.9949.

### Figure 7 — exercise

The article text states Ees,lv and Ees,rv increase by 20%, R_sa decreases by
50%, Qs changes from 3.5 to 2.8 L/min, and pump speed changes from 2800 to
3500 rpm. The LV pressure-volume loop shifts left by about 210 mL.
Qhat-vs-Qp regression slope is 1.12, MAE 0.2430 L/min and R² 0.981.

There is an internal text inconsistency in the exercise reference description:
Section 2.5 gives Qr mean 2.5 -> 3.0 L/min, whereas the Section 3.3 prose
appears to repeat 3.0 -> 3.0 L/min. Preserve both readings until the plot or
additional source evidence resolves it.

## Software utility

`src/mbs/figure_digitization.py` provides multi-tick least-squares axis
calibration for linear/log axes, inverted pixel coordinates, and first-order
propagation of pixel uncertainty. Unit tests validate the transforms only;
they do not constitute digitization of Figures 6 or 7.

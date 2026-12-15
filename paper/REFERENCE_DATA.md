# Reference data for the VentrAssist reconstruction

The 2022 target uses a VentrAssist centrifugal pump and describes earlier animal recordings for a two-stage estimator. The publication's data availability statement supplies no downloadable dataset. Its tables and figures remain the evaluation reference for the 2022 protocol. [Target article](https://doi.org/10.3390/app122211537)

| Purpose | Selected evidence | Coverage |
|---|---|---|
| Fit the pump head | Stanfield's open dissertation, Figure 2.2, Centrifugal 2 | Pressure difference versus flow at seven rotor speeds on a mock loop. The companion study identifies C2 as VentrAssist. |
| Evaluate the estimator independently | Bakouri's thesis, Figures 2.4–2.7 | Canine measured and estimated flow at 2100 and 2900 rpm. The plots lack synchronized PWM and pulsatility-index inputs for ARX fitting. |
| Compare the coupled simulation | Bakouri et al. (2022), Tables 3/4 and Figures 5–7 | Target protocol and published results, including the existing [figure reference windows](evidence/figure_reference_windows.csv). |

## Bench dataset and fit

[CSV data](evidence/ventrassist_mock_loop_head.csv) · [Digitization calibration and source fingerprint](evidence/ventrassist_mock_loop_calibration.json) · [Dissertation](https://collections.lib.utah.edu/dl_files/fe/9b/fe9b5da528b30c4ef810b1fd60b6253e044fd407.pdf#page=40) · [Device identification](https://doi.org/10.1115/1.4023525)

The CSV contains 37 graph-derived points at 1800–3000 rpm and approximately 1–6 L/min. Positions are local center estimates of visible lines or dashes on the rotated original embedded image. Overlapping higher-flow curves were excluded. The ±2 mmHg allowance is a conservative reading allowance. It does not characterize experimental or device-to-device uncertainty. The author describes these curves as hydraulic measurements on an open-loop mock system.

Fit the target article's form `ΔP = e + f Q³ + g ω²` using L/min, mmHg and rad/s. Fit uses 27 points from five speeds. The complete 2200 and 2800 rpm curves supply ten held-out points. The resulting coefficients are `e = 8.16565`, `f = −0.105816` and `g = 0.00171887` in the corresponding units. Mean absolute head error on the held-out curves was 1.51 mmHg with the bench fit and 52.82 mmHg with the provisional simulation curve. This test measures device-head agreement under bench conditions.

```bash
python scripts/run_paper_simulation.py --pump-head ventrassist-bench --output-dir outputs/ventrassist_bench
```

This opt-in run uses the same fitted head coefficients for all three protocols. The command records the fit and speed split in `ventrassist_head_fit.json`. Published scenario schedules, motor model, cannula and estimator settings use the usual profile. Predictions above 3000 rpm or outside the digitized flow range extrapolate the bench fit.

## Remaining source gap

The canine thesis describes recording PWM, voltage, motor current, measured flow and speed; its displayed flow plots do not provide those channels as aligned samples. The full multichannel recordings, numeric 2022 estimator matrices and exact initial conditions were not located in the public sources checked. The chapter's published validation metrics can be benchmarks. They cannot train the original sensorless estimator. [Bakouri thesis](https://arxiv.org/abs/1405.2419)

[Canine flow extrema CSV](evidence/bakouri_canine_flow_extrema.csv) · [Thesis raster calibration](evidence/bakouri_canine_flow_calibration.json)

Seven adjacent trough/peak pairs per speed were read from the solid measured curves in thesis Figures 2.4 and 2.6. They give a measured-flow shape check at roughly 1.68–2.64 L/min at 2100 rpm and 3.17–4.60 L/min at 2900 rpm, with a ±0.02 L/min reading allowance. These pairs retain pixel anchors and may be used for external envelope checks. They do not measure pressure head or reproduce the 2022 human-model results.

## Coupled verification with the bench head

One substitution was tested: the bench-fit `e, f, g` replaced the provisional head coefficients. All three used the published scenario schedule. The results are numerical checks with the existing approximate model.

| Protocol | Result | Observation |
|---|---|---|
| Constant Speed | Complete to 80 s | Last-cycle pump flow 5.39 L/min and aortic pressure 136.02 mmHg. |
| HF/Rest | Stops at 3.24 s | Flow reaches the 6 L/min cap and the solver rejects a nonphysical state before the paper's 60 s ramp. |
| HF/Exercise | Complete to 80 s | Last-cycle pump flow 5.13 L/min versus 2.8 L/min in Table 4. Systemic-flow change remains positive (+1.57 L/min). Estimation MAE versus simulated pump flow rises from 1.12 to 2.14 L/min. |

In Exercise the same PWM-only estimator and flow-independent provisional torque terms yield virtually the same speed trajectory even as actual pump flow rises. The two missing calibration inputs are now distinct: load-dependent motor/cannula data for the physical plant, and aligned PWM, speed and measured flow for estimator identification. The bench fit remains opt-in.

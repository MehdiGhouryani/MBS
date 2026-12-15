# Experiment record · 15 December 2026

This development record predates the [completed Kaggle run](../results/2026-12-15/).

**Goal.** Reconstruct Bakouri et al. (2022), DOI [10.3390/app122211537](https://doi.org/10.3390/app122211537), using one Kaggle notebook and the published protocols. Use the nearest traceable data when original inputs are unavailable.

**Start here.** The [single notebook](../notebooks/MBS_PAPER_SIMULATION.ipynb) fetches the pinned model and five reference files automatically. See the [Kaggle instructions](../notebooks/README.md), [runtime map](../docs/MODEL.md), and [data and provenance](../paper/REFERENCE_DATA.md).

## Shared aortic resistance trial · 2026-12-15

The delivery preset uses `SHARED_AORTIC_TRIAL = True` in the [notebook](../notebooks/MBS_PAPER_SIMULATION.ipynb) with other defaults. This enables motor observation and the literal reference. [Runner](https://github.com/MehdiGhouryani/MBS/commit/9f58b2d9f73525c74a37778f7e75d8f066d56e98) flags `--shared-aortic-trial --motor-observer --paper-reference`. The two HF cases completed locally to 80 s with volume schedule errors below 0.0013 mL. Constant Speed also completed locally to 80 s with 5500 mL final volume. All three local traces used the same profile. The selected version awaits Kaggle confirmation. All 115 unit tests passed. The comparison and export cells were replayed locally on the three completed traces. Exercise speed fell 171 rpm versus a reported 700 rpm rise.

**Engineering assumption.** Use one fixed effective R_ao throughout both HF runs. Approximate the 68–70 s pressure drop from the [figure centers](../paper/evidence/figure_reference_windows.csv), q = Qs/0.06 in mL/s and Pvc from the previous observer traces (21 samples, 0.1 s apart). Fit Pao − Pvc − q(Rsa + Rsv + Rvc) ≈ q Rao by least squares, with Rsa at 69 s. This ignores transient storage. The individual estimates disagree (1.548 Rest and 0.385 Exercise). The pooled 1.010 mmHg s/mL replaces the 0.2 prior in this trial only. This is not a measured human coefficient. Rsa retains its full schedule including 1.11 → 0.555 in Exercise.

| Metric | Observer | Shared trial |
|---|---:|---:|
| Rest last-cycle Pao (mmHg) | 68.70 | 86.34 |
| Rest last-cycle Qp (L/min) | 2.57 | 1.84 |
| Rest late figure Pao MAE (mmHg) | 60.68 | 37.18 |
| Exercise last-cycle Qs (L/min) | 3.63 | 2.96 |
| Exercise last-cycle Qp (L/min) | 3.75 | 3.12 |
| Exercise Qs change (L/min) | +0.99 | +0.56 |
| Exercise late figure Qs MAE (L/min) | 1.375 | 0.750 |
| Exercise last-cycle Pao (mmHg) | 66.63 | 95.67 |
| Exercise late figure Pao MAE (mmHg) | 10.18 | 40.48 |

Late windows are 72–78 s. These windows were inspected previously and are not a blind validation. The pressure and flow targets improve selectively. Exercise Qs still rises from 2.40 to 2.96 while the narrative reports a fall from 3.5 to 2.8. The higher series resistance shifts pressure loss upstream. In Rest the aorta-to-arterial drop increases from 8.09 to 31.91 mmHg. Use this as a labeled engineering approximation. For the original baseline set SHARED_AORTIC_TRIAL to False. Avoid further resistance tuning without independent simultaneous pressure and flow data.

## Earlier experiments

The notes below refer to settings at the time of each experiment. The delivery preset above takes precedence.

### Paired motor observer experiment

[Notebook](../notebooks/MBS_PAPER_SIMULATION.ipynb) with MOTOR_OBSERVER and PAPER_REFERENCE enabled, baseline head, replay and end-expiration off. [Runner](https://github.com/MehdiGhouryani/MBS/commit/b9b95592ca321224315fcfaed4e0cf3068672a18) flags `--motor-observer --paper-reference`. Both local HF runs completed 80 s, maximum volume schedule error 0.0011 mL. Constant-speed was not rerun. Keep the original default.

| Metric | Literal reference PWM | Motor observer |
|---|---:|---:|
| Rest final-cycle estimate MAE (L/min) | 0.363 | 0.131 |
| Exercise final-cycle estimate MAE (L/min) | 1.123 | 0.167 |
| Rest last-cycle mean Pao (mmHg) | 69.18 | 68.70 |
| Rest late figure Pao MAE (mmHg) | 64.92 | 60.68 |
| Rest late figure Qs MAE (L/min) | 0.15 | 0.36 |
| Exercise late figure Qs MAE (L/min) | 1.75 | 1.37 |
| Exercise Qs change (L/min) | +1.38 | +0.99 |
| Exercise last-cycle mean Qs (L/min) | 3.99 | 3.63 |
| Exercise last-cycle mean speed (rpm) | 2292 | 1970 |

The optional Eq. 2 coefficient b = 1.45597e−8 Nm / ((L/min)(rad/s)²) projects hydraulic output torque (head × flow / angular speed in SI) onto Qω² using 27 [bench readings](../paper/REFERENCE_DATA.md). Ten held-out points give 0.321 mNm MAE against the same proxy. Actual shaft torque and efficiency remain unknown. The legacy linear drag is retained.

After PWM initialization the observer uses motor speed, current and the previous held voltage to solve for constant equivalent torque over each interval. Division by b times squared midpoint speed estimates flow. This engineering alternative replaces the ARX predictor and shares exact motor parameters with the simulator. Accuracy is conditional on noiseless telemetry. Six closed-loop tests passed. Replaying both CSVs with the final observer from the initial estimate reproduced subsequent estimates within 3e−12 L/min.

The observer reduces Exercise flow error but speed moves farther from the paper. Rest mean pressure remains low. Avoid promoting this profile as a reproduction. Prioritize independent motor/load measurements before further controller tuning.

## Motor feedback and endpoint compatibility

The notebook exports `paper_simulation/drive_check.csv` for completed sampled HF cases. Tested against the two saved end-expiration runs without integration. The fixed ARX estimator sees only applied PWM. With a = b = d = 0, pump flow cannot affect motor speed or current. For the provisional drive the steady duty at mechanical speed ω is (0.01 + 1 × 0.001 / 0.2) × ω / 6. The two stages give 5 L/min per unit duty.

| Case | Narrative rpm | Steady duty | Implied estimate (L/min) | Table Qp (L/min) | Required steady Pao − Plv (mmHg) |
|---|---:|---:|---:|---:|---:|
| Rest | 2100 | 0.550 | 2.75 | 2.0 | 43.13 |
| Exercise | 3500 | 0.916 | 4.58 | 2.8 | 106.56 |

These are conditional steady calculations using the provisional head and cannula. The paper does not establish simultaneous steady endpoints. In the saved Exercise run, sampled flow bias shifted from −0.12 to −1.15 L/min. A single gain change cannot match both endpoint pairs. The speed increase follows the scheduled reference via PWM. The model cannot respond to an independent hydraulic disturbance through that feedback path.

Prioritize paired load, speed and current measurements to identify flow-dependent torque and synchronized PWM and flow for the estimator. Avoid fitting the two endpoints as calibration data. Retain the simulated pump flow for evaluation only.

## 2026-12-15 · Figure and endpoint audit

Visually checked publisher panels [6a–f](https://mdpi-res.com/applsci/applsci-12-11537/article_deploy/html/images/applsci-12-11537-g006a-550.jpg), [7a–b](https://mdpi-res.com/applsci/applsci-12-11537/article_deploy/html/images/applsci-12-11537-g007a-550.jpg) and [7c–h](https://mdpi-res.com/applsci/applsci-12-11537/article_deploy/html/images/applsci-12-11537-g007b-550.jpg) at 550 px. The visible scales support the existing approximate readings. No higher-resolution re-extraction was available.

The notebook now exports `paper_anchor_check.csv` before simulation. Seven of ten scalar references lie outside the 72–78 s retained pixel bands after expanding by two pixels. This is window-specific. The paper does not specify equivalent endpoint windows or pressure statistics.

| Signal | Published scalar | Late raster center | Expanded band |
|---|---:|---:|---:|
| Rest Pao (mmHg) | 100 | 131.83 | 122.93–143.73 |
| Exercise Pao (mmHg) | 80 | 56.65 | 48.62–64.17 |
| Exercise Qs (L/min) | 2.8 | 2.28 | 2.23–2.34 |

Figure 7a falls from 3.49 at 50–52 s to 2.90 at 56–58 s, ahead of the Methods ramp. Preserve 60–70 s. Use the text for direction, figure windows for waveform error and Table 4 for separate cycle comparisons. Keep the wrong Exercise direction as an unresolved model error. Avoid optimizing a pooled score or shifting traces. The prior request to check axes is complete at publisher HTML resolution.

## 2026-12-15 · Fixed thoracic pressure sensitivity

[Lim et al. 2010, Eq. 2 and accompanying text](https://doi.org/10.1109/TBME.2009.2031629) includes external pressure. The closed-chest end-expiration value of −4 mmHg was applied to the aorta, vena cava, cardiac chambers and pulmonary compartments. Systemic peripheral and venous external pressures stay at zero. This tests one boundary condition without respiration or a change in resistance laws. Bakouri 2022 does not establish the offset.

Local [runner](https://github.com/MehdiGhouryani/MBS/commit/8c11927ae99d307854b14f0698109b3752c20797) with `--paper-reference --end-expiration`, baseline head. Both HF cases reached 80 s with volume schedule errors below 0.002 mL. Three vascular tests passed.

| Metric | 0 mmHg | −4 mmHg |
|---|---:|---:|
| Rest last-cycle Pao (mmHg) | 69.18 | 67.49 |
| Rest Pao MAE 72–78 s (mmHg) | 64.92 | 66.83 |
| Exercise last-cycle Qs (L/min) | 3.99 | 4.03 |
| Exercise change in Qs (L/min) | +1.38 | +1.40 |
| Exercise Qs MAE 72–78 s (L/min) | 1.75 | 1.78 |

Leave END_EXPIRATION disabled. Both primary errors increased. Recheck figure axis calibration and pressure statistic against high-resolution originals before another model change. No further pressure-offset sweep warranted.

## 2026-12-15 · Feasibility before any more runs

The notebook now exports `vascular_feasibility.csv` before integration. For periodic averages the kernel has zero net P_sa compartment storage, so AO_TO_SA and SA_TO_SC agree. The capillary node has no storage. Assuming Qs denotes that main path, Psv = Pao − (Rao + Rsa + Rsv) × Qs / 0.06 for L/min. The linear venous law with nonnegative effective V0 requires Vsv ≥ Psv / Esv. Model priors are Rao 0.2, Rsv 0.12 mmHg·s/mL and Esv 0.013 mmHg/mL. See the [kernel](../legacy/MBS_TARGET_PLANT_V1_0_15.py.gz) and [figure readings](../paper/evidence/figure_reference_windows.csv).

* Rest 72–78 s centers imply at least 6179 mL in systemic veins alone, versus 2900 mL total. Even averaging raster minima for pressure and maxima for flow requires 5632 mL. This is conditional on periodic means and signal mapping. Figure centers can differ from time averages. The result does not invalidate the publication or apply directly to Table 4.
* Exercise centers require at least 1798 of 5800 mL, an inconclusive bound. Using the prior literal run's final-cycle pressure drops, AO_TO_SA = 13.290 × 0.06 / 0.2 = 3.99 L/min and SC_TO_SV = 7.988 × 0.06 / 0.12 = 3.99 L/min. Changing between those outputs cannot explain the gap to 2.8.

**Decision.** Avoid tuning PWM or unstressed volume alone against paired Rest figure centers. Obtain the original Qs measurement location, pressure statistic and human vascular pressure–volume law before changing priors. Keep published schedules and report figure and table errors separately. No additional integration for this screen.

## 2026-12-15 · Closed-loop reference comparison

Local runner [a65cf9b](https://github.com/MehdiGhouryani/MBS/commit/a65cf9bdbc1c338e448e25afd1aaec53a411db7f), baseline head, `--paper-reference` (notebook `PAPER_REFERENCE = True`). Both HF cases completed 80 s with volume schedule errors below 0.002 mL. Only the commanded sinusoid amplitude changed from 0.25 to 4 L/min per §2.5. This allows negative commands. Exercise follows Methods (mean 2.5 → 3), contractility +20%, R_sa 1.11 → 0.555 over 60–70 s. Keep the verified default for regression. No further Kaggle replay needed for this check.

| Metric | [Recorded Kaggle baseline](https://github.com/MehdiGhouryani/MBS/blob/a0a351def1f041076fa16cf5226d9de044e1ed6a/NEXT_STEPS.md) | Literal amplitude |
|---|---:|---:|
| Rest Pao figure MAE, 72–78 s (mmHg) | 66.95 | 64.92 |
| Rest systemic flow figure MAE (L/min) | 0.12 | 0.15 |
| Exercise systemic flow figure MAE (L/min) | 1.75 | 1.75 |
| Exercise systemic flow change (L/min) | +1.39 | +1.38 |

Rest final-cycle mean Pao was 69.18 mmHg (Table 4 reports 100, statistic unspecified). Figure 6e digitized centers average 131.83 mmHg over 72–78 s. Keep these comparisons separate. Final pump flows were 2.62 and 4.11 L/min versus Table 4 values of 2 and 2.8.

**Next decision.** Verify which branch Figure 7a measures before fitting feedback. With the current SA_TO_SC definition, ΔP = Qs × R_sa / 0.06. The narrative 3.5 → 2.8 L/min requires arterial-to-capillary gradients of 64.75 → 25.90 mmHg. The model gives 48.31 → 36.94 (2.61 → 3.99 L/min). Check the downstream vascular parameters and Rest unstressed-volume assumption against original CVS inputs. Exercise estimated flow undershoots actual pump flow by 1.11 L/min in the last sampled cycle, but the prior speed replay also missed the trend. Prioritize synchronized load and pump data over a controller sweep. Do not promote the resistance overrides.

## Verified state

| Run | Result |
|---|---|
| Latest Kaggle baseline | Source `762cc2e43822642db08df0ff5bc2f31340f65022` verified. Five files fetched, 112 tests passed, and all three scenarios reached 80 s. The run took 519.0 s and exported a 1,140,637-byte ZIP. The supplied log establishes export success. |
| Earlier correction experiments on Kaggle | Both completed. They show how pressure and flow respond to engineering changes in resistance. |
| Speed replay with the VentrAssist bench head, local | Both HF scenarios reached 80 s. Rest last-cycle aortic pressure was 94.10 mmHg with pump flow 3.68 L/min. Exercise systemic flow still increased by 1.02 L/min, and pump flow hit the 6.0 L/min cap. |

The latest Kaggle run used the default closed-loop baseline. Speed replay and the bench-head fit are optional diagnostics. Baseline execution and packaging are verified. Quantitative reproduction remains open, especially for Rest aortic pressure and Exercise systemic flow.

## Continue here

1. Preserve the published protocol, including the 50% Exercise reduction in arterial resistance. Use the baseline as the regression comparison.
2. Seek the original Simulink model, parameter and initial-state files, and synchronized pressure, flow, rotor speed, motor current and PWM. Publicly located evidence includes a VentrAssist head fit and canine flow envelopes. The latter lack the aligned signals needed to identify the article's estimator.
3. With usable source data, constrain the cannula and motor against physical measurements before fitting the controller. Compare pressure, speed and pump/systemic flow on the published figure windows and report Table 4 separately because its pressure statistics are unspecified.

**New-chat starting point:** Continue the MBS project on `main` from this file. Preserve `notebooks/MBS_PAPER_SIMULATION.ipynb` as the single Kaggle notebook. The baseline is confirmed on Kaggle. Use the [reference data audit](../paper/REFERENCE_DATA.md) to identify a source-backed change that addresses Rest pressure and Exercise flow without changing the published schedule.

[Detailed history, test measurements and experiments](https://github.com/MehdiGhouryani/MBS/blob/a0a351def1f041076fa16cf5226d9de044e1ed6a/NEXT_STEPS.md)

# MBS progress and next steps

The approximate simulation runs Constant Speed, HF/Rest and HF/Exercise from the HF baseline through 80 s. The [single notebook](notebooks/MBS_PAPER_SIMULATION.ipynb) exports plots, CSVs and a ZIP. The [approximation profile](config/approximate_paper_simulation.json) records provisional actuator, PWM, estimator and volume-transfer inputs. See the [paper-to-code map](paper/REFERENCE.md) for source definitions.

## Run

```bash
python scripts/run_paper_simulation.py
python scripts/run_protocol_sensitivity.py --group protocol
python scripts/run_protocol_sensitivity.py --group hydraulics
python scripts/run_protocol_sensitivity.py --group vascular
python scripts/run_protocol_sensitivity.py --group control
```

The sensitivity runner writes one trace and summary per case. Use `--case` to select individual cases. The [comparison module](src/mbs/paper_comparison.py) uses the 59.2–60 s and 79.2–80 s cycles with interpolated boundaries and time-weighted means. Table 4 leaves the pressure statistic unspecified, so the JSON also reports distance to the sampled cycle range.

## Verified baseline

| Scenario | End (s) | Final volume (mL) | Speed before → after (rpm) | Final-cycle pump flow (L/min) |
|---|---:|---:|---:|---:|
| Constant Speed | 80 | 5500.000 | 2950 → 2950 | 3.75 |
| HF/Rest | 80 | 2900.001 | 3356 → 1891 | 2.53 |
| HF/Exercise | 80 | 5800.000 | 2006 → 2292 | 4.11 |

- **HF/Rest volume test:** 70%, 85% and 95% compensation gave mean aortic pressures of 63.60, 67.13 and 69.30 mmHg. The move from 85% to 95% also increased left atrial pressure from 16.69 to 18.91 mmHg, against the 15 mmHg table value.
- **HF/Exercise trend:** systemic flow rose by 1.393 L/min. Holding resistance, reference mean and LV/RV elastance individually reduced the rise to 0.474, 1.077 and 1.149 L/min respectively. [Figure 7a](https://mdpi-res.com/applsci/applsci-12-11537/article_deploy/html/images/applsci-12-11537-g007a-550.jpg) shows a decrease. Estimator MAE against actual flow was 0.371 L/min in Rest and 1.121 L/min in Exercise.
- Absolute mass-balance residuals stayed below 0.000001 mL in the baseline and prior sensitivity runs. The original [comparison and protocol review](https://github.com/MehdiGhouryani/MBS/blob/efdff079ec0f17e495e03f58fa9bad93b8bb5aea/NEXT_STEPS.md) retains the detailed tables.

## HF/Rest hydraulic review

| Stage | Completed action | Remaining at that stage |
|---|---|---:|
| Review and organize | Moved paper comparisons into `src/mbs/paper_comparison.py`, made experiment definitions explicit, and passed all 106 tests. | ~35% |
| Compare | Ran four hydraulic variations at the same 85% volume compensation through 80 s. | ~10% |
| Verify | Checked three hemodynamic targets, mass residuals, and the single notebook source pin. | 0% for this review |

| Variant | Mean aortic pressure (mmHg) | Mean left atrial pressure (mmHg) | Mean pump flow (L/min) |
|---|---:|---:|---:|
| Baseline | 67.13 | 16.69 | 2.53 |
| Pump head offset −10 mmHg | 60.80 | 18.02 | 2.26 |
| Pump head offset +30 mmHg | 85.54 | 13.32 | 3.32 |
| Cannula resistance ×0.5 | 70.26 | 16.09 | 2.66 |
| Cannula resistance ×1.5 | 64.50 | 17.19 | 2.42 |
| Table 4 reference | 100 | 15 | 2.00 |

Higher pump head brings aortic and left atrial pressure closer to the reference but raises pump flow farther above 2 L/min. More cannula resistance brings flow closer to 2 L/min but lowers aortic pressure. All four variations finished at 80 s with absolute mass residual below 0.000001 mL. Keep the baseline profile for the main notebook and use the hydraulic group for these experimental settings.

## HF/Rest vascular audit

| Stage | Completed action | Remaining at that stage |
|---|---|---:|
| Review and organize | Moved vascular pressure evaluation and pressure-budget terms into `src/mbs/vascular_audit.py`. Added per-branch trace fields and a last-cycle budget in the notebook. | ~35% |
| Run | Replayed the baseline and raised systemic arterial resistance or arterial elastance by 50% during the 60–70 s ramp. | ~10% |
| Verify | All three reached 80 s. Checked 108 tests, budget closure below 1e−9 mmHg, mass residual below 1e−6 mL and the notebook output locally. | 0% for this audit |

| Setting | Mean aortic pressure (mmHg) | Mean left atrial pressure (mmHg) | Mean pump flow (L/min) |
|---|---:|---:|---:|
| Baseline | 67.13 | 16.69 | 2.53 |
| Resistance ×1.5 | 72.28 | 18.11 | 2.08 |
| Aortic and systemic arterial elastance ×1.5 | 68.03 | 17.52 | 2.53 |
| Table 4 reference | 100 | 15 | 2.00 |

The last baseline cycle decomposes mean aortic pressure into 10.43 mmHg central venous pressure and drops of 7.96 (aorta to systemic artery), 43.49 (artery to capillary), 4.70 (capillary to vein) and 0.55 (vein to vena cava). Raising resistance increases the dominant drop to 51.80 mmHg, while systemic flow falls from 2.35 to 1.87 L/min. Pressure and pump flow move toward their references, while left atrial pressure moves away. The production profile uses the article’s HF/Rest resistance schedule. The alternate resistance and elastance settings are explicit sensitivity experiments.

## HF/Rest controller review

| Stage | Completed action | Remaining at that stage |
|---|---|---:|
| Instrument | Recorded requested and applied duty separately. Added duration-weighted estimation, tracking and clipping metrics before, during and after the ramp. | ~35% |
| Run | Replayed baseline, lowered the PWM floor from 45% to 35%, and reduced estimator input gain by 10% in separate trials. All reached 80 s. | ~10% |
| Verify | Passed 109 tests and regenerated the controller table in the notebook from the verified trace. | 0% for this review |

| HF/Rest trial | Transition estimation bias (L/min) | Transition actual tracking MAE (L/min) | Last-cycle lower clipping | Mean aortic pressure (mmHg) | Mean pump flow (L/min) |
|---|---:|---:|---:|---:|---:|
| Baseline | +0.967 | 0.830 | 25.0% | 67.13 | 2.53 |
| Lower PWM floor | +0.990 | 0.888 | 12.5% | 61.94 | 2.32 |
| Lower estimator gain | +0.539 | 0.547 | 25.0% | 67.89 | 2.56 |

Baseline transition bias is positive, while last-cycle bias is −0.056 L/min. A single gain reduction improves transition tracking but increases last-cycle estimation MAE from 0.373 to 0.426 L/min on these sampled windows. Lowering the PWM floor reduces clipping and brings pump flow closer to Table 4, while worsening aortic and left atrial pressure. Keep the baseline controller settings in the production approximation.

## Raster comparisons from Figures 5–7

The 550 px publisher images yielded 216 two-second windows from 12 panels. The model exports 90 like-for-like windows per controlled scenario, preserving the printed time axis. The panels for estimated and desired flow (6g/7g) are stored as combined raster envelopes because the traces overlap. Figure 5 loop bounds preserve the legend order, which conflicts with the direction in the text. See [calibration and regeneration](paper/FIGURE_DIGITIZATION_PROTOCOL.md).

| Signal at 74–76 s | Raster center | Baseline model mean |
|---|---:|---:|
| HF/Rest systemic flow (L/min) | 2.15 | 2.24 |
| HF/Rest speed (rpm) | 1901 | 1902 |
| HF/Rest aortic pressure (mmHg) | 131.93 | 65.25 |
| HF/Exercise systemic flow (L/min) | 2.28 | 4.03 |
| HF/Exercise speed (rpm) | 3080 | 2306 |

The raster comparison and Table 4 use separate evidence. The 74–76 s HF/Rest raster pressure center lies above the Table 4 scalar reference of 100 mmHg. The pressure statistic for Table 4 is unspecified. The digitization does not resolve that difference.

## Fit and temporal holdout review

Used 14 two-second windows from 42–70 s for fitting and three windows from 72–78 s for late-time assessment. The 70–72 s window is omitted. Compare pressure, speed and systemic flow separately. These windows come from the same figures and assess time transfer within a scenario. All four trial runs reached 80 s. The Constant Speed regression also reached 80 s.

Run the fixed trial set with `python scripts/run_protocol_sensitivity.py --group fit`. The HF/Rest trials raise the head intercept by 30 mmHg, arterial resistance by 50% over the ramp, or both. The HF/Exercise trial lowers the intercept by 15 mmHg, the squared-speed head coefficient by 45%, and the estimator input gain by 25%. These engineering trials are recorded independently of the baseline profile.

| Trial | Fit aortic MAE (mmHg) | Holdout aortic MAE (mmHg) | Holdout systemic flow MAE (L/min) | Holdout speed MAE (rpm) |
|---|---:|---:|---:|---:|
| HF/Rest baseline | 22.18 | 66.95 | 0.12 | 7.53 |
| HF/Rest head | 27.73 | 48.07 | 0.85 | 7.53 |
| HF/Rest resistance | 21.44 | 62.43 | 0.41 | 7.53 |
| HF/Rest head and resistance | 26.70 | 41.21 | 0.23 | 7.53 |
| HF/Exercise baseline | 22.70 | 15.91 | 1.75 | 768.65 |
| HF/Exercise speed and flow adjustment | 11.72 | 8.77 | 1.30 | 8.52 |

The combined Rest trial improves holdout pressure accuracy at the expense of fit-window pressure accuracy and holdout flow. The Exercise trial improves speed, systemic flow and aortic pressure on holdout, while systemic-flow fit MAE rises from 0.72 to 0.90 L/min and mean systemic flow still rises by 1.42 L/min across the protocol. The notebook continues to use the common baseline profile and shows fit/holdout scores per signal. The clean test run passed 110 tests.

## Verified approximation package

The common baseline profile remains the deliverable. The parameter trials are preserved as experiments. The main gaps are HF/Rest aortic pressure and the direction of systemic flow in HF/Exercise. Figure 5 ordering and the overlapping curves in Figures 6g and 7g remain explicitly unresolved. Exact reproduction depends on unpublished inputs and raw traces.

The pinned notebook ran end to end on Python 3.12.16. All 110 tests passed. The verified ZIP contained 18 files, including the three 80-second traces and their plots, both controlled-scenario comparison CSVs, the fit/holdout scores, and the run manifest. The local archive SHA-256 was `5ec19b948332c19ffd231345ea5256a42dec7021acdd7a458816e947b638684e`. Its source pin was `9de64dea0ec208a10f946cff0e7df275ddfe7e57`.

**Remaining for the local approximate deliverable: 0%.** Kaggle execution has not been verified. The [GitHub Actions run](https://github.com/MehdiGhouryani/MBS/actions/runs/49518937956) tracks end-to-end verification on Python 3.11.

## Kaggle notebook preparation

The notebook fetches the exact source commit into a temporary directory, shows per-scenario progress, and includes a simulation log in the export. Failed runs export a separate partial ZIP. See the [Kaggle run instructions](notebooks/README.md). The [preceding GitHub Actions run](https://github.com/MehdiGhouryani/MBS/actions/runs/49518937956) verified the pinned model and baseline bundle on Python 3.11.

## Kaggle evidence and correction runs

The supplied Kaggle run completed all three 80 s scenarios and 110 tests. Its 19-file archive passed CRC validation on review. The source pin was `9de64dea0ec208a10f946cff0e7df275ddfe7e57` and the archive SHA-256 was `96ecd380d4789bcce97b72364f524e0e6619b8d1b14489eb1bab607d318487e3`.

Run the baseline and four local trials with `python scripts/run_protocol_sensitivity.py --group corrections`. In the notebook, `RUN_CORRECTION_EXPERIMENTS = True` adds the selected Rest and Exercise trials while retaining the baseline run. The trial outputs are exported under `correction_experiments/`. All four local trials reached 80 s with absolute volume-balance residual under 0.000001 mL.

| Trial | Holdout aortic MAE (mmHg) | Holdout systemic flow MAE (L/min) | Last-cycle left atrial pressure (mmHg) | Pre-to-post systemic flow change (L/min) |
|---|---:|---:|---:|---:|
| HF/Rest Kaggle baseline | 66.95 | 0.12 | 16.69 | −1.70 |
| HF/Rest pressure–flow trial | 23.19 | 0.20 | 15.17 | −3.02 |
| HF/Rest high afterload | 9.43 | 0.21 | 14.45 | −3.35 |
| HF/Exercise Kaggle baseline | 15.91 | 1.75 | 18.94 | +1.39 |
| HF/Exercise low-flow trial | 25.06 | 0.04 | 26.36 | +0.13 |
| HF/Exercise high afterload | 28.10 | 0.33 | 27.42 | −0.16 |

The notebook selects the moderate Rest trial to balance the last-cycle aortic pressure (111.80 mmHg), atrial pressure (15.17 mmHg), and pump flow (2.37 L/min). The higher-afterload Rest trial gives a closer late raster pressure but increases the fit-window aortic MAE to 34.84 mmHg versus 22.18 for the baseline. The selected Exercise trial reproduces the sign of the systemic flow change with a smaller decline than the raster, and it moves left atrial pressure farther from the paper reference. The final Exercise resistance for that trial is 1.9425 mmHg·s/mL. This overrides the article's nominal 0.555 value as a sensitivity experiment. The common paper-schedule profile remains the default.

## Same-device data

Added [VentrAssist reference data and evidence](paper/REFERENCE_DATA.md): 37 mock-loop pressure–flow readings with whole-speed holdout, plus 14 canine measured-flow cycle envelopes for external comparison. The optical digitization and held-out fit are recorded. The opt-in bench-head integration completes Constant Speed and HF/Exercise, while HF/Rest stops at 3.24 s. The next input should be pressure/pump flow/cannula-loss information and synchronized PWM/speed/flow recordings for duty-to-flow identification. Further coefficient changes based solely on Table 4 targets remain experimental. The existing paper-schedule profile stays the default.

## Speed-endpoint diagnostic

The verified Kaggle baseline remains the delivery profile. The diagnostic removes estimator/controller feedback while retaining each published volume, elastance and resistance schedule. It uses the reported speed endpoints, connected by a smooth engineering ramp over 60–70 s. The related-device head fit uses digitized data through 3000 rpm; the 3500 rpm Exercise endpoint extrapolates it.

```bash
python scripts/run_paper_simulation.py --speed-replay --pump-head ventrassist-bench --output-dir outputs/bench_speed_replay
```

| Open-loop diagnostic | End | Last-cycle aortic pressure (mmHg) | Last-cycle pump flow (L/min) | Systemic flow change (L/min), pre → post |
|---|---:|---:|---:|---:|
| HF/Rest, provisional head | 80 s | 71.72 | 2.73 | −1.02 |
| HF/Rest, bench head | 80 s | 94.10 | 3.68 | −1.66 |
| HF/Exercise, provisional head | 80 s | 95.25 | 5.67 | +2.10 |
| HF/Exercise, bench head | 80 s | 100.42 | 6.00 (cap) | +1.02 |

Bench-head Rest completes in open loop, compared with a stop at 3.24 s for the old PWM-only closed loop. Its late aortic raster MAE falls from 62.12 mmHg (provisional head, open loop) to 39.10 mmHg but pump flow stays above the 2.0 L/min scalar table reference. Exercise still gives the opposite systemic-flow direction under the published resistance reduction, even at the reported 3500 rpm. Both head profiles require physical-model work before closed-loop tuning can establish reproduction.

The related greyhound cannula fit is not a substitute human parameter set. Its steady drop at 6 L/min is about 18.11 mmHg versus 50 mmHg for the provisional quadratic cannula, so copying it does not supply extra steady loss to counter the current over-flow. The same-device bench head has no paired supply/load data for this human-model protocol. Obtain the original scenario parameter file and aligned pump-flow, arterial/ventricular pressures, PWM, speed and motor current, or equivalent independently measured load and cannula curves, before identifying those coefficients. A numerical fit to only the published endpoints cannot independently identify those effects.

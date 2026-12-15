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

## Remaining to the final research deliverable

**Approximately 25% remains** for a documented and quantitatively compared approximation. The executable approximation is complete. This estimate tracks remaining deliverables rather than physiological accuracy.

| Remaining work | Share of total |
|---|---:|
| Identify a pressure/flow and estimator approximation using separate fit and holdout windows, then retest all three scenarios. Preserve the paper protocol and label engineering assumptions. | ~10% |
| Extract usable reference traces from Figures 5–7 and report comparable windows, errors and uncertainty for each scenario. | ~10% |
| Verify the final pinned notebook and exported bundle in the intended runtime and record the reproducible release. | ~5% |

Next, extract the reference windows and traces before further tuning. Start with Figures 6a/b/g and 7a/b/g so speed, systemic flow and estimated/reference flow can be compared separately. Exact source-equivalent reproduction still depends on unpublished parameters and raw traces.

# MBS progress and next steps

The approximate simulation runs Constant Speed, HF/Rest and HF/Exercise from the HF baseline through 80 s. The [single notebook](notebooks/MBS_PAPER_SIMULATION.ipynb) exports plots, CSVs and a ZIP. The [approximation profile](config/approximate_paper_simulation.json) records provisional actuator, PWM, estimator and volume-transfer inputs. See the [paper-to-code map](paper/REFERENCE.md) for source definitions.

## Run

```bash
python scripts/run_paper_simulation.py
python scripts/run_protocol_sensitivity.py --group protocol
python scripts/run_protocol_sensitivity.py --group hydraulics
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

## Next stage

Audit the HF/Rest pressure drop across the systemic circulation at the observed pump flows. Use that audit to test whether resistance or vascular pressure–volume assumptions can reduce the aortic-pressure gap without increasing pump flow. Keep the article’s protocol schedule and report any alternative vascular settings as explicit experiments.

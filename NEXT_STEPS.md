# MBS progress and next steps

**Milestone:** approximate end-to-end paper simulation. All three protocols complete locally from the HF baseline through 80 s. This milestone measures executable coverage and trace export. Scientific agreement is measured by the residuals below.

| Stage | Completed action | Remaining at that stage |
|---|---|---:|
| Preparation | Read the article, mapped sources to code, and consolidated the workflow into one notebook. | ~40% |
| Implementation | Added a CLI, converged per-protocol starting states, and recorded actuator, estimator and volume-transfer assumptions in a shared profile. | ~25% |
| Scenario verification | Ran Constant Speed, HF/Rest and HF/Exercise to 80 s. Checked final volumes, mass balance, fixed speed and Table 4 residuals. | ~5% |
| Notebook and export | The notebook calls the same CLI and exports CSV traces, plots, source revision and assumptions. | 0% after ZIP verification |

## Run

```bash
python scripts/run_paper_simulation.py
```

Run the [single notebook](notebooks/MBS_PAPER_SIMULATION.ipynb) to also generate the plots and ZIP. The [approximation profile](config/approximate_paper_simulation.json) uses provisional actuator and PWM settings, a fixed two-stage ARX proxy, a 0.25 L/min reference amplitude, proportional volume removal and an 85% reduction of the removed volume in the vascular unstressed-volume term. The paper does not specify that volume mapping. Kalman correction and online RLS adaptation are omitted in this profile. The Healthy Table 4 row is a separate reference.

## First execution

| Protocol | End (s) | Final volume (mL) | Speed before → after (rpm) | Mean pump flow after (L/min) |
|---|---:|---:|---:|---:|
| Constant Speed | 80 | 5500.000 | 2950 → 2950 | 3.75 |
| HF/Rest | 80 | 2900.001 | 3356 → 1891 | 2.53 |
| HF/Exercise | 80 | 5800.000 | 2009 → 2292 | 4.11 |

Absolute mass-balance residuals were below 0.000001 mL. Pressure values below are **last-cycle mean minus Table 4 target**. Table 4 does not define its pressure statistic. The JSON also reports cycle minima and maxima.

| Protocol | ΔP_la (mmHg) | ΔP_ao (mmHg) | ΔP_lv (mmHg) | ΔQp (L/min) |
|---|---:|---:|---:|---:|
| HF/Rest | +1.70 | −32.85 | −60.21 | +0.53 |
| HF/Exercise | +8.93 | −7.81 | −40.30 | +1.31 |

Rest speed falls and Exercise speed rises as in the article. The model’s systemic flow rises during Exercise, while §3.3 reports a decrease.

## Comparison review

| Stage | Completed action | Remaining at that stage |
|---|---|---:|
| Review | Verified the previous CI run, the 80 s traces and the article’s reported speed and systemic-flow endpoints. | ~70% |
| Improve | Defined pre/post windows at 59.2–60 s and 79.2–80 s for the 0.8 s model cycle. Added interpolated boundaries, time-weighted means, and separate tracking and estimation MAE. | ~35% |
| Verify | Recomputed comparisons on all three traces, checked Figure 7a directly and added tests for off-grid boundaries and incomplete trace coverage. | 0% for the comparison review |

The previous table shows the first execution. The reviewed comparison uses the same approximation profile and verifies the results against the sampled cycle range. Table 4 does not define its pressure statistic. Figure 6–7 reference endpoints are taken from the article narrative. [Article](https://doi.org/10.3390/app122211537)

| Scenario | Largest distance outside Table 4 pressure range | Estimation MAE (L/min) | Estimated-vs-reference MAE (L/min) |
|---|---|---:|---:|
| HF/Rest | Aortic pressure, 32.29 mmHg below target | 0.371 | 0.475 |
| HF/Exercise | Aortic pressure, 7.19 mmHg below target | 1.121 | 0.281 |

The exercise LV pressure target of 80 mmHg lies inside the modeled sampled range of 10.36–110.90 mmHg. The exercise systemic-flow change is +1.39 L/min in the model and −0.7 L/min in the paper narrative. Figure 7a also shows a decrease, with a peak near 3.5 L/min around 50 s and a visual estimate near 2.3 L/min at 80 s. The figure and narrative support the direction as a comparison target. Their endpoint values and timing differ. [Figure 7a](https://mdpi-res.com/applsci/applsci-12-11537/article_deploy/html/images/applsci-12-11537-g007a-550.jpg)

## Protocol sensitivity

| Stage | Completed action | Remaining at that stage |
|---|---|---:|
| Set up | Added a reproducible sensitivity runner using the existing solver and comparison windows. Started five one-at-a-time perturbations. | ~40% |
| First results | Verified both Rest perturbations and the Exercise resistance and reference perturbations through 80 s. | ~15% |
| Verify | Verified the Exercise elastance perturbation, compared all five runs with the existing 85% baseline, and passed all 106 tests. | 0% for this sensitivity study |

Run `python scripts/run_protocol_sensitivity.py` to reproduce the baseline and perturbations. Use `--case` to select one or more cases. The script writes a trace and summary to each case directory. Each run starts from its own periodic HF state. The 60–70 s total-volume schedule and proportional compartment sink are the same in the Rest cases. The varied fraction weights only how much of the removed volume is reflected in the vascular unstressed-volume term.

| HF/Rest compensation | Post-cycle mean aortic pressure (mmHg) | Post-cycle mean left atrial pressure (mmHg) |
|---|---:|---:|
| 70% | 63.60 | 13.19 |
| 85%, baseline | 67.13 | 16.69 |
| 95% | 69.30 | 18.91 |

Increasing compensation from 85% to 95% raises mean aortic pressure by 2.17 mmHg but also moves mean left atrial pressure farther from the Table 4 reference. The aortic target of 100 mmHg still lies outside the simulated cycle.

| HF/Exercise perturbation | Systemic flow change (L/min) |
|---|---:|
| Published schedule, approximate model baseline | +1.393 |
| Hold systemic vascular resistance at 1.11 mmHg·s/mL | +0.474 |
| Hold mean reference flow at 2.5 L/min | +1.077 |
| Hold LV/RV elastances at HF baselines | +1.149 |

The resistance change has the largest effect of these individual perturbations. None of the tested changes reproduce the decreasing systemic flow seen in Figure 7a. Each perturbation reached 80 s with absolute mass residual below 0.000001 mL. The production approximation still uses 85% compensation and the full Exercise schedule.

## Next stage

Test pressure–flow coupling in HF/Rest at the same volume schedule. Compare pump head and cannula resistance variants using both aortic pressure and pump flow, with left atrial pressure as an additional check. Keep the paper’s Exercise resistance ramp and check the direction of systemic flow as a separate criterion.

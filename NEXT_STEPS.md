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

## Next stage

Use the Figure 6–7 speed, flow and pressure traces to establish comparison windows and pressure statistics. Then refine the shared pump/estimator profile and the HF/Rest volume treatment against those observables, and rerun all three scenarios with the same CLI. See the [paper-to-code map](paper/REFERENCE.md).

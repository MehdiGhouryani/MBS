# Kaggle results · 15 December 2026

[Full Kaggle export](MBS_Kaggle_Results.zip) · [Numerical results](paper_comparison.csv) · [Run manifest](run_manifest.json) · [Notebook](../../notebooks/MBS_PAPER_SIMULATION.ipynb)

The run completed all three 80-second scenarios. Each trace contains 801 samples at 0.1-second intervals. The software suite passed 115 tests.

## Last cardiac cycle

The values below are time-weighted means from the simulated traces. Pump flow passes through the device. Systemic flow is measured from the arterial to the capillary compartment.

| Variable | Unit | Rest | Exercise |
|---|---|---:|---:|
| Aortic pressure | mmHg | 86.34 | 95.67 |
| Left atrial pressure | mmHg | 16.88 | 23.12 |
| Left ventricular pressure | mmHg | 35.76 | 45.89 |
| Pump flow | L/min | 1.84 | 3.12 |
| Systemic flow | L/min | 2.13 | 2.96 |
| Rotor speed | rpm | 2354.85 | 2464.74 |

## Constant speed

![Constant speed simulation](figures/constant_speed.png)

## Rest

![Rest simulation](figures/hf_rest.png)

## Exercise

![Exercise simulation](figures/hf_exercise.png)

## Reproducibility

The archive preserves all 27 files from the Kaggle export. The figures, CSV and manifest shown here are identical copies. The archive includes the raw traces under `paper_simulation/`, model settings in `paper_simulation/summary.json` and source data under `reference_data/`.

- [Model revision](https://github.com/MehdiGhouryani/MBS/tree/9f58b2d9f73525c74a37778f7e75d8f066d56e98)
- [Notebook revision used for the run](https://github.com/MehdiGhouryani/MBS/blob/8956e8c98fad7cfc22c08b4dfbf08bcec1188091/notebooks/MBS_PAPER_SIMULATION.ipynb)
- Archive SHA-256 `6aac37ae0156dc7ec5065730e50cdff91235c67496878e5a783ed5ca9ff87163`

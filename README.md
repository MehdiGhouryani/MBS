# MBS · Rotary blood pump simulation

MBS couples a cardiovascular model with a rotary blood pump, a motor observer and a fuzzy PI controller. The simulation follows the scenarios described by [Bakouri et al. (2022), Applied Sciences 12, 11537](https://doi.org/10.3390/app122211537).

[Simulation notebook](notebooks/MBS_PAPER_SIMULATION.ipynb) · [Kaggle results](results/2026-12-15/) · [Download the full run](https://raw.githubusercontent.com/MehdiGhouryani/MBS/main/results/2026-12-15/MBS_Kaggle_Results.zip)

## Simulation protocol

Each scenario runs for 80 seconds. The transition starts at 60 seconds and ends at 70 seconds.

| Scenario | Scheduled change | Output |
|---|---|---|
| Constant speed | Reduce total blood volume by 300 mL | [Time series and pressure–volume loops](results/2026-12-15/figures/constant_speed.png) |
| Rest | Reduce total blood volume from 5800 to 2900 mL | [Rest plots](results/2026-12-15/figures/hf_rest.png) |
| Exercise | Increase ventricular contractility by 20% and halve systemic arterial resistance | [Exercise plots](results/2026-12-15/figures/hf_exercise.png) |

## Run on Kaggle

Import [MBS_PAPER_SIMULATION.ipynb](notebooks/MBS_PAPER_SIMULATION.ipynb), enable Internet, choose a CPU session and select **Run All**. The notebook downloads the pinned model and five reference files. The final cell exports a ZIP containing plots, time series, summary tables and the run configuration.

The default configuration is an engineering reconstruction. It estimates flow from simulated motor signals and uses one effective aortic resistance for both heart failure scenarios. See the [method](docs/MODEL.md) and [data sources](paper/REFERENCE_DATA.md).

## Project guide

| Area | Contents |
|---|---|
| [Notebook guide](notebooks/README.md) | Execution options and output files |
| [Model](src/mbs/) · [Configuration](config/) | Cardiovascular equations, pump, controller and parameters |
| [Paper](paper/README.md) · [Reports](reports/README.md) | Equations, source records and experiments |
| [Development](docs/DEVELOPMENT_RULES.md) · [Tests](tests/) | Implementation guidelines and verification |

## Local execution

Run these commands from the repository root in a Python virtual environment.

```bash
python -m pip install -r requirements-dev.txt
python scripts/run_paper_simulation.py --motor-observer --paper-reference --shared-aortic-trial
```

The command runs all three scenarios. The notebook also generates the report, figures and download archive.

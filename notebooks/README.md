# Running the simulation

1. Import [MBS_PAPER_SIMULATION.ipynb](MBS_PAPER_SIMULATION.ipynb) into Kaggle.
2. Enable Internet and set Accelerator to None. All five reference files are included in the pinned checkout.
3. Choose **Run All** with the default settings. Download `MBS_END_TO_END_RESULTS.zip` from the final cell or Output pane.

[Browse the completed Kaggle run](../results/2026-12-15/). A PASS records successful execution. An incomplete run exports a separate archive with a PARTIAL suffix.

## Outputs

- `paper_simulation/` contains time series, plots, model parameters and the solver log.
- `paper_comparison.csv` contains last-cycle statistics, published reference values and changes over time.
- `run_manifest.json` records the source commit, software versions and settings.

## Settings

The selected profile activates the motor observer and the 4 L/min reference amplitude. Both HF scenarios use a common estimate of effective aortic resistance. See the [model description](../docs/MODEL.md).

To run the PWM baseline, set `SHARED_AORTIC_TRIAL = False` before running the configuration cell. Leave it disabled for other sensitivity studies. Keep speed replay disabled when using the observer or literal reference.

For local reuse, set `MBS_REPO_DIR` to a clean checkout at the pinned commit. Validate changes with `python tools/validate_notebooks.py`.

# MBS Paper Simulation

[MBS_PAPER_SIMULATION.ipynb](MBS_PAPER_SIMULATION.ipynb) is the repository’s single notebook for Kaggle, local execution and CI.

## Run on Kaggle

1. Import the notebook. In **Session options**, set **Accelerator** to **None** and **Internet** to **On**. Start a fresh session to avoid already-imported packages.
2. Run all cells. The notebook fetches the pinned Git revision and prints a status line for each completed scenario.
3. Wait for `run status=PASS`. Download `MBS_END_TO_END_RESULTS.zip` from the final cell or the Output pane. To retain outputs on Kaggle, use **Save Version → Save & Run All**.

Raw files land in a new run directory under `/kaggle/working/MBS_END_TO_END_OUTPUTS/`. On a scenario failure the notebook uses `MBS_END_TO_END_RESULTS_PARTIAL.zip`. The ZIP contains `paper_simulation/simulation.log` when the simulation is enabled. If the source fetch fails, check Internet access and rerun setup.

The notebook verifies the exact model commit, shows Tables 3 and 4 and the protocol schedules, runs software smoke tests and exports the three approximate 0–80 s transition traces, plots and comparison summaries. For local reuse, `MBS_REPO_DIR` can point to a clean checkout already at the pinned commit. The notebook records the source revision, execution switches and environment in the result manifest.

## Selected run

Run once with defaults. The shared HF trial includes the motor observer and the 4 L/min reference amplitude. The resistance is an engineering estimate. Open `paper_comparison.csv` first, then `paper_anchor_check.csv` for differences between paper figures and text. A PASS confirms execution. The Exercise flow direction and pressure remain unresolved. Only the earlier PWM baseline has been confirmed on Kaggle.

To reproduce that baseline configuration, set `SHARED_AORTIC_TRIAL = False` before Run All. Disable the shared trial before using the alternative head or speed replay options below.

## Reference data

Setup fetches the five required reference files with the pinned GitHub revision, so Kaggle **Add Input** is unnecessary. The result archive includes the CSVs and calibration records under `reference_data/`, with file hashes in `run_manifest.json`.

`PUMP_HEAD_PROFILE = "baseline"` uses the original pump-head curve. To fit the pump head from the same-device VentrAssist bench curves and try it across the three scenarios, set `PUMP_HEAD_PROFILE = "ventrassist-bench"`. That experimental profile can stop HF/Rest before the transition and export the separate partial bundle. [Data and validation](../paper/REFERENCE_DATA.md)

`RUN_SPEED_REPLAY = True` selects the open-loop speed endpoint diagnostic for the session. See the [verified run and diagnostic results](../NEXT_STEPS.md).

Keep reusable model code in `src/mbs/`, command-line workflows in `scripts/` and notebook outputs clear before committing. Validate with `python tools/validate_notebooks.py`.

For implementation work, see the [paper-to-code map](../paper/REFERENCE.md) and [next steps](../NEXT_STEPS.md).

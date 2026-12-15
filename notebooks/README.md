# MBS Paper Simulation

[MBS_PAPER_SIMULATION.ipynb](MBS_PAPER_SIMULATION.ipynb) is the repository’s single notebook for Kaggle, local execution and CI.

In Kaggle, enable Internet, select a CPU runtime and run all cells. Download `MBS_END_TO_END_RESULTS.zip`. Raw run outputs are retained in a fresh subdirectory of `MBS_END_TO_END_OUTPUTS/`.

The notebook verifies the exact model commit, shows Tables 3 and 4 and the protocol schedules, runs software smoke tests and exports the three approximate 0–80 s transition traces, plots and comparison summaries. For local reuse, `MBS_REPO_DIR` can point to a clean checkout already at the pinned commit. The notebook records the source revision, execution switches and environment in the result manifest.

Keep reusable model code in `src/mbs/`, command-line workflows in `scripts/` and notebook outputs clear before committing. Validate with `python tools/validate_notebooks.py`.

For implementation work, see the [paper-to-code map](../paper/REFERENCE.md) and [next steps](../NEXT_STEPS.md).

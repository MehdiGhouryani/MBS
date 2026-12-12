# Research Notebooks

## Primary: End-to-End Research Notebook

[Open `MBS_END_TO_END_KAGGLE_NOTEBOOK.ipynb`](MBS_END_TO_END_KAGGLE_NOTEBOOK.ipynb)

- 32 cells, including 16 Python code cells.
- Pinned source snapshot: `e5529def7ef95af65eb409458bf616824fcc78d1`.
- Orchestrates environment setup, source integrity, evidence validation, unit tests, Table 3/4 references, scenario and initial-state audits, V_total sensitivity, open-/closed-loop software checks, 16-state periodic smoke tests, plots and result export.
- The source-calibrated 60–70 s transition is explicitly disabled and guarded because essential source parameters and accepted full-system initial states are unresolved.

### Execution

1. Open the Notebook in Kaggle.
2. Enable Internet for the initial GitHub clone.
3. Select a CPU runtime; no GPU is required by the current model.
4. Run all cells from top to bottom.
5. Download `MBS_END_TO_END_RESULTS.zip` from the Kaggle working directory.

The latest GitHub-hosted end-to-end execution passed in [Actions run 49007583903](https://github.com/MehdiGhouryani/MBS/actions/runs/49007583903). Its result bundle is [artifact 16631196173](https://github.com/MehdiGhouryani/MBS/actions/runs/49007583903/artifacts/16631196173). Kaggle execution is still a separate pending check.

## Compact: GitHub Reproduction Runner

[Open `MBS_GITHUB_REPRODUCTION_RUNNER.ipynb`](MBS_GITHUB_REPRODUCTION_RUNNER.ipynb)

This smaller notebook runs evidence/tests, short CVS–pump and sampled closed-loop smoke checks, and the full 16-state periodic software smoke runner. It shares the primary Notebook's source pin. It is not the primary analysis notebook.

## Notebook contract

- Keep model logic in `src/mbs/` and reusable command-line routines in `scripts/`.
- Keep code-cell outputs and execution counts empty in committed notebooks.
- Give every cell a stable ID and keep code cells independently compilable.
- Record the exact source commit and Python/library versions in each run manifest.
- Write generated files to the runtime output directory; do not commit transient plots, JSON smoke outputs or result ZIPs.
- Preserve the distinction between software verification and scientific validation.

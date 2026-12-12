# MBS notebooks

## End-to-End Research Notebook

[Open MBS_END_TO_END_KAGGLE_NOTEBOOK.ipynb](https://github.com/MehdiGhouryani/MBS/blob/main/notebooks/MBS_END_TO_END_KAGGLE_NOTEBOOK.ipynb)

The end-to-end notebook is the main interactive research entry point. It pins a repository revision and provides:

1. Kaggle bootstrap and environment/source-integrity checks.
2. Evidence-register validation and full unit-test execution.
3. Source-grounded Table 3 Healthy/HF baseline construction.
4. Scenario schedule and CVS-only initial-state provenance inspection.
5. Static V_total allocation sensitivity diagnostics.
6. Short open-loop and sampled closed-loop software smoke tests using explicitly synthetic fixtures.
7. Full 16-state HF/Rest and HF/Exercise periodic software smoke tests.
8. Figures, machine-readable run manifest, and a ZIP results bundle.

A passing notebook run is not physiological validation. The target 60–70 s transitions remain blocked by unpublished or unrecovered source information and unidentified target parameters. See [PROJECT_STATUS.md](../PROJECT_STATUS.md).

## GitHub CI runner

[MBS_GITHUB_REPRODUCTION_RUNNER.ipynb](https://github.com/MehdiGhouryani/MBS/blob/main/notebooks/MBS_GITHUB_REPRODUCTION_RUNNER.ipynb) is retained as a compact CI-oriented runner. It is not a replacement for the end-to-end research notebook.

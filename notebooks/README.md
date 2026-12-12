# MBS GitHub reproduction runner

Open MBS_GITHUB_REPRODUCTION_RUNNER.ipynb in Kaggle or Jupyter.

- Kaggle Internet must be enabled for the initial GitHub clone.
- The notebook checks out a pinned commit, installs requirements, validates the evidence register, runs unit tests, and executes short open-loop real-CVS and sampled closed-loop smoke tests.
- The long HF/Rest transition diagnostic is disabled by default because the current synthetic fixture is known to hit a physiological domain boundary. Enable it only for debugging.
- All motor/pump coefficients in the short integration cell are explicitly synthetic. A passing run is not a reproduction of the 2022 paper.
- The original V1.0.21 self-contained notebook is a separate historical artifact; this runner is the maintained GitHub-based entry point.

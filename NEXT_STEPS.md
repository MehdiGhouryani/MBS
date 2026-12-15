# MBS handoff and next steps

**Goal.** Reconstruct Bakouri et al. (2022), DOI [10.3390/app122211537](https://doi.org/10.3390/app122211537), using one Kaggle notebook and the published protocols. Use the nearest traceable data when original inputs are unavailable.

**Start here.** The [single notebook](notebooks/MBS_PAPER_SIMULATION.ipynb) fetches the pinned model and five reference files automatically. See the [Kaggle instructions](notebooks/README.md), [runtime map](PROJECT_STATUS.md), and [data and provenance](paper/REFERENCE_DATA.md).

## Verified state

| Run | Result |
|---|---|
| Latest Kaggle baseline | Source `762cc2e43822642db08df0ff5bc2f31340f65022` verified. Five files fetched, 112 tests passed, and all three scenarios reached 80 s. The run took 519.0 s and exported a 1,140,637-byte ZIP. The supplied log establishes export success. |
| Earlier correction experiments on Kaggle | Both completed. They show how pressure and flow respond to engineering changes in resistance. |
| Speed replay with the VentrAssist bench head, local | Both HF scenarios reached 80 s. Rest last-cycle aortic pressure was 94.10 mmHg with pump flow 3.68 L/min. Exercise systemic flow still increased by 1.02 L/min, and pump flow hit the 6.0 L/min cap. |

The latest Kaggle run used the default closed-loop baseline. Speed replay and the bench-head fit are optional diagnostics. Baseline execution and packaging are verified. Quantitative reproduction remains open, especially for Rest aortic pressure and Exercise systemic flow.

## Continue here

1. Preserve the published protocol, including the 50% Exercise reduction in arterial resistance. Use the baseline as the regression comparison.
2. Seek the original Simulink model, parameter and initial-state files, and synchronized pressure, flow, rotor speed, motor current and PWM. Publicly located evidence includes a VentrAssist head fit and canine flow envelopes. The latter lack the aligned signals needed to identify the article's estimator.
3. With usable source data, constrain the cannula and motor against physical measurements before fitting the controller. Compare pressure, speed and pump/systemic flow on the published figure windows and report Table 4 separately because its pressure statistics are unspecified.

**New-chat starting point:** Continue the MBS project on `main` from this file. Preserve `notebooks/MBS_PAPER_SIMULATION.ipynb` as the single Kaggle notebook. The baseline is confirmed on Kaggle. Use the [reference data audit](paper/REFERENCE_DATA.md) to identify a source-backed change that addresses Rest pressure and Exercise flow without changing the published schedule.

[Detailed history, test measurements and experiments](https://github.com/MehdiGhouryani/MBS/blob/a0a351def1f041076fa16cf5226d9de044e1ed6a/NEXT_STEPS.md)

# Project status

The current software runs the coupled model and controller in diagnostic tests. The three complete 60–70 s protocol transitions are the next implementation milestone. Start with the [single notebook](notebooks/MBS_PAPER_SIMULATION.ipynb), the [paper-to-code map](paper/REFERENCE.md) and the [implementation queue](NEXT_STEPS.md).

## Runtime map

| Stage | Entry point | Current coverage |
|---|---|---|
| CVS baseline and protocols | `target_baselines.load_target_table3_baseline`, `scenarios.scenario_protocol` | Table 3 elastances and arterial resistance reach the archived CVS kernel. Total volume is exposed by the schedule. |
| Initial conditions | `periodic_coupled.solve_periodic_coupled_state` | Full 16-state Rest and Exercise periodic software fixtures converge with synthetic actuator settings. Constant Speed still needs its own HF operating point. |
| Pump, motor and integration | `coupled.integrate_coupled` | Ten volumes, three valve flows, pump flow, rotor speed and motor current. Handles active-set events and records volume transfer and partial failures. |
| Sampled feedback | `closed_loop.simulate_sampled_closed_loop` | The prior applied PWM feeds the two-stage ARX estimator. Fuzzy-PI updates PWM and the coupled solver advances with held voltage. The implementation also records actual pump flow for comparison. |
| Paper comparison | `config/target_paper_scenarios_v1_0_17.json` and `paper/evidence/` | Tables 3/4 and protocol schedules are recorded. Figure 5–7 comparisons still need full transition traces. |

## Inputs that affect the first complete run

- **Volume transfer.** The legacy kernel does not apply scheduled total volume directly. The proportional sink is an approximation and a previous synthetic Rest transition failed near 69.57 s. See the [volume audit](paper/INITIAL_STATE_AND_TOTAL_VOLUME_AUDIT.md).
- **Actuator and feedback.** The paper gives model forms but omits numeric pump coefficients and estimator matrices. Treat any initial motor, pump, PWM and estimator settings as provisional and record their provenance. Kalman correction is available as a standalone utility. See the [equation audit](paper/EQUATIONS_AND_PARAMETER_GAPS.md) and [estimator implementation](paper/ESTIMATOR_FUZZY_IMPLEMENTATION.md).
- **Comparison.** Follow §2.5 for protocol timing and commanded changes. Preserve the article’s ambiguities around fixed speed/flow, reference flow and pressure statistics. See [scenario evidence](paper/SCENARIO_EVIDENCE.md).

The [reports index](reports/README.md), [artifact manifest](artifacts/V1_0_21_ARTIFACT_MANIFEST.json) and [previous research status](https://github.com/MehdiGhouryani/MBS/blob/5c06e9675b5cae02afdbdcbca2ceb5f7bb73cc67/PROJECT_STATUS.md) retain the historical audits and validation records.

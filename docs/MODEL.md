# Model and assumptions

The [Kaggle run](../results/2026-12-15/) uses the shared aortic resistance profile. Its motor observer estimates flow from simulated rotor speed, current and applied voltage after initialization. Hydraulic torque is approximated from [VentrAssist bench measurements](../paper/REFERENCE_DATA.md). The PWM-only ARX predictor remains available in the baseline configuration.

The effective aortic resistance of 1.010 mmHg·s/mL is an engineering estimate based on digitized pressures and flows at 68–70 s and simulated venous pressure. Both HF scenarios use it throughout the run. The separate systemic arterial resistance follows the scheduled change from 1.11 to 0.555 mmHg·s/mL in Exercise. See the [experiment record](../reports/EXPERIMENTS_2026-12-15.md) for the calculation.

## Runtime map

| Stage | Entry point | Current coverage |
|---|---|---|
| CVS baseline and protocols | `target_baselines.load_target_table3_baseline`, `scenarios.scenario_protocol` | Table 3 elastances and arterial resistance reach the archived CVS kernel. Total volume is exposed by the schedule. |
| Initial conditions | `periodic_coupled.solve_periodic_coupled_state` | Full 16-state Rest and Exercise periodic software fixtures converge with synthetic actuator settings. The approximate runner solves all three starting states at declared HF operating points. |
| Pump, motor and integration | `coupled.integrate_coupled` | Ten volumes, three valve flows, pump flow, rotor speed and motor current. Handles active-set events and records volume transfer and partial failures. |
| Sampled feedback | `closed_loop.simulate_sampled_closed_loop` | The selected observer uses the previous interval’s motor measurements. Fuzzy-PI updates PWM and the coupled solver advances with held voltage. The implementation also records actual pump flow for comparison. |
| Paper comparison | `config/target_paper_scenarios_v1_0_17.json` and `paper/evidence/` | Tables 3/4 and protocol schedules are recorded. The approximate runner exports full transition traces and reports pre/post trends. |

## Sources and modeling choices

- **Volume transfer.** The legacy kernel does not apply scheduled total volume directly. The proportional sink is an approximation and a previous synthetic Rest transition failed near 69.57 s. See the [volume audit](../paper/INITIAL_STATE_AND_TOTAL_VOLUME_AUDIT.md).
- **Actuator and feedback.** The paper gives model forms but omits numeric pump coefficients and estimator matrices. Treat any initial motor, pump, PWM and estimator settings as provisional and record their provenance. Kalman correction is available as a standalone utility. See the [equation audit](../paper/EQUATIONS_AND_PARAMETER_GAPS.md) and [estimator implementation](../paper/ESTIMATOR_FUZZY_IMPLEMENTATION.md).
- **Comparison.** Follow §2.5 for protocol timing and commanded changes. Preserve the article’s ambiguities around fixed speed/flow, reference flow and pressure statistics. See [scenario evidence](../paper/SCENARIO_EVIDENCE.md).

The [reports index](../reports/README.md), [artifact manifest](../artifacts/V1_0_21_ARTIFACT_MANIFEST.json) and [previous research status](https://github.com/MehdiGhouryani/MBS/blob/5c06e9675b5cae02afdbdcbca2ceb5f7bb73cc67/PROJECT_STATUS.md) retain the historical audits and validation records.

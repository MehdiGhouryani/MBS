# Target paper

Bakouri et al. (2022), *In Silico Evaluation of a Physiological Controller for a Rotary Blood Pump Based on a Sensorless Estimator*, Applied Sciences 12(22), 11537. [Publisher and full text](https://doi.org/10.3390/app122211537)

## Reading map

| Article section | What it specifies | Where to work |
|---|---|---|
| §2.1, Figure 1 and equations 1–4 | CVS topology, motor winding, rotor torque, pump head and elastance | [Model boundaries](COUPLED_MODEL_BOUNDARIES.md) and [equation audit](EQUATIONS_AND_PARAMETER_GAPS.md) |
| §2.2 and equation 5 | Two ARX stages and flow observer structure | [Estimator implementation](ESTIMATOR_FUZZY_IMPLEMENTATION.md) |
| §2.3, Figures 2–3 and Tables 1–2 | Feedback error, fuzzy rule base and incremental PWM | [Fuzzy membership evidence](FIGURE3_MEMBERSHIP_DIGITIZATION.md) and [PWM audit](PWM_SATURATION_AND_ESTIMATOR_SIGNAL_AUDIT.md) |
| §§2.4–2.5, Figure 4 and Table 3 | Reference-flow equation, HF baseline and protocol changes | [Scenario evidence](SCENARIO_EVIDENCE.md) and [runtime crosswalk](TABLE3_RUNTIME_PARAMETER_CROSSWALK.md) |
| §3, Figures 5–7 and Table 4 | LV pressure–volume loops, flow, speed, pressures and estimator comparisons | [Digitization protocol](FIGURE_DIGITIZATION_PROTOCOL.md) and [Table 4 targets](../config/target_paper_scenarios_v1_0_17.json) |

Use §2.5 as the protocol specification. All three transitions start from HF and change inputs during 60–70 s. Use Figure 5 for the Constant Speed pressure–volume comparison, Figures 6–7 for Rest and Exercise trends, and Table 4 as a comparison with an unspecified pressure statistic. The Healthy table row is a separate reference. Record any implementation assumptions alongside their units and source.

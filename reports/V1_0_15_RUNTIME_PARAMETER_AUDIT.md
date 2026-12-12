# V1.0.15 Runtime Parameter and Scenario-Baseline Audit

Date: 2026-12-12

## Scope

This note records a direct source-level inspection of the selected compressed CVS kernel:

- Archive: legacy/MBS_TARGET_PLANT_V1_0_15.py.gz
- Decompressed source size: 58,352 bytes
- Expected SHA-256: 1ce938e851034e12d08427e36c3c1c4b3fa89de41e5e73ae5fa89f9d245c90b3
- Loader: src/mbs/legacy_plant.py

The compressed source was decompressed for inspection. This is a code audit, not a new numerical simulation.

## 1. Runtime status of V_total

The source defines:

- PARAMETERS["V_total_hf_ml"] = 5800 mL, labelled TARGET_REPORTED / EXACT_TARGET_TABLE_3.
- scenario_protocol() returns a V_total_ml field.
- scenario_total_volume_rate_ml_s() returns a separate external volume rate.
- distribute_total_volume_source_sink() distributes that rate proportionally over the ten storage states.

However, V_total_ml is not consumed by the runtime CVS equations:

1. TargetPlant10Storage2Algebraic.__init__() accepts cardiac, resistance and vascular parameter maps; it has no V_total argument or total-volume constraint.
2. pressure_state() reads scenario Ees_lv, Ees_rv, period_s and R_sa. It does not read V_total_ml.
3. volume_rhs() computes the ten internal circulation balances. It has no V_total constraint or V_total-dependent allocation.
4. The coupled RHS applies total_volume_rate_ml_s as a proportional derivative adjustment:
   
       dV_i += (V_i / sum_j(V_j)) * dV_total

5. No V_total state or explicit total-volume constraint is part of the 16-state coupled model.

Therefore, the scenario's V_total_ml value is currently schedule metadata, while the actual change in the summed storage states is driven by the separately supplied external sink.

This distinction is important: the current implementation can make the sum of the ten storage states change by the requested amount, but it does not implement a source-verified V_total parameterization of the CVS pressure-volume model.

## 2. Exact scenario schedule in V1.0.15

The source's scenario_protocol() uses the HF baseline:

- V_total = 5800 mL
- Ees_lv = 0.71 mmHg/mL
- Ees_rv = 0.53 mmHg/mL
- R_sa = 1.11 mmHg·s/mL

The schedules are:

| Scenario | At 60 s | At 70 s |
|---|---|---|
| Constant speed | V_total 5800 mL; controller disabled | V_total 5500 mL; controller disabled |
| HF/Rest | V_total 5800 mL; reference mean 4.5 L/min | V_total 2900 mL; reference mean 2.0 L/min |
| HF/Exercise | HF baseline Ees and R_sa; reference mean 2.5 L/min | Ees_lv 0.852; Ees_rv 0.636; R_sa 0.555; reference mean 3.0 L/min |

The separate volume-rate function returns:

- Constant speed: -30 mL/s from 60 to 70 s.
- HF/Rest: -290 mL/s from 60 to 70 s.
- HF/Exercise: 0 mL/s.

The HF/Rest rate exactly integrates to -2900 mL over 10 s; the constant-speed rate integrates to -300 mL. These arithmetic identities do not validate the compartment allocation mechanism.

## 3. Target-paper baseline interpretation

Bakouri et al. (2022), Section 2.5, explicitly states that the HF condition in Table 3 is the baseline of the system and that Ees_lv, Ees_rv, R_sa and V_total are varied to generate the scenarios.

Consequently, the three transition protocols should be reconstructed from the HF baseline:

- Constant speed: HF baseline V_total 5800 -> 5500 mL; controller off.
- HF/Rest: HF baseline V_total 5800 -> 2900 mL; Qr reference mean 4.5 -> 2.0 L/min.
- HF/Exercise: HF baseline V_total 5800 mL; Ees_lv and Ees_rv +20%; R_sa -50%; Qr reference mean 2.5 -> 3.0 L/min.

The Healthy Table 3 values (V_total 5300 mL, Ees_lv 3.54, Ees_rv 1.75, R_sa 0.74) remain a separate healthy reference condition. They must not be silently substituted as the initial state for the paper's Constant Speed transition.

This also means the Healthy 5300 mL state in config/poincare_candidates_v1_0_19_smoke.json is a software smoke fixture, not a certified initial state for the target Constant Speed transition.

## 4. Lim et al. model-lineage evidence

Lim et al. (2012), Section "Computational aspects", describes changing the parameter representing total circulatory volume, V_total, to simulate exsanguination and volume loading.

The same paper reports that:

- H1-H4 and H6 shared V_total = 3400 mL in its greyhound study.
- H5 used reduced total-volume values, with a five-animal mean of 2954.5 mL.
- H7 used increased total-volume values, with a five-animal mean of 3890.5 mL.
- H5-H7 shared their other parameter values in the stated parameter grouping, while V_total differed.

This supports treating V_total as a model parameter in the Lim model lineage. It does not provide a target-human rule for distributing a time-varying 2022 volume reduction across the ten current storage states.

Lim et al. (2012) is based on five canine experiments. Its animal-specific fitted values must not be promoted to target-human defaults.

## 5. Initial-state consequences

The existing smoke candidate JSON has:

- Healthy candidate: total storage volume 5300 mL; pump flow 5.5 L/min.
- HF/Rest candidate: total storage volume 5800 mL; pump flow 2.0 L/min.
- No HF/Exercise candidate.

Neither candidate is certified as the pre-transition state for the corresponding target protocol.

In particular:

- The Healthy candidate is not the target Constant Speed HF-baseline state.
- The HF/Rest candidate at 2.0 L/min does not represent the paper's pre-transition reference mean of 4.5 L/min.
- The HF/Exercise initial state has not been generated.

The target article does not publish state-wise initial compartment volumes. Therefore these states must be computed under a documented parameterization and validated by a cycle-return residual, state positivity, mass balance, waveform checks and stability assessment.

## 6. Required implementation decisions

Do not change the ODE to make V_total_ml appear active by simply rescaling all ten states or all V0 parameters. Neither operation is specified by the target paper.

Before implementing the source-grounded transition path:

1. Recover the exact V_total and compartment initialization convention from the CVS model lineage or the original Simulink implementation.
2. Keep the current proportional sink as a labelled engineering comparison, not as a validated physiological interpretation.
3. Decide whether the paper's time-varying V_total is represented as a changing parameter with state reinitialization/redistribution, a continuous external withdrawal process, or another source-supported formulation.
4. Preserve continuous state evolution through 60–70 s once the correct transition mechanism is established.
5. Validate total-volume accounting separately from internal circulation mass conservation.

## 7. Source links

- Target paper: Bakouri et al. (2022), Applied Sciences 12(22), 11537, https://doi.org/10.3390/app122211537
- Lim et al. (2012), Artificial Organs 36(5), E110-E124, https://doi.org/10.1111/j.1525-1594.2012.01449.x
- Lim et al. (2012) accessible full text: https://www.asiancardiac.org/journal/journal7.pdf
- Lim et al. (2010), IEEE Transactions on Biomedical Engineering 57(2), 254-266, https://doi.org/10.1109/TBME.2009.2031629

## Conclusion

The current implementation contains the correct HF scenario schedule endpoints, but the V_total parameter is not wired into the CVS runtime equations. The coupled model changes the total storage volume only through an explicit proportional external sink.

The target transition baselines are HF-based for all three protocols. The current 5300 mL Healthy fixture must remain a smoke/reference state, not be used as the Constant Speed transition initial state.

No new physiological accuracy claim is made by this audit.


## 8. Table 3 values: explicit runtime wiring status

The separate crosswalk is recorded in `paper/TABLE3_RUNTIME_PARAMETER_CROSSWALK.md`
and machine-readable form in `config/target_paper_scenarios_v1_0_17.json`.

- Table 3 `Ees_lv` is wired to the instance-owned `base_cardiac["lv"]["Ees"]`.
- Table 3 `Ees_rv` is wired to `base_cardiac["rv"]["Ees"]`.
- Table 3 `R_sa` is wired to `base_resistances["R_sa"]`.
- Table 3 `V_total` is not a runtime CVS constraint; it remains schedule metadata and is not read by `pressure_state()` or `volume_rhs()`.

The new `load_target_table3_baseline(case)` factory builds isolated Healthy and
HF plant instances with exact target Ees/Rsa values. It deliberately leaves
V_total as metadata and does not modify compartment volumes or V0 values.
Automated tests validate both Table 3 rows and verify that the selected Ees/Rsa
values change the computed runtime pressures. These tests are parameter-wiring
checks, not physiological validation.

The target article's Data Availability Statement is “Not applicable”; the
publisher page does not provide a Simulink project or supplementary model file.
The recovered V1.0.21 Core archive also contains no .m/.slx/.mdl source.

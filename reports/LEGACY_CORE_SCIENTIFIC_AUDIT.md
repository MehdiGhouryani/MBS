# Legacy V1.0.17–V1.0.21 scientific audit

Source: recovered MBS V1.0.21 Core archive, including its versioned reports and scripts. All numbers below are copied from the archived reports; this note does not claim that every archived simulation was freshly rerun.

## V1.0.17 — 60-second fixed-flow diagnostics

The three-scenario diagnostic did not close the pump/motor loop. Pump flow Qp was prescribed as a constant:
- Healthy: 5.5 L/min.
- HF/Rest: 2.0 L/min.
- HF/Exercise: 2.8 L/min.

Initial compartment volumes were scaled engineering fixtures. The HF/Rest and HF/Exercise 60-second runs completed. The Healthy 60-second run was not completed in V1.0.17 because the scaled fixture produced very high LV systolic pressure and low minimum compartment volume.

These are CVS fixed-flow screens, not dynamic pump-controller simulations.

## V1.0.18 — 60-second long-run warning

The V1.0.18 audit reports a Healthy 60-second run using prescribed Qp=5.5 L/min:
- Minimum storage volume: 11.18 mL.
- Mean P_ao: 101.41 mmHg, with an almost flat min/max range (101.407–101.408 mmHg).
- Mean P_lv: 119.56 mmHg, but peak P_lv reaches 420.01 mmHg.
- Mean P_la: 23.04 mmHg.
- Mass-balance error: 5.03e-5 mL.

The archived HF/Rest result (prescribed Qp=2.0) reports mean P_la=26.61, P_ao=57.48, P_lv=45.66 mmHg and Qs=1.90 L/min. The HF/Exercise result (prescribed Qp=2.8) reports mean P_la=26.56, P_ao=52.02, P_lv=49.59 mmHg and Qs=2.71 L/min.

The V1.0.18 report itself retains warnings for the Healthy LV peak and flat aortic waveform. Table 4's pressure statistic convention is unresolved, so these cycle means cannot be treated as definitive residuals against the paper's scalar entries. They do show that the engineering fixtures and fixed-flow model do not yet provide a validated waveform match.

## V1.0.19 — archived evidence audit, not a rerun

V1.0.19's long-run evidence audit passes 15/15 integrity checks. Its own warning says the archived 60-second results are checked for completeness and provenance; this audit does not rerun them and does not certify physiological validity.

## V1.0.20 — parameter identifiability screen

The V1.0.20 report performed 84 finite-difference runs over 14 candidate parameters.

| Feature set | Jacobian rank | Condition number | Interpretation |
|---|---:|---:|---|
| Table 4 cycle means (9 features) | 9/14 | 79,379 | At least 5 unresolved parameter directions |
| Table 4 cycle peaks (9 features) | 9/14 | 482,796,828 | At least 5 unresolved directions; very ill-conditioned |
| Expanded 39-feature set | 14/14 | 258,416,531 | Formal full rank, but practically ill-conditioned |

The R_pa and R_pu sensitivity columns are almost perfectly collinear (correlation 0.9999999999995435; maximum absolute difference 2.15e-9), because the current outputs do not observe the intermediate P_pc pressure. The report therefore recommends fixing their sum and retaining the split as a documented prior unless P_pc/internal-flow data become available.

Method limits recorded by the original audit:
- Finite differences hold the baseline model-derived Poincare state fixed.
- Perturbed periodic orbits are not reconverged.
- Several shared vascular parameters remain priors, mappings, equal-split assumptions or inferred proxies.
- Qp remains prescribed; pump/motor/cannula dynamics and suction feedback are not coupled.

## V1.0.21 — evidence and objective readiness

The V1.0.21 objective register contains 34 evidence anchors and 8 source conflicts. It explicitly records:
- Raw waveform data are not available in the target article's data-availability statement.
- Table 4 does not define whether its pressure scalars are means, peaks, end-systolic or end-diastolic values.
- Automatic calibration is BLOCKED_FOR_AUTOMATIC_FIT.
- Pump coefficients and estimator matrices are not invented.
- The current plant has no rotor-speed signal or estimator output in the legacy CVS-only model.

The package QA passes 199/199 checks with status PASS_WITH_PHYSIOLOGY_WARNINGS. Its own Kaggle note says the self-contained quick QA runs an 8-second three-scenario screen, checks stored Poincare/long-run/sensitivity reports and validates the evidence contract; it does not rerun all 84 finite-difference integrations or the three 60-second integrations.

## Implications for the current MBS repository

1. The original V1.0.21 package is valuable for provenance, topology, evidence management and archived CVS analysis. It is not a completed end-to-end pump/motor/Fuzzy-PI simulation.
2. The current repository's 16-state pump/motor extension addresses a missing architectural layer, but its synthetic coefficients and unvalidated transition initial states cannot be used to claim reproduction.
3. A scalar optimizer cannot recover 14 shared parameters from the current Table 4 pressure summaries. The statistic convention, missing waveforms and rank/conditioning limitations must be addressed first.
4. The highest-value next evidence is calibrated Figure 6/7 pressure and flow traces with uncertainty, a documented Table 4 statistic definition, target motor/pump coefficients, and valid pre-transition periodic states.
5. R_pa/R_pu should not be independently fitted from the current outputs. Keep their sum fixed unless an independent P_pc or internal-flow observation is acquired.

## Completion gate

Do not enable automatic fitting until:
- Table 4 statistic definitions are resolved;
- waveform observations and uncertainty bands are digitized;
- each perturbed parameter candidate has a reconverged periodic initial state;
- pump/motor/cannula dynamics and estimator/controller signals are integrated;
- the reduced parameter vector is practically identifiable across multiple scenarios.

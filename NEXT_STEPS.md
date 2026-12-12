# Next steps

## Batch 0 — Source and repository integrity
- [x] Recover the V1.0.21 portable artifact from the earlier project workspace.
- [x] Verify all 10 portable-manifest payloads by SHA-256.
- [x] Re-run the complete 90-file Core package QA (199/199).
- [x] Recover the original embedded Core ZIP, verify its archive SHA-256 and all 90 manifest entries, and record the integrity audit (reports/MBS_V1_0_21_CORE_RECOVERY_AUDIT.md).
- [x] Freshly execute the original self-contained Notebook locally.
- [x] Create and CI-validate the pinned GitHub reproduction runner Notebook.
- [x] Design and commit the end-to-end Kaggle research Notebook with reproducibility bootstrap, source/evidence QA, Table 3/4, scenario and initial-state audits, V_total sensitivity, open-/closed-loop smoke tests, 16-state periodic smoke, plots and results export.
- [x] Extend the compact runner to execute the full 16-state HF/Rest and HF/Exercise smoke script and archive JSON diagnostics; align its verified source pin with the main Notebook at e5529def7ef95af65eb409458bf616824fcc78d1.
- [ ] (Deferred archival task; not a blocker for the modular Notebook) Migrate the original 90-file Core source package and its self-contained V1.0.21 Notebook into this GitHub repository in a traceable, size-conscious layout.
- [x] Execute the 32-cell end-to-end Notebook in GitHub Actions (run 49007583903); 104 unit tests, evidence validation, diagnostics and result-bundle upload passed. This does not replace a real Kaggle run.
- [ ] Execute the new end-to-end research Notebook in a real Kaggle runtime and archive the resulting run manifest/ZIP; GitHub Actions execution is not a Kaggle-hosted execution receipt.

- [x] Verify the user-supplied self-contained V1.0.21 Notebook: embedded 90-file Core manifest 90/90, payload SHA-256 valid, and local package QA 199/199 (reports/V1_0_21_UPLOADED_NOTEBOOK_VERIFICATION.md).

## Batch 1 — Coupled integration and numerical diagnostics
- [x] Implement the 16-state CVS–motor–pump interface.
- [x] Add valve and pump-flow active-set handling.
- [x] Add scenario and total-volume schedules.
- [x] Add structured failure diagnostics and configurable maximum solver step.
- [x] Reproduce and regression-test the synthetic HF/Rest right-atrial domain failure.
- [x] Complete source-grounded audit of V_total and pre-transition initial-state gaps (paper/INITIAL_STATE_AND_TOTAL_VOLUME_AUDIT.md).
- [x] Inspect the selected V1.0.15 kernel directly: confirm V_total_ml is schedule metadata, not consumed by pressure_state()/volume_rhs(); document the proportional external sink as the only current runtime volume-change mechanism (reports/V1_0_15_RUNTIME_PARAMETER_AUDIT.md).
- [x] Verify from target paper Section 2.5 that HF (V_total=5800 mL) is the baseline for all three transition protocols; Healthy (5300 mL) is a separate Table 3 reference, not the Constant Speed transition initial state.
- [x] Audit Lim et al. (2010/2012) V_total/V0 lineage: V_total is a model-level parameter, V0 terms are confounded with V_total during fitting, and H5–H7 vary V_total while holding other parameters (including V0,sv) fixed. See paper/INITIAL_STATE_AND_TOTAL_VOLUME_AUDIT.md.
- [ ] Recover the exact target 2022 Simulink mapping from the time-varying V_total parameter to the ten compartment states during 60–70 s. The recovered V1.0.21 Core contains no .m/.slx/.mdl source; locate the authors' original Simulink model, supplementary code or detailed parameter-transfer description.
- [x] Map all four target-paper Table 3 values to selected legacy CVS runtime paths and record which values are wired versus metadata-only (paper/TABLE3_RUNTIME_PARAMETER_CROSSWALK.md).
- [x] Add an isolated Table 3 baseline factory for Healthy and HF that applies exact Ees_lv, Ees_rv and R_sa values without modifying global parameters or inventing a V_total allocation (src/mbs/target_baselines.py; tests/test_real_cvs_kernel.py).
- [x] Add a signed external-volume transfer ledger to the coupled integrator and sampled closed loop; expose extended mass balance without changing the public 16/17-state model contract.
- [x] Add exact integration breakpoints for discontinuous volume-rate schedules and test piecewise source/sink conservation.
- [x] Preserve the last valid sampled closed-loop state and external ledger when a later active-set segment fails.
- [x] Add a reproducible static V_total allocation sensitivity screen for proportional-all-storage, venous-only and vascular-only hypothetical profiles; all conserve the target total and preserve positive volumes but produce negative pressure nodes under fixed pressure-volume parameters (scripts/audit_vtotal_allocation_sensitivity.py; reports/V1_0_21_VTOTAL_ALLOCATION_SENSITIVITY.md).
- [ ] Replace the proportional external sink as the scientific default only after the target V_total parameter mapping is source-verified; retain it as a labelled diagnostic comparison.
- [x] Re-run the V1.0.21 Poincare fixed-point computation for Healthy, HF/Rest and HF/Exercise; all three converged and reproduced the archived candidate volumes within 8.50e-6 mL (reports/V1_0_21_FRESH_REEXECUTION_AUDIT.md). This is a prescribed-flow numerical fixed point, not a physiological initial state or a stability proof.
- [x] Execute the reviewed V1.0.21 pre-transition Notebook extension locally; reproduce HF/Rest (5800 mL, prescribed-flow proxy 4.5 L/min; 39 cycles) and corrected HF/Exercise (5800 mL, HF baseline, prescribed-flow proxy 2.5 L/min; 72 cycles). Correct the HF/Exercise state to use the HF baseline parameterization, not post-transition exercise Ees/Rsa. See config/transition_initial_state_candidates_v1_0_21.json and reports/V1_0_21_HF_PRETRANSITION_POINCARE_CANDIDATES.md.
- [x] Implement a reusable full 16-state coupled Poincare initializer with separate residuals for CVS volumes, valve flows, dynamic Qp, rotor speed and motor current; enforce expected initial V_total and both per-cycle and cumulative mass balance (src/mbs/periodic_coupled.py).
- [x] Validate the 16-state solver contract and run real-CVS HF/Rest and HF/Exercise integration smoke tests with explicitly synthetic motor/pump coefficients; latest full CI run 49005609955 passes (104/104 tests, static V_total screen, both coupled scenarios, notebook validation and archived diagnostics). This is software coupling evidence only, not physiological validation (reports/V1_0_21_FULL_COUPLED_POINCARE_SOLVER.md).
- [x] Regression-test that HF/Rest and HF/Exercise both begin from the HF baseline before t=60 s, and that exercise Ees/Rsa changes occur only during the 60–70 s ramp (tests/test_scenarios.py).
- [x] Verify both saved pre-transition candidate records match the HF baseline scenario parameters and Qr-mean operating-point proxies (tests/test_periodic_coupled_real_cvs.py).
- [x] Execute the reproducible full 16-state HF/Rest and HF/Exercise smoke runner in CI; both converge inside the 2.5–6.0 L/min configured flow interval and the two coupled smoke JSONs plus the static V_total sensitivity JSON are uploaded as a 90-day artifact (run 49005609955, artifact 16629624847).
- [ ] Generate source-calibrated full 16-state HF/Rest and HF/Exercise periodic states. The current real-CVS smoke tests use synthetic actuator coefficients and do not establish physiological accuracy.
- [ ] Solve a separate Constant Speed HF-baseline coupled state with controller disabled and a source-grounded fixed rotor-speed operating point. Do not reuse the Healthy 5300 mL Table 3 reference.
- [ ] Resolve the signed motor back-EMF/voltage polarity difference between the target 2022 equation and the related 2018 VentrAssist reference before using the related electrical profile in the coupled model.
- [ ] Replace synthetic motor/pump coefficients with traceable target values before interpreting long-run physiology; the target article publishes equation forms but not numerical coefficients. Use the related 2018 VentrAssist operating points only as plausibility envelopes, not as direct target calibration (paper/VENTRASSIST_PARAMETER_PROVENANCE_AUDIT.md).
- [ ] Test full coupled solver convergence and state positivity under source-backed/identified parameter sets.
- [ ] Compare the existing proportional-sink approximation with the source-grounded V_total parameterization and quantify differences in compartment volumes and hemodynamics.
- [ ] Identify a defensible human V_th and dynamic suction coefficients before enabling the optional related-source suction state in target-paper scenarios.

## Batch 2 — Estimator and controller
- [x] Read the directly cited 2015 predecessor and verify PWM→PIω→Qest ARX structure and alpha>beta reference condition
- [x] Implement the two-stage ARX/RLS architecture and state-space coefficient mapping.
- [x] Implement standalone fixed-gain and discrete Kalman utilities.
- [ ] Recover the actual ARX coefficients, forgetting factor, sample interval and measurement definition.
- [ ] Resolve the continuous/discrete Riccati mismatch in the predecessor thesis.
- [ ] Wire the supported observer/Kalman structure into the sampled loop only after measurement and noise models are identified.
- [ ] Recover the exact MATLAB FIS membership vertices and test sensitivity to digitization uncertainty.
- [ ] Resolve whether Kp/Ki scale the FIS inputs, the FIS output, or a separate PI term; current input-scaling implementation is provisional.
- [ ] Establish the PWM-to-terminal-voltage map, duty bounds and actuator saturation/anti-windup policy.
- [x] Add optional FIS input clipping and a real-CVS sampled closed-loop smoke test using explicitly synthetic fixtures.
- [x] Propagate external-volume transfer and extended mass balance through sampled closed-loop traces; test last-valid-state preservation on a post-event integration failure.
- [x] Integrate the Lim et al. (2010) first-order suction-resistance state as an opt-in 17th state for open-loop and sampled closed-loop execution; keep the 16-state target default unchanged.

## Batch 3 — Paper scenarios and comparisons
- [x] Re-run all three Table 3/Table 4 prescribed-flow reference benchmarks for 60 seconds; all returned SUCCESS with mass-balance errors below 5.1e-5 mL (reports/V1_0_21_FRESH_REEXECUTION_AUDIT.md). These are not the 60–70 s paper transitions.
- [ ] Reproduce the actual 60–70 s Constant Speed, HF/Rest and HF/Exercise transitions from transition-specific HF-baseline initial states; keep the Healthy 5300 mL Table 3 condition as a separate reference comparison.
- [ ] Resolve the paper's 2.5 vs 2.0 L/min lower-flow conflict and the exercise reference-flow text inconsistency.
- [ ] Digitize Figures 5–7 with traceable source images and uncertainty.
- [ ] Reassess the reduced parameter vector using the V1.0.20 identifiability findings; keep R_pa/R_pu split fixed unless P_pc/internal-flow data are available.
- [ ] Re-converge periodic initial states for each parameter perturbation before any automatic fit.
- [ ] Compare pressure, flow, rotor speed, stroke volume and LV pressure-volume loops quantitatively.
- [ ] Report estimator MAE, regression slope and R² using the paper's stated definitions.

## Batch 4 — Final delivery
- [x] Produce the first integrated end-to-end Kaggle Notebook and retain the compact CI runner plus original V1.0.21 baseline as separate artifacts.
- [x] Execute the complete end-to-end Notebook in GitHub Actions and archive the result ZIP (run 49007583903; artifact 16631196173).
- [ ] Complete a real Kaggle execution and review the generated plots, diagnostics and ZIP before calling the Notebook release-ready.
- [ ] Run end-to-end validation and archive logs, metrics and plots.
- [ ] Deliver the final Notebook and a concise scientific validation report.

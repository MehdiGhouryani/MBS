# MBS project status

Last updated: 2026-12-12

## GitHub and artifact provenance

- The V1.0.21 portable artifact was recovered from the earlier project conversation workspace; no new upload was needed.
- Original portable package: 10/10 manifest payloads verified by SHA-256; 90 Core source files; archived package QA 199/199 PASS.
- The original four-cell self-contained Notebook was freshly executed locally without an external dataset. Kaggle-hosted execution is not independently verified.
- The original V1.0.21 Core ZIP was recovered from the self-contained Notebook, hash-verified (archive SHA-256 c6d9d2586953979e65c0af535e3442dd60b8b7c94995a2503c179e9b85b1ca0f), and re-extracted with all 90 manifest entries verified. The archive remains embedded in the Notebook and is not yet a separate GitHub release asset. The recovered Core contains no original MATLAB .m or Simulink .slx/.mdl source. See reports/MBS_V1_0_21_CORE_RECOVERY_AUDIT.md. The selected V1.0.15 CVS kernel is committed in compressed SHA-verified form under legacy/.
- A maintained GitHub runner is committed at notebooks/MBS_GITHUB_REPRODUCTION_RUNNER.ipynb. It pins code commit cf92cdd852c1231ed7dcac76c32e13c7070d0cea and includes the full 16-state HF pre-transition smoke-run cell using explicitly synthetic actuator fixtures. It runs evidence validation, tests, Core checks, open-loop/sampled-loop diagnostics and archives the coupled smoke JSON outputs. Kaggle Internet is needed for the initial clone.
- The end-to-end Kaggle research notebook is committed at notebooks/MBS_END_TO_END_KAGGLE_NOTEBOOK.ipynb (32 cells; 16 Python cells). It pins source commit e5529def7ef95af65eb409458bf616824fcc78d1 and orchestrates environment/source integrity, evidence checks, unit tests, Table 3 and Table 4 references, scenario schedules, initial-state provenance, V_total sensitivity, short open-loop and sampled closed-loop smoke tests, full 16-state periodic software smoke tests, plots and a ZIP results bundle. Kaggle execution itself is still pending; CI validates notebook structure and Python syntax, and the end-to-end notebook is now executed in a clean Python 3.11 runner; its result ZIP is retained as a 90-day artifact. Kaggle-hosted execution remains a separate pending verification.
- The repository's modular implementation is the active reconstruction; it is not a byte-for-byte mirror of the original 90-file Core archive.

Artifact hashes and exact source-file status: artifacts/V1_0_21_ARTIFACT_MANIFEST.json.
Full source and transition audit: reports/FULL_SOURCE_REEXECUTION_AND_TRANSITION_AUDIT.md.
Legacy Core scientific audit: reports/LEGACY_CORE_SCIENTIFIC_AUDIT.md.
Initial-state and total-volume source audit: paper/INITIAL_STATE_AND_TOTAL_VOLUME_AUDIT.md.
V1.0.15 runtime V_total and scenario-baseline audit: reports/V1_0_15_RUNTIME_PARAMETER_AUDIT.md.
Full 16-state coupled Poincare initializer and smoke-test report: reports/V1_0_21_FULL_COUPLED_POINCARE_SOLVER.md.
VentrAssist motor/pump parameter provenance audit: paper/VENTRASSIST_PARAMETER_PROVENANCE_AUDIT.md.
Table 3 parameter-to-runtime crosswalk: paper/TABLE3_RUNTIME_PARAMETER_CROSSWALK.md.
Original Core recovery and integrity audit: reports/MBS_V1_0_21_CORE_RECOVERY_AUDIT.md.

Fresh V1.0.21 re-execution audit: reports/V1_0_21_FRESH_REEXECUTION_AUDIT.md. The original Core QA was re-run (199/199); all three Poincare reference candidates were freshly recomputed; all three Table 3/Table 4 prescribed-flow 60-second reference benchmarks returned SUCCESS. New HF/Rest and HF/Exercise CVS-only pre-transition Poincare candidates are stored at prescribed-flow proxies 4.5 and 2.5 L/min respectively (config/transition_initial_state_candidates_v1_0_21.json). A source review found and corrected the first HF/Exercise candidate, which had mistakenly used post-transition exercise Ees/Rsa values; the corrected state uses HF baseline Ees_lv=0.71, Ees_rv=0.53 and R_sa=1.11 and converged in 72 cycles. These remain CVS-only proxies, not full coupled-system states or the 60–70 s transition runs.

## Latest validated code and CI

- Validated implementation commit: 3f43113982001c56eb70264a28d47c777132d9d1; solver implementation: d52e567eb8f7dad3df3128db80e079503f01f4b0.
- GitHub Actions run: 49005609955 — 104/104 unit tests PASS; static V_total allocation screen PASS; both HF/Rest and HF/Exercise full 16-state smoke runs CONVERGED within 2.5–6.0 L/min; notebook compilation and Core package checks PASS; three JSON diagnostics uploaded as 90-day artifact 16629624847.
- The optional Lim et al. (2010) dynamic suction extension passes open-loop and sampled closed-loop smoke tests; the 16-state default remains unchanged.
- Evidence validator: 34 anchors PASS; 8 source conflicts remain explicitly registered.
- GitHub runner Notebook: nbformat 4, six Python code cells; it pins repository code commit cf92cdd852c1231ed7dcac76c32e13c7070d0cea and runs the corrected HF-baseline coupled smoke scenarios.

The HF/Exercise baseline is explicitly regression-tested to remain identical to the HF baseline until the 60–70 s exercise ramp. A further integration test verifies that both machine-readable pre-transition candidates match the HF baseline schedule and their documented Qr-mean proxies. CI now archives the two coupled smoke diagnostics and the static V_total allocation-sensitivity JSON for 90 days.

These are software, packaging and provenance checks; they do not establish physiological accuracy.

## Implemented

- End-to-end Kaggle research notebook with pinned-source bootstrap, full software QA/smoke workflow, provenance-aware result tables, diagnostics, plots, and result-bundle export. It explicitly blocks a source-calibrated 60–70 s transition until the missing scientific inputs are recovered.

- Selected original CVS kernel adapter and compressed V1.0.15 source.
- Table 3 baseline factory creates isolated Healthy/HF plants with exact target Ees_lv, Ees_rv and R_sa values; V_total remains explicitly metadata-only (src/mbs/target_baselines.py).
- Static V_total allocation sensitivity screen compares proportional-all-storage, venous-only and vascular-only stress tests without claiming any is the target mechanism (src/mbs/vtotal_sensitivity.py; scripts/audit_vtotal_allocation_sensitivity.py).
- 16-state CVS–motor–pump model, valve/pump active-set events and coupled ODE integration.
- Full 16-state one-cycle Poincare initializer in src/mbs/periodic_coupled.py; requires explicit actuator parameters, checks all five state groups, mass balance, volume positivity and pump limits, and does not renormalize states.
- Reproducible CI execution of the HF/Rest and HF/Exercise full 16-state software smoke scenarios, with 90-day archived per-scenario JSON diagnostics.
- Signed external-volume transfer ledger in integrate_coupled; piecewise rate breakpoints split integration exactly while preserving 16/17-state public dimensions.
- Sampled closed-loop traces carry cumulative external transfer and extended mass-balance error, expose a configurable maximum ODE step, and preserve the last valid state if a later active-set segment fails.
- Structured solver failure reporting, partial trajectories and configurable maximum step.
- Two-stage ARX/RLS estimator, live ARX-to-state-space mapping and 10-second block-averaging utility.
- Separate Kalman observer/filter utilities. The target Kalman correction is not yet integrated because Q/R/Kf and the online measurement definition are unpublished.
- Figure 3 Fuzzy-PI rule engine and provisional membership digitization.
- Sampled closed-loop runner with requested/applied PWM logging, optional PWM saturation and controller-state back-calculation.
- Optional FIS input clipping to membership plateau bounds. This is an engineering safeguard, not a target-paper setting.
- Optional 17-state extension integrating the Lim et al. (2010) first-order suction-resistance equation; explicit `DynamicSuctionParameters` are required and the target 2022 run does not enable it by default.
- Figure-axis calibration and pixel-uncertainty propagation.
- Related VentrAssist motor, cannula, suction and steady-flow reference models, kept separate from target-human defaults.
- Figure 4 image-derived default reference phase phi≈−pi/2; callers may override it.

## Source findings and unresolved interpretation

### Table 3 parameter runtime mapping

The four Table 3 values are now mapped explicitly. Ees_lv, Ees_rv and R_sa are wired into the selected CVS runtime and covered by factory/runtime tests. V_total is not consumed by pressure_state() or volume_rhs(); it remains schedule metadata while the current coupled implementation applies a separate proportional external sink. The new factory does not rescale compartment or unstressed volumes. See paper/TABLE3_RUNTIME_PARAMETER_CROSSWALK.md. The target article's Data Availability Statement is listed as Not applicable; no Simulink project or supplementary model file is supplied on the article page.

### V_total allocation sensitivity screen

A static 81-phase screen applied the HF/Rest 5800-to-2900 mL change to three hypothetical allocation patterns. All three preserve positive compartment volumes and exact total-volume accounting, but each produces one or more negative vascular/algebraic pressures with the existing fixed pressure-volume parameters. This demonstrates allocation sensitivity; it does not show that all possible allocations fail and is not an ODE transition. See reports/V1_0_21_VTOTAL_ALLOCATION_SENSITIVITY.md and the CI JSON artifact.

### Estimator lineage

The target paper's directly cited 2015 predecessor confirms the two-stage PWM → pump-speed pulsatility index PIω → estimated flow Qest ARX architecture and a time-varying state model. Numeric target ARX/RLS coefficients are not published.

A related 2019 Bakouri study uses a different PI-current/4SID estimator and full-state feedback controller. Its reference-signal convention differs from the 2015 examples. Neither is a substitute for the target 2022 estimator.

### Reference flow and Fuzzy-PI

- The target article's printed Qr amplitude produces a mathematical reference range below zero and, for exercise, above the stated pump-flow range.
- The 2015 predecessor examples use alpha>beta, while the 2019 follow-on prints delta>alpha and reports actual estimated flow within a positive safe range. This suggests different reference/demand conventions may exist; the target's exact clipping and signal semantics remain unresolved.
- Figure 4 suggests a quarter-cycle phase relation: Qr is at its mean when elastance peaks. The current default phi≈−pi/2 is image-derived from the 550-pixel raster, not a printed numeric value.
- The target gives Kp=0.66 and Ki=2.20, but does not unambiguously state whether they scale FIS inputs or output. The current implementation uses input scaling provisionally.
- The paper does not specify PWM duty units/range, supply voltage mapping or anti-windup. These remain explicit caller inputs.

### Related VentrAssist motor/cannula evidence

- Alonazi et al. (2014): R=1.38 ohm, L=0.439 mH, ke=8.48 mV per electrical rad/s, electrical speed twice mechanical speed.
- Ahmad Bakir et al. (2018): Te=3*ke*I, yielding related-device kt=0.02544 N*m/A.
- MBS mechanical-speed convention: k_emf=0.01696 V*s/rad.
- Lim et al. (2012): piecewise greyhound VentrAssist cannula resistance is implemented as an opt-in reference model.
- Rotor inertia and target pump-load/head coefficients remain unknown. The 2018 related VentrAssist study reproduces the same model equations and reports 2100/3150 RPM operating points, but those are a different heart/controller context and cannot uniquely identify target a–g or J. See paper/VENTRASSIST_PARAMETER_PROVENANCE_AUDIT.md.

## What the recovered V1.0.21 Core actually established

- Its V1.0.17–V1.0.18 60-second scenarios prescribed pump flow (5.5, 2.0 and 2.8 L/min) and used scaled engineering initial-state fixtures; they did not run a pump/motor/Fuzzy-PI closed loop.
- V1.0.18 retained a Healthy LV peak warning (~420 mmHg) and a nearly flat aortic pressure waveform.
- V1.0.20's Table 4 mean/peak sensitivity Jacobians had rank 9/14, with at least five unresolved directions. Its expanded 39-feature Jacobian was formally full rank but very ill-conditioned (condition number ~2.58e8). R_pa and R_pu were not separately identifiable from the available outputs.
- V1.0.21's 199/199 QA validates packaging, evidence and objective contracts; a fresh re-execution is now recorded in reports/V1_0_21_FRESH_REEXECUTION_AUDIT.md. All three Poincare candidate computations were recomputed (75/78/80 cycles) and matched archived compartment volumes within 8.50e-6 mL. All three 60-second prescribed-flow reference benchmarks returned SUCCESS, with mass-balance errors below 5.1e-5 mL. The pressure residuals remain material and the healthy LV peak warning (~420 mmHg) remains.
- Lim et al. (2010/2012) treat Vtotal as a CVS model parameter and document dependencies with unstressed-volume parameters; H5–H7 vary Vtotal while holding the other parameters fixed. The exact target-human mapping from Vtotal to the ten states during 60–70 s remains unrecovered; the recovered Core does not contain the original MATLAB/Simulink source. MBS's proportional external sink is therefore an engineering approximation, not a confirmed reproduction of the source model. A signed external transfer ledger now accounts for this approximation without adding a physical compartment. See paper/INITIAL_STATE_AND_TOTAL_VOLUME_AUDIT.md.
- The original Healthy 5300 mL and HF/Rest 2.0 L/min smoke fixtures are not accepted transition initial states. The corrected CVS-only HF-baseline candidates are stored separately: HF/Rest 4.5 L/min (39 cycles) and HF/Exercise 2.5 L/min (72 cycles). Neither is a certified full coupled transition initial state.

## Current transition and loop diagnostics

- A full synthetic HF/Rest transition with the selected CVS kernel reaches a right-atrial domain failure at approximately 69.5683 s. The solver now returns structured failure time/state and a partial trajectory.
- Fresh 60-second prescribed-flow reference replays for Healthy, HF/Rest and HF/Exercise all return SUCCESS. These runs use scaled engineering initial fixtures and fixed prescribed pump flow; they are not the paper's 60–70 s transitions. The cycle-statistic residuals remain substantial and Table 4's pressure-statistic convention is unresolved.
- No source-calibrated full 16-state pre-transition orbit has been accepted yet. Both full coupled HF/Rest and HF/Exercise smoke tests pass with synthetic actuator coefficients. The corrected HF/Exercise CVS-only candidate is the 72-cycle HF-baseline state (5800 mL, 2.5 L/min Qp proxy). Constant Speed still needs a separate HF-baseline fixed-speed operating condition.
- The earlier synthetic HF/Exercise run reached a pump-flow boundary. The current smoke-only fixture uses a separate pump-head/cannula pair and converges near the 2.5 L/min proxy within the configured 2.5–6.0 L/min interval; this is numerical conditioning, not target-device calibration.
- A reusable 16-state coupled Poincare solver is implemented. A real-CVS HF/Rest integration smoke test converges in CI using explicitly synthetic motor/pump/cannula coefficients and constant terminal voltage. The solver now checks both per-cycle and cumulative mass drift and can enforce the expected baseline V_total. This validates the numerical interface only; the coefficients are not source-identified and the result is not a physiological reproduction (reports/V1_0_21_FULL_COUPLED_POINCARE_SOLVER.md).
- A 0.1-second sampled closed-loop smoke test with the real CVS kernel passes using explicitly synthetic ARX, motor/pump, 0–1 PWM and 12 V mapping fixtures. This verifies software connectivity only; it is not a paper result.

## Remaining scientific blockers

1. Target rotor inertia and pump-load/head coefficients a–g.
2. PWM signal units, duty limits and target PWM-to-terminal-voltage mapping.
3. Source-calibrated full 16-state pre-transition periodic initial states for HF/Rest and HF/Exercise, plus a separate HF-baseline fixed-speed state for Constant Speed.
4. Numeric ARX/RLS coefficients, forgetting factor, sample timing and online measurement definition.
5. Kalman Q/R/Kf and the continuous/discrete Riccati formulation mismatch.
6. Exact FIS membership vertices and Kp/Ki placement relative to fuzzification.
7. Target Qr signal semantics, clipping, phase precision and minimum-flow inconsistencies.
8. Source-grounded runtime implementation of the time-varying total-blood-volume reduction. Ees_lv, Ees_rv and R_sa are now wired and mapped; the Vtotal-to-compartment/unstressed-volume transition remains unresolved. Static stress tests confirm that the result is sensitive to the assumed allocation.
9. Quantitative Figure 6/7 waveform extraction with uncertainty and a defined Table 4 statistic convention.
10. Identify or justify target-human suction threshold and dynamic suction coefficients before enabling the related-source 17-state extension in target-paper comparisons.

## Completion standard

A passing CI run or executable Notebook is not sufficient. Completion requires valid HF-baseline periodic initial states, source-grounded pump/motor/controller parameters, integrated Constant Speed/HF-Rest/HF-Exercise runs (plus a separate Healthy reference comparison where required), and quantitative comparison with the paper's traces and tables. Unpublished parameters and source conflicts must remain explicit rather than silently tuned.

# Next steps

## Batch 0 — Source and repository integrity
- [x] Recover the V1.0.21 portable artifact from the earlier project workspace.
- [x] Verify all 10 portable-manifest payloads by SHA-256.
- [x] Re-run the complete 90-file Core package QA (199/199).
- [x] Freshly execute the original self-contained Notebook locally.
- [x] Create and CI-validate the pinned GitHub reproduction runner Notebook.
- [ ] Migrate the original 90-file Core source package and its self-contained V1.0.21 Notebook into this GitHub repository in a traceable, size-conscious layout; the GitHub runner is already committed.
- [ ] Confirm the Notebook in a real Kaggle runtime; local execution is not Kaggle confirmation.

## Batch 1 — Coupled integration and numerical diagnostics
- [x] Implement the 16-state CVS–motor–pump interface.
- [x] Add valve and pump-flow active-set handling.
- [x] Add scenario and total-volume schedules.
- [x] Add structured failure diagnostics and configurable maximum solver step.
- [x] Reproduce and regression-test the synthetic HF/Rest right-atrial domain failure.
- [x] Complete source-grounded audit of V_total and pre-transition initial-state gaps (paper/INITIAL_STATE_AND_TOTAL_VOLUME_AUDIT.md).
- [ ] Inspect the selected V1.0.15 CVS kernel for the exact V_total, unstressed-volume and compartment-volume constraints.
- [ ] Map target-paper Table 3 parameters to the selected legacy CVS parameter names with provenance.
- [ ] Replace the proportional external sink as the scientific default only after the V_total parameter mapping is source-verified; retain it as a labelled diagnostic comparison.
- [ ] Build a constrained periodic-orbit solver with return-map residual, positivity, mass-balance and cycle-stability diagnostics.
- [ ] Generate certified Healthy, HF/Rest and HF/Exercise pre-transition periodic states. The current smoke candidates are not accepted as transition initial states.
- [ ] Replace synthetic motor/pump coefficients with traceable target values before interpreting long-run physiology.
- [ ] Test solver convergence and state positivity under identified parameter sets.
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
- [x] Integrate the Lim et al. (2010) first-order suction-resistance state as an opt-in 17th state for open-loop and sampled closed-loop execution; keep the 16-state target default unchanged.

## Batch 3 — Paper scenarios and comparisons
- [ ] Reproduce Healthy/constant-speed, HF/Rest and HF/Exercise transitions from valid initial states.
- [ ] Resolve the paper's 2.5 vs 2.0 L/min lower-flow conflict and the exercise reference-flow text inconsistency.
- [ ] Digitize Figures 5–7 with traceable source images and uncertainty.
- [ ] Reassess the reduced parameter vector using the V1.0.20 identifiability findings; keep R_pa/R_pu split fixed unless P_pc/internal-flow data are available.
- [ ] Re-converge periodic initial states for each parameter perturbation before any automatic fit.
- [ ] Compare pressure, flow, rotor speed, stroke volume and LV pressure-volume loops quantitatively.
- [ ] Report estimator MAE, regression slope and R² using the paper's stated definitions.

## Batch 4 — Final delivery
- [ ] Produce the integrated source package and reproducible Kaggle Notebook.
- [ ] Run end-to-end validation and archive logs, metrics and plots.
- [ ] Deliver the final Notebook and a concise scientific validation report.

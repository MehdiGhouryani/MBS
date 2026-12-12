# V1.0.21 Fresh Re-execution Audit

Date: 2026-12-12

## Scope

The user-supplied `MBS_V1_0_21_KAGGLE_SELF_CONTAINED.ipynb` was unpacked and its embedded 90-file Core payload was checked against its manifest and SHA-256 checksums. The original package QA was re-run locally, then the three Poincare initial-state computations and three 60-second prescribed-flow baseline diagnostics were re-executed in fresh Python processes.

This is a fresh software/numerical re-execution. It is not a completed reproduction of Bakouri et al. (2022).

## 1. Package integrity and QA

- Notebook: four cells, self-contained bootstrap.
- Embedded Core payload SHA-256: `c6d9d2586953979e65c0af535e3442dd60b8b7c94995a2503c179e9b85b1ca0f`.
- Manifest: 90/90 payload files; all SHA-256 checks passed.
- Selected CVS source: V1.0.15; 58,352 bytes; SHA-256 `1ce938e851034e12d08427e36c3c1c4b3fa89de41e5e73ae5fa89f9d245c90b3`.
- `python run_package_checks.py`: 199/199 PASS.
- Package status: `PASS_WITH_PHYSIOLOGY_WARNINGS`.
- Automatic calibration: `BLOCKED_FOR_AUTOMATIC_FIT`.
- Evidence register: 34 items; source conflicts: 8.

The local package check emitted a non-fatal spreadsheet-runtime warmup warning from the environment; the process returned 0 and all 199 package checks passed.

## 2. Fresh Poincare recomputation

All three scenario fixed-point calculations were re-run using `scripts/run_periodic_initial_state.py`.

| Scenario | Status | Cycles | Prescribed Qp | V_total | Final max volume delta/cycle | Final max valve-flow delta/cycle |
|---|---|---:|---:|---:|---:|---:|
| Healthy reference | CONVERGED | 75 | 5.5 L/min | 5300 mL | 0.049516 mL | 0.002701 mL/s |
| HF/Rest reference | CONVERGED | 78 | 2.0 L/min | 5800 mL | 0.048450 mL | 0.000142 mL/s |
| HF/Exercise reference | CONVERGED | 80 | 2.8 L/min | 5800 mL | 0.046909 mL | 0.000654 mL/s |

- Final total-volume errors were below 2.1e-8 mL in absolute value.
- All final compartment volumes were positive.
- Maximum compartment-volume difference from the archived V1.0.19 candidate states was 8.50e-6 mL (Healthy), 2.76e-8 mL (HF/Rest), and 3.13e-6 mL (HF/Exercise).

Interpretation: the archived numerical candidates are reproducible to tight tolerances in the current prescribed-flow diagnostic. This does not establish physiological validity, long-horizon orbital stability, or correct pre-transition states for the 60–70 s protocols.

The recomputed states are not target-paper initial conditions:
- Healthy is a 5300 mL Table 3 reference state, not the HF-baseline Constant Speed transition state.
- HF/Rest uses prescribed Qp=2.0 L/min, whereas the 60 s pre-transition reference mean in Section 2.5 is 4.5 L/min.
- HF/Exercise uses prescribed Qp=2.8 L/min from Table 4, whereas the pre-transition reference mean in Section 2.5 is 2.5 L/min.
- Pump flow is prescribed; rotor speed, motor current, pump/cannula dynamics, estimator and controller are not active.

## 3. Fresh 60-second prescribed-flow baseline replays

All three existing benchmark scenarios were re-run for 60 seconds from the scaled engineering fixture using the V1.0.15 CVS kernel and Radau integration.

| Scenario | Status | Qp prescribed | Qs mean | P_la mean | P_ao mean | P_lv mean | P_lv peak | Mass-balance error |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Healthy | SUCCESS | 5.5 | 5.290 | 23.038 | 101.408 | 119.562 | 420.014 | 5.03e-5 mL |
| HF/Rest | SUCCESS | 2.0 | 1.899 | 26.613 | 57.479 | 45.664 | 108.187 | 1.85e-7 mL |
| HF/Exercise | SUCCESS | 2.8 | 2.711 | 26.562 | 52.016 | 49.593 | 126.637 | 9.33e-7 mL |

The model's Table 4 comparison remains diagnostic only. The paper does not define whether each pressure value in Table 4 is a mean, peak, end-diastolic, or another cycle statistic. No statistic convention was selected in this re-execution and no automatic fit was performed.

The pressure differences remain material under the currently reported cycle-statistic comparisons. The Healthy LV peak warning (~420 mmHg) and low minimum storage-volume warning remain. Successful integration and mass balance do not imply physiological accuracy.

These runs are the three Table 3/Table 4 reference-condition benchmarks. They are not the paper's 60–70 s transition experiments:
- Constant Speed (HF baseline, V_total 5800 -> 5500 mL, fixed speed/controller off).
- HF/Rest (HF baseline, V_total 5800 -> 2900 mL and Qr mean 4.5 -> 2.0 L/min).
- HF/Exercise (HF baseline, Ees_lv/Ees_rv +20%, R_sa -50%, Qr mean 2.5 -> 3.0 L/min).

## 4. Attempted periodic-state-seeded long replay

A separate experimental runner was used to initialize the 60-second replay directly from the freshly recomputed Poincare state rather than the scaled engineering fixture.

- Healthy: 60-second run completed; mass-balance error 1.58e-5 mL. The final one-cycle state difference was 0.1361 (mixed state units), so this is not treated as proof of long-horizon stability.
- HF/Rest: the 60-second seeded replay exceeded the execution time budget and did not produce a validated result.
- HF/Exercise: not run after the HF/Rest timeout.

This experimental runner is not part of the validated release. Do not interpret the Healthy result as validating all three seeded runs.

## 5. Immediate engineering priorities

1. Preserve the V1.0.21 notebook and Core payload as a pinned baseline.
2. Separate the Table 3/Table 4 steady reference benchmarks from the three 60–70 s transition protocols in code and reports.
3. Generate transition-specific HF-baseline initial states at the protocol's actual pre-transition operating conditions; do not reuse the Healthy 5300 mL or HF/Rest 2.0 L/min Table 4 candidates.
4. Keep the proportional total-volume sink as an explicit approximation until a source-supported compartment allocation/unstressed-volume convention is recovered.
5. Recover target motor/pump coefficients, PWM-to-voltage mapping, ARX coefficients, and exact FIS membership vertices before interpreting closed-loop performance.
6. Resolve Table 4 pressure statistic convention and digitize Figures 5–7 with uncertainty before calibration.
7. Re-run full package QA and transition regression after each code change.

## Evidence boundary

Target article: Bakouri et al. (2022), *In Silico Evaluation of a Physiological Controller for a Rotary Blood Pump Based on a Sensorless Estimator*, Applied Sciences 12(22), 11537, https://doi.org/10.3390/app122211537.

No new physiological accuracy claim is made by this audit.

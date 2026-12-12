# Full-source re-execution and transition audit

Date: 2026-12-12

## Artifact provenance and independent re-execution

The V1.0.21 portable artifact was recovered from the earlier project conversation attachment and inspected directly. No new user upload was required.

| Artifact | Size | SHA-256 | Result |
|---|---:|---|---|
| Portable V1.0.21 ZIP | 452,188 bytes | 30b09dd2295fd74c5904729445b62fca7836f75866435a4f8f7c79185dc42d34 | 10/10 manifest payloads verified |
| Core ZIP | 232,892 bytes | c6d9d2586953979e65c0af535e3442dd60b8b7c94995a2503c179e9b85b1ca0f | 90 source files |
| Self-contained Notebook | 319,359 bytes | 99559e7ba1b394e62890a4cf24d9b920ba8418048a4821770bd0214661ac1142 | Fresh local execution PASS |
| Fresh executed Notebook | 323,695 bytes | b2641a8863f4ca9cf8723344f1433887c37f206dba9eeababf8c25c211840488 | Execution output retained locally |

The Core package's own run_package_checks.py completed with 199/199 PASS. The self-contained Notebook was freshly executed from the original portable ZIP in a clean working directory: four cells, no external dataset, no execution errors.

The file named MBS_V1_0_21_KAGGLE_RESULTS.zip contains package QA, evidence, readiness and manifest reports. It does not contain a Kaggle run identifier or a Kaggle-hosted execution receipt. Therefore, Kaggle runtime execution remains unverified; the verified result is local execution.

The original complete Core ZIP and self-contained V1.0.21 Notebook are available in the prior conversation workspace but have not yet been committed to this GitHub repository. A smaller GitHub-based reproduction runner has now been committed under notebooks/ and its JSON is checked by CI. This repository currently tracks the selected V1.0.15 CVS kernel and the newer modular reconstruction code.

## Important distinction: baseline screens versus the paper's transition experiments

The original scripts/run_60s_scenario_isolated.py calls integrate_target_diagnostic with a fixed prescribed pump flow and does not pass the scenario schedule or enable the paper's time-varying volume schedule. It is a 60-second fixed-flow baseline screen for each parameter condition. It does not by itself reproduce the transition beginning at t=60 s.

The 2022 article's Section 2.5 specifies:
- HF/Rest: total blood volume reduced by 50% over 60–70 s; reference mean flow ramps from 4.5 to 2.0 L/min.
- HF/Exercise: Ees,lv and Ees,rv increase by 20%, Rsa decreases by 50%, and reference mean flow ramps from 2.5 to 3.0 L/min.
- The article's Section 3.3 text conflicts with Section 2.5 by printing 3.0 to 3.0 L/min for the exercise reference. The conflict is retained rather than silently corrected.

## Coupled 16-state diagnostic

A full 60–70 s HF/Rest transition was run with the selected V1.0.15 CVS kernel and explicitly synthetic motor/pump parameters:
- Initial candidate: HF/Rest periodic candidate at 2.0 L/min, 2100 rpm, 0.1 A.
- Terminal voltage: fixed 4.0 V (synthetic).
- Hydraulic/electrical/mechanical coefficients: synthetic smoke-test values, not identified from the target article.
- Solver: Radau, rtol=1e-6, atol=1e-8.

The run reaches a non-physical state at t=69.5682886 s: right-atrial storage P_ra crosses zero (the failing RHS probe is about -0.02265 mL). With the 0.005 s maximum step, the run records 13 pump-upper-limit events and 42 valve-closure events before failure. The 16-state integration previously raised this exception without returning structured diagnostics. The repository change now returns the partial requested trajectory, failure time, failing state, exception type and detail, and accepts an explicit maximum solver step. The regression test also verifies that t_eval requests beyond the failure are safely omitted.

Interpretation: this is a diagnostic of the current synthetic actuator setup and initialization, not proof that the published model fails. The available HF/Rest periodic candidate is a steady candidate at 2.0 L/min, while the paper's transition begins from a 4.5 L/min reference condition. It is not established as the correct pre-transition state at t=60 s.

A separate 10-second HF/Exercise diagnostic completed under the same synthetic actuator family, but the pump flow hit its 6 L/min upper bound repeatedly (10 upper-limit events); mean flow was about 5.60 L/min and rotor speed peaked near 2896 rpm, versus the paper's reported 3500 rpm. This is a wiring/robustness diagnostic only, not a reproduction.

## Initial-state gap

The available smoke candidate set does not provide a validated pre-transition periodic state at the paper's initial reference conditions. Short Poincare attempts from the scaled engineering fixture at 4.5 L/min and 2.5 L/min did not converge before a storage-volume domain failure. These short attempts are not exhaustive searches; they establish that the current scaled fixture cannot simply be reused as a validated transition initial state.

## Estimator integration gap

The current sampled closed-loop runner calls the two-stage ARX/RLS cascade directly. The fixed-gain/Kalman observer components are separate utilities and are not yet wired into the sampled loop. The target article does not publish the ARX numerical coefficients, Kalman Q/R/Kf, or sufficient measurement definitions to complete this connection without additional source evidence.

## Current scientific blockers

1. Target motor winding constants, rotor inertia and torque coefficients.
2. Target pump-head coefficients and PWM-to-terminal-voltage/saturation map.
3. Valid pre-transition periodic states for the actual initial conditions.
4. Numerical ARX/RLS coefficients, forgetting factor and sample timing.
5. Measurement definition and Kalman noise covariances for the observer.
6. Exact FIS membership vertices and figure trace data.
7. The paper's Qr amplitude/range and minimum-flow inconsistencies.
8. The physical interpretation and compartment allocation of the 50% total-blood-volume reduction.

No synthetic parameter has been promoted to a paper parameter. Software test success, local Notebook execution and scientific reproduction remain separate statuses.


## Additional related-device motor evidence

The related VentrAssist motor profile now includes source-grounded electrical
and torque constants from Alonazi et al. (2014) and Ahmad Bakir et al. (2018):
R=1.38 ohm, L=0.439 mH, effective mechanical-speed k_emf=0.01696 V*s/rad,
and k_t=0.02544 N*m/A. These are opt-in related-device references only.
At 3500 rpm the ideal no-current back-EMF is 6.216 V, before resistive
voltage drop. The target PWM-to-voltage map, rotor inertia and pump load/head
coefficients remain unidentified.


## Direct estimator predecessor cross-check

The target paper's reference [20] is Bakouri, Savkin and Alomari (2015),
DOI 10.1049/el.2014.4330. It directly confirms the PWM -> PI_omega ->
Q_est two-stage ARX structure and explicitly requires alpha>beta in its
sinusoidal reference. Its examples use beta=2.7 L/min. The target 2022
paper's printed amplitude of 4 L/min violates that condition at final means
2.0 and 3.0 L/min. This strengthens the source-conflict finding but does not
identify the intended target-paper amplitude.


## 2015/2019 reference-signal interpretation

The directly cited 2015 predecessor uses sinusoidal reference examples with
alpha>beta, whereas Bakouri's 2019 follow-on explicitly states delta>alpha
and uses alpha=0.9902, delta=2.372. Despite the negative mathematical
minimum of that reference, the 2019 paper reports actual estimated pump flow
within 3.35–5.2 L/min. This supports a possible interpretation of the
sinusoid as an internal control demand with separate saturation, rather than
an actual pump-flow waveform. The target 2022 paper does not define this
semantics sufficiently to decide. Its printed amplitude is preserved, and
the reference envelope remains a diagnostic, not an automatic feasibility
verdict.

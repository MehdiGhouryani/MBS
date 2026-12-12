# MBS project status

Last updated: 2026-12-12

## Artifact provenance and reproducibility

- The V1.0.21 portable artifact was recovered from the earlier project conversation workspace; no new upload was needed.
- Portable ZIP: 10/10 manifest payloads verified by SHA-256.
- Core archive: 90 source files; original package QA: 199/199 PASS.
- Original self-contained Notebook: four cells; fresh local execution PASS without an external dataset.
- Kaggle-hosted execution is not verified. The archived KAGGLE_RESULTS package contains QA/evidence reports, not a Kaggle execution receipt.
- The original V1.0.21 Core ZIP and its self-contained Notebook are not committed to this GitHub repository. A maintained GitHub runner is committed at notebooks/MBS_GITHUB_REPRODUCTION_RUNNER.ipynb, pinned to code commit ddc959ee16c0c75852e3697228dcab9a4ea14d4c. CI validates its Notebook JSON; Kaggle execution remains a separate check.
- The repository currently tracks the selected V1.0.15 CVS kernel in compressed SHA-verified form, plus the modular reconstruction. The original 90-file Core archive is not yet mirrored here.

Artifact hashes and file status: artifacts/V1_0_21_ARTIFACT_MANIFEST.json.
Full audit: reports/FULL_SOURCE_REEXECUTION_AND_TRANSITION_AUDIT.md.

## Latest GitHub validation

- Current main commit: ff50ad1871dc7e9d7b06f75f713bd4b759def0f1.
- GitHub Actions: 80 tests PASS.
- Evidence validator: 34 anchors PASS; 8 source conflicts remain explicitly registered.
- GitHub reproduction runner Notebook: valid nbformat 4, five code cells, CI JSON validation PASS.

These are software and packaging checks, not physiological validation.

## Implemented in the repository

FuzzyPIController now offers optional clipping of scaled FIS inputs to the membership plateau bounds; this is an engineering safeguard, not a target-paper parameter. Without it, out-of-support errors can produce 'no rule fired'. Fuzzy-PI gain placement remains provisional: the code currently applies Ki to error and Kp to delta-error before fuzzification. The 2022 text gives Kp=0.66, Ki=2.20 and an incremental PI equation, but does not unambiguously state whether those gains scale FIS inputs or the FIS output. The original MATLAB FIS/controller is still needed for exact replication.


The sampled loop now supports an optional PWM saturation callback with controller-state back-calculation and has a 0.1-second real-CVS closed-loop smoke test using synthetic ARX/motor fixtures. The FuzzyPIController also supports optional input clipping to membership plateau bounds. The estimator receives the applied PWM, not the unsaturated request, and both requested/applied commands are logged. No target PWM bounds are assumed; callers must supply a source-grounded saturation rule.


- Selected CVS kernel adapter and compressed original V1.0.15 source.
- 16-state CVS–motor–pump integration with valve and pump-flow active-set events.
- Structured solver failure reporting, partial trajectories and configurable maximum solver step.
- Sampled-data closed-loop runner.
- Two-stage ARX/RLS estimator, state-space mapping, separate Kalman utilities and Fuzzy-PI controller.
- Scenario schedules, total-volume source/sink model and explicit allocation assumptions.
- Figure-axis digitization and uncertainty propagation.
- Related VentrAssist motor, cannula, suction and steady-flow references, kept separate from target-human defaults.

## Reference-flow phase recovered from Figure 4

The target paper does not print numeric phi, but Figure 4 shows Qr at its mean when E(t) peaks at T/4, with Qr minimum at t=0 and maximum at T/2. The scenario helper now uses an image-derived default phi≈−pi/2; callers can override it. Exact phase remains approximate because the available publisher raster is 550 px.

## Direct estimator-source findings

The 2015 Bakouri–Savkin–Alomari paper (reference [20] in the target article) directly confirms the two-stage estimator:
PWM → pump-speed pulsatility index PIω → estimated average pump flow Qest.
It defines q=[PIω,Qest] and a time-varying state model with delta-A. Numeric ARX/RLS coefficients are not published in the Letter.

The 2015 predecessor's examples use alpha>beta (beta=2.7 L/min), while a 2019 Bakouri follow-on explicitly prints delta>alpha and reports actual flow constrained to 3.35–5.2 L/min. The target 2022 paper's amplitude 4 L/min produces negative and above-limit mathematical reference values. The related literature therefore suggests a possible internal-demand/saturation interpretation, but the target paper does not specify the clipping semantics; no correction is guessed.

The target 2022 paper adds a Kalman-gain observer equation but does not publish Q/R/Kf or a precise online measurement definition. The separate Kalman utility is therefore not yet wired into the sampled loop.

## Related motor/cannula evidence

- Alonazi et al. (2014): VentrAssist R=1.38 ohm, L=0.439 mH, ke=8.48 mV per electrical rad/s, with electrical speed twice mechanical speed.
- Ahmad Bakir et al. (2018): Te=3*ke*I, giving related-device kt=0.02544 N*m/A.
- Converted MBS mechanical-speed back-EMF coefficient: 0.01696 V*s/rad.
- Lim et al. (2012): piecewise greyhound VentrAssist cannula resistance is implemented as a separate reference model.
- Rotor inertia and target pump-load/head coefficients remain unresolved; related-device values are not target-2022 patient calibration.

## Legacy Core scientific audit

The recovered V1.0.17–V1.0.21 reports show that the earlier 60-second scenarios prescribed Qp and used scaled engineering fixtures; they did not run a pump/motor/Fuzzy-PI closed loop. V1.0.18 retains a Healthy LV peak warning (420 mmHg) and flat aortic waveform. V1.0.20's Table 4 mean/peak Jacobians are rank 9/14 with at least five unresolved directions; the expanded 39-feature Jacobian is formally full-rank but has condition number 2.58e8. R_pa/R_pu are unidentifiable separately from current outputs. V1.0.21's 199/199 QA validates package/evidence contracts but does not rerun the 84 finite-difference integrations or all three 60-second simulations. See reports/LEGACY_CORE_SCIENTIFIC_AUDIT.md.

## Transition diagnostics

The original V1.0.21 60-second scenario screen is a fixed-flow baseline run; it does not apply the paper's full 60–70 s transition schedule.

A full synthetic HF/Rest transition with the selected CVS kernel reaches a right-atrial domain failure at approximately 69.5683 s. The integrator now returns the failure time/state and partial trajectory rather than throwing an unstructured exception. The available HF/Rest periodic candidate is not proven to be the correct pre-transition initial state.

The synthetic HF/Exercise run completes but repeatedly reaches the pump upper-flow limit and does not reproduce the reported rotor speed. Neither synthetic run is a paper reproduction.

Lim et al. (2012) treats Vtotal as a model parameter and describes preload changes through cardiotomy-suction experiments; it does not specify a unique dynamic allocation of a 50% volume reduction across compartments. The current proportional sink is an explicit, unverified engineering assumption.

## Remaining scientific blockers

1. Target rotor inertia and pump-load/head coefficients a–g.
2. PWM-to-terminal-voltage mapping and actuator saturation.
3. Valid pre-transition periodic initial states for each paper scenario.
4. Numeric ARX/RLS coefficients, forgetting factor, sample timing and measurement definition.
5. Kalman Q/R/Kf and the continuous/discrete Riccati formulation mismatch.
6. Exact FIS membership vertices and quantitative Figure 6/7 traces.
7. The target paper's Qr signal semantics, amplitude/range and minimum-flow conflicts.
8. Source-grounded implementation of the time-varying total-blood-volume reduction.

## Completion standard

Passing unit tests or executing a Notebook is not sufficient. Completion requires integrated Healthy/constant-speed, HF/Rest and HF/Exercise results from valid initial states, quantitative comparison with the paper, and explicit handling of unpublished parameters and source conflicts.

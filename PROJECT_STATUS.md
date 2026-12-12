# MBS project status

Last updated: 2026-12-12

## Verified source package

- V1.0.21 portable artifact recovered from the earlier project conversation workspace.
- Portable manifest: 10/10 payloads verified.
- Core archive: 90 source files; package QA 199/199 PASS.
- Self-contained Notebook: 4 cells; freshly executed locally without external datasets.
- Kaggle runtime execution: not independently verified. The archived KAGGLE_RESULTS.zip contains QA/evidence reports, not a Kaggle execution receipt.
- The original V1.0.21 Core ZIP and its self-contained Notebook are not yet committed to this GitHub repository. A maintained GitHub reproduction runner is committed under notebooks/ and its JSON is validated by CI. The selected V1.0.15 CVS kernel is committed under legacy/.

See artifacts/V1_0_21_ARTIFACT_MANIFEST.json and reports/FULL_SOURCE_REEXECUTION_AND_TRANSITION_AUDIT.md.

## Related motor constants recovered

The related 2014 electrical profile implies ideal no-current back-EMF lower bounds of 5.239 V at 2950 rpm and 6.216 V at 3500 rpm; loaded terminal voltage must be higher. The prior 4.0 V tests used a different synthetic coefficient and are not physically comparable to this reference profile.


Alonazi et al. (2014) report VentrAssist winding resistance 1.38 ohm, inductance 0.439 mH and back-EMF coefficient 8.48 mV per electrical rad/s, with electrical speed twice mechanical speed. Ahmad Bakir et al. (2018), Eq. (27), confirm T_e=3*k_e*I, giving related-device k_t=0.02544 N*m/A. MBS now provides opt-in k_emf=0.01696 V*s/rad and k_t references. Rotor inertia and pump load/head coefficients remain unresolved; these are related-device references, not target-2022 calibration.

## Implemented in this repository

- CVS kernel adapter using the selected V1.0.15 source kernel.
- Explicit-parameter motor electrical, mechanical and pump-head equations.
- 16-state CVS–motor–pump ODE interface with valve and pump-flow active-set events.
- Sampled-data closed-loop runner.
- Two-stage ARX/RLS cascade, separate state-space/Kalman utilities and Fuzzy-PI controller.
- Target-paper scenario schedule providers and explicit total-volume source/sink allocation assumption.
- Figure-axis digitization and uncertainty utilities.
- Related VentrAssist 2008/2010 equations retained as separate reference models, not silently promoted to target-patient parameters.

## Important validation distinctions

- Latest GitHub Actions run (commit 85b756dc): 76 tests PASS; evidence validator: 34 anchors and 8 source conflicts.

Lim et al. (2012) describes preload changes through cardiotomy-suction experiments and treats Vtotal as a model parameter; it does not define a unique dynamic allocation of a 50% volume reduction across compartments. The current proportional sink is therefore an explicit, unverified assumption. The same paper's piecewise VentrAssist cannula law is implemented as a separate greyhound-reference model, not a target-human default.


- GitHub Actions latest main run: 71 tests PASS; evidence validator: 34 anchors and 8 source conflicts.

- GitHub Actions unit/evidence checks validate software contracts, not physiological accuracy.
- The original V1.0.21 package QA (199/199) and fresh local Notebook execution have been independently repeated.
- The original 60-second scenario screen is a fixed-flow baseline run; it does not apply the paper's transition schedule from 60–70 s.
- A full synthetic HF/Rest transition reaches a right-atrial domain failure near 69.568 s. The integrator now returns the failure time/state and partial trajectory rather than throwing an unstructured exception.
- The HF/Exercise synthetic run completes but repeatedly reaches the pump upper-flow limit and does not reproduce the reported rotor speed. Neither synthetic run is a paper reproduction.
- The sampled loop currently calls the two-stage ARX/RLS cascade; the separate Kalman observer is not yet integrated into that loop.

## Scientific blockers

1. Target motor, rotor, pump-head, cannula and suction coefficients.
2. PWM-to-terminal-voltage mapping and actuator saturation.
3. Valid pre-transition periodic initial states.
4. Numerical ARX/RLS coefficients, forgetting factor, sample timing and measurement definitions.
5. Kalman Q/R/Kf and the discrete/continuous Riccati formulation conflict.
6. Exact Figure 3 membership vertices and digitized Figure 6/7 traces.
7. The Qr amplitude/range and minimum pump-flow source conflicts.
8. The physical allocation of the paper's 50% total-blood-volume reduction across compartments.

## Completion standard

Passing unit tests or executing the Notebook is not sufficient. Completion requires integrated closed-loop results for Healthy/constant-speed, HF/Rest and HF/Exercise, quantitative comparison with the paper, and explicit handling of unpublished parameters and source conflicts.

# Configuration and scenario data

This directory contains machine-readable model inputs, source crosswalks and test fixtures. The file name and each JSON record's provenance/status fields should be read together; not every file is a target-paper parameter set.

## Target-paper and scenario records

- `target_paper_scenarios_v1_0_17.json`: target-paper scenario schedules and parameter records.
- `target_estimator_structure_2014.json`: estimator architecture reference; not a complete set of target ARX coefficients.
- `transition_initial_state_candidates_v1_0_21.json`: CVS-only HF-baseline pre-transition candidates. These are prescribed-flow proxies, not accepted 16-state coupled initial conditions.

## Figure-derived and smoke-test inputs

- `figure3_membership_visual_approximation.json`: provisional Figure 3 membership-function digitization; not the original MATLAB FIS.
- `poincare_candidates_v1_0_19_smoke.json`: software smoke-test initial-state fixtures; not paper-published physiological states.

## Related-literature reference records

The `related_*.json` files document values or structures from related estimator, VentrAssist motor/pump, and cannula sources. They are provenance/reference material, not automatically transferable target-paper calibration values.

## Rules

- Do not silently promote a related-paper value or synthetic fixture to a target parameter.
- Preserve source, unit, scenario, uncertainty and status metadata.
- Update the corresponding evidence note under `paper/` when a configuration value changes.

- [approximate_paper_simulation.json](approximate_paper_simulation.json) records the provisional profile for the three executable paper protocols.

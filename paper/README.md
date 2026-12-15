# Paper evidence and scientific audits

This directory contains the paper-to-implementation crosswalks, equation reviews, parameter provenance audits, and machine-readable evidence registers.

## Target-paper reconstruction

- `REFERENCE.md`: target article and paper-to-code reading map.
- `SCENARIO_EVIDENCE.md`: source evidence for the three scenario protocols.
- `EQUATIONS_AND_PARAMETER_GAPS.md`: published equation forms and unresolved numeric inputs.
- `TABLE3_RUNTIME_PARAMETER_CROSSWALK.md`: Table 3 values mapped to the selected CVS runtime.
- `COUPLED_MODEL_BOUNDARIES.md`: boundaries between CVS, pump, motor and controller models.
- `INITIAL_STATE_AND_TOTAL_VOLUME_AUDIT.md`: V_total and transition-initial-state evidence.

## Estimator, controller and signal evidence

- `ESTIMATOR_AND_FUZZY_EVIDENCE.md`
- `ESTIMATOR_FUZZY_IMPLEMENTATION.md`
- `FIGURE3_MEMBERSHIP_DIGITIZATION.md`
- `FIGURE_DIGITIZATION_PROTOCOL.md`
- `PWM_SATURATION_AND_ESTIMATOR_SIGNAL_AUDIT.md`
- `REFERENCE_FLOW_ENVELOPE_AUDIT.md`

## Related-literature provenance

- `RELATED_ESTIMATOR_REFERENCE.md`
- `RELATED_PUMP_MODEL_REFERENCE.md`
- `VENTRASSIST_PARAMETER_PROVENANCE_AUDIT.md`

These references can inform model structure and plausibility checks but must not be silently treated as target-paper calibration data.

## Machine-readable evidence

- `evidence/paper_evidence_v1_0_21.csv`: evidence anchors.
- `evidence/source_conflicts_v1_0_21.csv`: explicitly retained source conflicts.

Run `python tools/validate_evidence.py` after editing the evidence register. Current validation reports 34 anchors and 10 registered source conflicts.

[Reference data and same-device pump fit](REFERENCE_DATA.md)

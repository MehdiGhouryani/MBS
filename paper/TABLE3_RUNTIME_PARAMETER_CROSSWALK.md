# Table 3 Parameter-to-Runtime Crosswalk

Date: 2026-12-12

## Scope and source boundary

This audit maps the four values in Table 3 of Bakouri et al. (2022) to the recovered V1.0.15 CVS kernel used by the current MBS reconstruction.

Primary source:
- Bakouri et al. (2022), Section 2.5 and Table 3: https://doi.org/10.3390/app122211537
- Publisher full text: https://www.mdpi.com/2076-3417/12/22/11537

The article says the CVS–IRBP model was developed in MATLAB Simulink, but its Data Availability Statement is “Not applicable”; the article page does not provide a Simulink project or numeric source package. This is consistent with the recovered V1.0.21 Core archive inventory, which contains no `.m`, `.slx` or `.mdl` source. The missing original implementation is therefore treated as unavailable, not inferred.

## Exact Table 3 values

| Parameter | Healthy | Heart failure | Runtime meaning |
|---|---:|---:|---|
| V_total | 5300 mL | 5800 mL | Schedule metadata only; not a CVS constraint in the selected kernel |
| E_es,lv | 3.54 mmHg/mL | 0.71 mmHg/mL | LV chamber end-systolic elastance |
| E_es,rv | 1.75 mmHg/mL | 0.53 mmHg/mL | RV chamber end-systolic elastance |
| R_sa | 0.74 mmHg·s/mL | 1.11 mmHg·s/mL | Systemic arterial resistance |

Section 2.5 explicitly says the HF row is the baseline used to generate the three transition protocols. The Healthy row is a separate reference condition.

## Runtime crosswalk

### 1. LV contractility — wired

- Legacy source: `CARDIAC["lv"]["Ees"]`.
- Instance-owned runtime value: `plant.base_cardiac["lv"]["Ees"]`.
- Evaluation path: `TargetPlant10Storage2Algebraic.pressure_state()` calls `_scenario_cardiac()`, then the LV pressure relation uses the selected `Ees`.
- Scenario ramp: the exercise provider overrides the HF value from 0.71 to 0.852 over 60–70 s.

### 2. RV contractility — wired

- Legacy source: `CARDIAC["rv"]["Ees"]`.
- Instance-owned runtime value: `plant.base_cardiac["rv"]["Ees"]`.
- Evaluation path: `pressure_state()` and the RV chamber pressure relation.
- Scenario ramp: the exercise provider overrides the HF value from 0.53 to 0.636 over 60–70 s.

### 3. Systemic arterial resistance — wired

- Legacy source: `RESISTANCES["R_sa"]`.
- Instance-owned runtime value: `plant.base_resistances["R_sa"]`.
- Evaluation path: `pressure_state()` uses it to calculate the systemic-capillary algebraic pressure; `passive_flows()` uses it for systemic arterial flow.
- Scenario ramp: exercise reduces the HF value from 1.11 to 0.555 over 60–70 s.

### 4. Total blood volume — not wired as a CVS parameter

- The legacy scenario function returns `V_total_ml`, but the value is not read by the CVS constructor, `pressure_state()` or `volume_rhs()`.
- The current coupled simulation changes the summed storage volume using a separate proportional external source/sink.
- The signed external transfer ledger verifies the extended accounting identity; it does not establish that the proportional compartment allocation matches the paper's Simulink model.
- Do not describe this path as a source-verified (V_{total}) implementation.

## Implementation added in this audit

`src/mbs/target_baselines.py` adds `load_target_table3_baseline(case)`.

It creates an isolated plant instance using the exact Table 3 values for:
- LV Ees,
- RV Ees,
- systemic arterial resistance.

The function exposes the row's (V_{total}) as metadata and marks its runtime status as `METADATA_ONLY_NOT_APPLIED_TO_CVS_RUNTIME`. It does not rescale any compartment volume, modify any unstressed volume, or silently alter the source kernel.

The factory is useful for a separate Healthy Table 3 reference replay and for the HF baseline used by all three transition protocols. It does not create paper-published initial states; state-wise initial volumes remain unavailable.

Automated tests verify both rows, the runtime parameter paths, their different pressure responses, the explicit V_total metadata-only status, and rejection of unknown cases.

## Parameters outside Table 3

The remaining model values must retain their separate provenance:
- chamber diastolic and reference parameters: Lim et al. (2010) model lineage;
- vascular elastances and unstressed volumes: Lim et al. (2010) source values, not target Table 3 values;
- valve inertances: Smith et al. (2004) converted priors;
- pulmonary resistance split, coronary branch resistances and cannula values: inferred/geometry priors;
- pump/motor coefficients, ARX coefficients and Kalman matrices: not numerically identified by the target article.

The Table 3 factory does not promote any of these values to target-reported values.

## Validation boundary

This crosswalk and its unit tests validate parameter ownership and runtime wiring. They do not validate physiological waveforms, identify the pump, recover the Simulink implementation, or resolve the (V_{total}) transition mechanism.

## Decision

Keep the HF Table 3 row as the starting parameterization for Constant Speed, HF/Rest and HF/Exercise. Keep the Healthy row as a separate reference. Keep (V_{total}) explicitly marked as not wired until a source-supported parameter-to-state mapping is available.

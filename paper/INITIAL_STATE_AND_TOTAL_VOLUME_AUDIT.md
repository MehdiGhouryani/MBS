# Initial-State and Total-Blood-Volume Reconstruction Audit

Date: 2026-12-12

## Purpose

This audit isolates two coupled scientific blockers in the Bakouri et al. (2022) reproduction:

1. How the target paper's time-varying total blood volume, V_total, should be represented.
2. How to construct a defensible periodic pre-transition state for each scenario.

This is a source and implementation audit. It does not change the CVS equations, select unpublished parameters, or claim a new physiological result.

## Source hierarchy

### Target study

Bakouri et al. (2022), *In Silico Evaluation of a Physiological Controller for a Rotary Blood Pump Based on a Sensorless Estimator*, Applied Sciences 12(22), 11537.

- DOI: https://doi.org/10.3390/app122211537
- Full article: https://www.mdpi.com/2076-3417/12/22/11537

### CVS and pump-model lineage

Lim et al. (2012), *Numerical Optimization Studies of Cardiovascular–Rotary Blood Pump Interaction*, Artificial Organs 36(5), E110–E124.

- DOI: https://doi.org/10.1111/j.1525-1594.2012.01449.x
- Accessible full-text PDF: https://www.asiancardiac.org/journal/journal7.pdf

Lim et al. (2010), *Parameter-Optimized Model of Cardiovascular–Rotary Blood Pump Interactions*, IEEE Transactions on Biomedical Engineering 57(2), 254–266.

- DOI: https://doi.org/10.1109/TBME.2009.2031629
- Accessible text mirror: https://www.academia.edu/94739833/Parameter_Optimized_Model_of_Cardiovascular_Rotary_Blood_Pump_Interactions

The Lim papers are model-lineage evidence, not a licence to copy canine/pig parameters into the target human scenario without qualification.

## 1. What the target 2022 paper specifies

Table 3 gives the baseline CVS parameters:

| Parameter | Healthy | Heart failure |
|---|---:|---:|
| V_total | 5300 mL | 5800 mL |
| E_es,lv | 3.54 mmHg/mL | 0.71 mmHg/mL |
| E_es,rv | 1.75 mmHg/mL | 0.53 mmHg/mL |
| R_sa | 0.74 mmHg·s/mL | 1.11 mmHg·s/mL |

Section 2.5 specifies the following changes over 60–70 s:

- Constant-speed protocol: reduce V_total by 300 mL.
- HF/Rest: reduce V_total by 50%; using the Table 3 HF baseline this is 5800 -> 2900 mL. The reference mean is ramped from 4.5 to 2.0 L/min.
- HF/Exercise: increase E_es,lv and E_es,rv by 20%, and reduce R_sa by 50%. The reference mean is ramped from 2.5 to 3.0 L/min.
- The paper states a pump-flow operating range of 2.5–6 L/min, while its HF/Rest result reports a minimum of 2 L/min. This conflict must remain explicit.

The article does not publish the ten state-wise initial compartment volumes, a complete numerical parameter table for the CVS, or an explicit rule for allocating the V_total change across individual compartments.

## 2. What the Lim model lineage says about V_total

### Lim et al. (2012)

The 2012 paper describes the same ten-compartment CVS plus LVAD/cannula model family. Its methods state that:

- The model contains 82 parameters; 32 were included in nonlinear least-squares estimation.
- Twenty selected parameters were shared across all seven operating conditions.
- Eleven parameters, including ventricular contractility/resistance terms and systemic venous unstressed volume V0,sv, were individually estimated for H1–H5.
- V_total was treated as shared across H1–H5.
- H5, H6 and H7 shared the same parameter values except V_total.
- To simulate exsanguination and volume loading, the parameter representing total circulatory volume, V_total, was modified.

This is direct support for representing a volume perturbation through the model's V_total parameter, rather than assuming that the published method removes an equal percentage of each dynamic compartment state.

### Lim et al. (2010)

The earlier model gives the compartment pressure-volume relation:

    P_i = E_i * (V_i - V0_i) + P_e,i

It identifies both V_total and the circulation's unstressed volumes V0 as sensitive parameters. The authors explicitly note dependencies between V_total and V0 parameters; some V0 terms were therefore not included in the same optimization step.

Implication: V_total is not interchangeable with an arbitrary external sink applied to the current state vector. Changing total circulating volume must remain consistent with the pressure-volume relations, unstressed volumes, and compartment-volume constraints. The source does not justify scaling every compartment's current volume proportionally.

## 3. Audit of the current MBS implementation

### Current external-sink approximation

In src/mbs/coupled.py, the coupled RHS accepts total_volume_rate_ml_s. When nonzero, it distributes the rate proportionally:

    dV_i_external = (V_i / sum_j(V_j)) * dV_total

The scenario schedule inherited from the V1.0.15 kernel supplies:

- -30 mL/s for the 300 mL constant-speed reduction.
- -290 mL/s for the 5800 -> 2900 mL HF/Rest reduction over 10 seconds.

This is a mass-accounting implementation assumption. It is not stated as the physiological mechanism in the 2022 paper, and it is not the same as changing V_total in the Lim model parameterization.

The current code does preserve the requested net change in the sum of the ten storage states. That numerical property does not establish that the resulting compartment redistribution is physiologically faithful.

### Current initial-state candidates

config/poincare_candidates_v1_0_19_smoke.json contains two model-derived candidate fixtures:

- Healthy: ten storage volumes sum to 5300 mL (within floating-point rounding); prescribed diagnostic pump flow 5.5 L/min.
- HF/Rest: ten storage volumes sum to 5800 mL (within floating-point rounding); prescribed diagnostic pump flow 2.0 L/min.

The file contains no HF/Exercise candidate.

These are engineering fixtures labelled as periodic-state candidates, not paper-published initial states. The Healthy 5300 mL fixture is not the target paper's Constant Speed transition state: Section 2.5 says the HF condition is the baseline for all three protocols. The Constant Speed protocol therefore starts from the HF baseline (5800 mL) and reduces V_total by 300 mL. The repository's HF/Rest candidate is at 2.0 L/min, whereas the target HF/Rest transition starts from a reference mean of 4.5 L/min before ramping down. Therefore neither existing fixture is established as the correct pre-transition state at t=60 s.

The current audit also records that short attempts to obtain initial states at 4.5 L/min and 2.5 L/min from the scaled fixture encountered storage-domain failures before convergence. Those attempts were not exhaustive, but they are sufficient to reject the assumption that the existing fixture is already validated for those initial conditions.

The candidate JSON does not itself record a cycle-return residual, a convergence tolerance, or a stability test. A candidate's total-volume sum and a short smoke integration are not proof of a periodic orbit.

## 4. Required pre-transition initial-state protocol

The next initial-state work should be performed independently for each baseline scenario.

### Step A — Freeze the baseline parameterization

Create a source-traceable baseline parameter set before attempting a periodic orbit:

- Target-human values explicitly stated in the 2022 paper.
- Model-lineage values from Lim et al. with their original animal/device context.
- Values inherited from the selected legacy CVS kernel.
- Unknown values that remain explicit assumptions.

Do not silently replace target-human unknowns with canine/pig values.

### Step B — Represent total blood volume as a model parameter

Before solving the final transition, implement or validate a CVS parameterization in which V_total is explicit and the compartment volumes remain consistent with the model's pressure-volume relations and volume constraint.

The proportional external sink can remain as a labelled diagnostic option for regression comparisons, but must not be the default scientific interpretation of the paper's V_total schedule.

Do not automatically alter V0,sv or every V0 parameter when V_total changes. The source documents parameter dependencies but does not specify the exact target-human allocation rule. That rule needs to be recovered from the selected CVS model source or justified as a separate, sensitivity-tested assumption.

### Step C — Solve a periodic orbit at the pre-transition condition

For a fixed baseline scenario, define the one-cycle return map:

    F(x0) = Phi_T(x0) - x0

where Phi_T integrates the complete dynamic state through one cardiac period T under fixed baseline parameters and fixed baseline actuation.

Solve F(x0)=0 using a constrained numerical method. Include all dynamic states in the return map; for the coupled model this includes CVS storage/valve states and pump states, not only the ten compartment volumes.

A candidate is accepted only when all checks pass:

1. Return-map residual is below a declared, scale-aware tolerance.
2. Compartment volumes remain positive throughout the cycle.
3. Valve flows respect their one-way constraints.
4. Pump flow respects the explicitly selected protocol limits.
5. The sum of compartment volumes matches the active V_total constraint within a declared tolerance.
6. Cycle-integrated mass balance closes.
7. Hemodynamic waveforms remain in a defensible physiological range.
8. Repeating another cycle does not reveal material drift; periodic stability is assessed separately from mere numerical convergence.

Because valve active-set events make the system nonsmooth, the solver and residual checks must be tested around event transitions. A solver success flag alone is insufficient.

### Step D — Propagate the baseline to t=60 s

Once a valid periodic state is obtained, use it as the initial state of the pre-transition baseline and propagate the system to t=60 s under unchanged baseline parameters. Confirm that the system remains on the same periodic orbit.

Do not initialize the post-transition condition independently and do not reset state at t=60 s.

### Step E — Apply the 60–70 s transition continuously

At t=60 s, apply the paper's time-varying parameter/reference schedule while preserving state continuity:

- HF/Rest: V_total schedule and reference-mean ramp.
- HF/Exercise: contractility and systemic-resistance schedules plus reference-mean ramp.
- Constant speed: V_total reduction with the controller disabled.

Maintain separate protocol variants for the 2.0 versus 2.5 L/min lower-flow conflict and for the exercise reference interpretation. Do not merge these alternatives into a single undocumented default.

## 5. Scenario-specific initial-state requirements

| Scenario | Baseline CVS parameters | Pre-transition requirement | Current candidate status |
|---|---|---|---|
| Constant Speed (HF baseline) | V_total 5800 mL; HF Table 3 parameters | Valid HF-baseline periodic state at the selected constant pump speed; V_total then changes to 5500 mL over 60–70 s | Existing 5300 mL Healthy fixture is not the target transition state; no certified HF-baseline candidate |
| HF / Rest | V_total 5800 mL; HF Table 3 parameters | Pre-transition state consistent with the initial 4.5 L/min reference mean and actual baseline plant operation | Existing 2.0 L/min fixture is not established as the transition initial state |
| HF / Exercise | V_total 5800 mL; HF Table 3 parameters before the 60–70 s change | Pre-transition state consistent with the 2.5 L/min reference-mean interpretation; retain 3.0 -> 3.0 results-text alternative | No candidate in current smoke JSON |

The reference mean is not itself a measured or guaranteed actual pump flow. The closed-loop plant must establish the actual operating point; this distinction is especially important while the estimator and PWM-to-voltage map remain provisional.

The direct V1.0.15 runtime audit is recorded in reports/V1_0_15_RUNTIME_PARAMETER_AUDIT.md. It confirms that scenario_protocol() returns V_total_ml but pressure_state() and volume_rhs() do not consume it; the actual total-volume change is applied only by the separate proportional external sink. The target paper's Section 2.5 also explicitly identifies HF as the baseline for all three protocols.

## 6. Consequences for parameter fitting

The Lim 2010/2012 lineage identifies V_total and unstressed volumes as coupled, influential quantities. The existing MBS V1.0.20 audit also found weak identifiability for some vascular parameter splits.

Therefore:

- Do not fit V_total and all unstressed-volume parameters freely from the limited Table 4 summaries.
- Keep poorly identifiable parameter combinations fixed or constrained by traceable priors until additional observations are available.
- Do not tune motor/pump coefficients to compensate for an invalid CVS initial state.
- Recompute the periodic orbit after each material baseline parameter perturbation before evaluating transition residuals.
- Report parameter provenance and uncertainty alongside any fitted value.

## 7. Decisions from this audit

1. The proportional external volume sink is retained only as a documented engineering approximation, not as a confirmed reproduction of the paper's V_total mechanism.
2. The next scientific implementation task is to make V_total an explicit, mass-consistent CVS parameter and compare it with the existing sink approximation.
3. The existing Healthy and HF/Rest candidate fixtures remain useful regression fixtures but are not certified transition initial states.
4. HF/Exercise needs its own baseline periodic-state search.
5. No motor, pump, ARX, Kalman, FIS or PWM parameter should be tuned against transition runs until the initial-state and V_total issues are resolved.

## 8. Immediate next actions

1. Recover the exact V_total, unstressed-volume, and compartment-volume convention from the selected CVS source lineage or original Simulink implementation (the V1.0.15 runtime audit is in reports/V1_0_15_RUNTIME_PARAMETER_AUDIT.md).
2. Document the mapping from the target paper's Table 3 parameters to the legacy CVS parameter names.
3. Implement a separate, opt-in V_total-parameter transition path only after the source mapping is verified.
4. Build a reproducible periodic-orbit solver with residual, positivity, mass-balance, and cycle-stability diagnostics.
5. Generate and archive separate Healthy, HF/Rest, and HF/Exercise baseline states with provenance and validation metrics.
6. Re-run the 60–70 s transitions only after those gates pass.

## Evidence boundaries

- Target-paper statements are separated from Lim model-lineage findings.
- The 2012 Lim model is based on five canine experiments; its parameter values are not target-human defaults.
- The 2010 Lim model is based on two healthy pigs; its parameter values are not target-human defaults.
- The 2022 article does not publish the ten state-wise initial volumes or a complete allocation rule for V_total changes.
- No new physiological accuracy claim is made by this audit.


## 9. Additional source-lineage evidence recovered from Lim 2010/2012

The original V1.0.21 Core archive has now been recovered from the self-contained Notebook payload, its archive and 90-file manifest hashes have been verified, and its package QA was re-executed with 199/199 checks passing. See `reports/MBS_V1_0_21_CORE_RECOVERY_AUDIT.md`.

A fresh review of the accessible full text of Lim et al. (2010) and Lim et al. (2012) sharpens the interpretation:

### Lim et al. (2010)

The 2010 model defines compartment pressure through the pressure-volume relation:

```
P_i = E_i * (V_i - V0_i) + P_e,i
```

The authors report that V_total and the circulation's unstressed volumes are highly sensitive and explicitly state that V0 terms, systemic venous elastance and systemic venous resistance were not optimized because of their dependencies with V_total. This is direct evidence of parameter confounding; V_total must not be treated as interchangeable with an arbitrary proportional rescaling of all state volumes.

### Lim et al. (2012)

The 2012 study states that H5, H6 and H7 shared the same parameter values except V_total. It also states that V_total was modified to simulate exsanguination and volume loading. In Table A3, the systemic venous unstressed volume V0,sv is reported as the same value across H5–H7 for each animal, while V_total differs. This supports holding V0,sv fixed across those preload conditions in the Lim lineage, rather than automatically changing it with V_total.

These are model-lineage findings from pig/canine experiments. They are not direct target-human calibration data.

### What is now supported, and what remains unknown

Supported:
- V_total is a model-level circulatory-volume parameter, distinct from a time-varying proportional sink in the ten ODE states.
- The Lim lineage varies V_total while holding other parameter values fixed across H5–H7.
- V0 and V_total are coupled in parameter identification; they should not be freely or independently retuned from sparse target summary data.
- The selected MBS runtime uses V0 in pressure-volume relations, validates the initial sum against expected V_total, and applies the 60–70 s change through a separate proportional source/sink.

Still not recovered:
- The exact original Simulink implementation step that maps a time-varying V_total parameter to the ten compartment states during a transition.
- The target-human compartment-wise allocation or redistribution rule for the 2022 60–70 s protocols.
- Evidence that the proportional source/sink is the same mechanism used in the target authors' Simulink implementation.

Therefore the proportional sink remains a labelled diagnostic approximation. The next scientific step is to recover the original Simulink mapping or build a separately labelled, constrained state-redistribution method with sensitivity analysis. Do not silently change V0 parameters or redistribute all compartments proportionally and call it the target-paper method.

## 10. External-volume accounting implementation

The coupled integrator now carries an internal signed transfer ledger without changing the public 16-state (or optional 17-state dynamic-suction) model contract:

- Positive `external_reservoir_transfer_ml`: volume removed from the CVS.
- Negative value: volume supplied to the CVS.
- The extended mass check is `sum(CVS storage volumes) + signed external transfer - initial CVS total`.

This is bookkeeping only. It is not a new physical pressure compartment and does not assert which anatomical compartment or external device exchanges the blood. The existing proportional distribution remains explicitly labelled as an assumption. The sampled closed-loop runner accumulates this transfer across controller samples, reports the extended mass-balance error and preserves the last valid state if a later active-set segment fails.

For piecewise volume schedules, callers can pass exact transition breakpoints to `integrate_coupled`; the solver restarts at those times while preserving the full state and transfer ledger. This avoids numerically stepping across a discontinuous source/sink rate.

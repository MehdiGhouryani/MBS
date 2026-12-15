# Target paper scenario evidence

Source: Bakouri et al. (2022), Applied Sciences 12(22), 11537.

## Baseline parameter sets

| Parameter | Healthy | Heart failure |
|---|---:|---:|
| Total blood volume (mL) | 5300 | 5800 |
| LV end-systolic elastance (mmHg/mL) | 3.54 | 0.71 |
| RV end-systolic elastance (mmHg/mL) | 1.75 | 0.53 |
| Systemic arterial resistance (mmHg·s/mL) | 0.74 | 1.11 |

## Table 4 comparison targets

| Scenario | P_la (mmHg) | P_ao (mmHg) | P_lv (mmHg) | Qp (L/min) |
|---|---:|---:|---:|---:|
| Healthy | 25 | 120 | 120 | 5.5 |
| HF/Rest | 15 | 100 | 95 | 2.0 |
| HF/Exercise | 10 | 80 | 80 | 2.8 |

Pressure-statistic convention is unresolved; the model should report cycle mean,
minimum, maximum, peak, and whether the Table 4 value lies in the cycle range.

## Scenario changes described in Section 2.5

Section 2.5 explicitly states that the HF condition in Table 3 is the baseline of the system and that Ees_lv, Ees_rv, R_sa and V_total are varied to generate the scenarios. Accordingly, the three transition protocols below start from the HF baseline (V_total=5800 mL), not the Healthy Table 3 row.

- Constant-speed scenario: reduce total blood volume from 5800 to 5500 mL (300 mL) over the transition; controller disabled and rotor speed fixed. Retain pump flow as an output.
- HF/Rest: reduce total blood volume by 50% (5800 to 2900 mL) over the transition.
- HF/Exercise: increase LV and RV contractility by 20% and reduce systemic
  arterial resistance by 50% relative to HF baseline.
- Transition interval: 60–70 s.
- Reference-flow amplitude: 4 L/min in the sinusoidal protocols.

## Explicit source conflicts

1. Methods state a 2.5 L/min minimum pump flow, while HF/Rest results and
   Table 4 report 2.0 L/min. MBS keeps the lower limit configurable.
2. Methods describe the HF/Exercise reference mean changing from 2.5 to
   3.0 L/min, while the results text appears to state 3.0 to 3.0 L/min.
   Both interpretations must remain explicit until the original trace resolves it.
3. Table 4 does not specify whether pressure values are cycle means, peaks,
   or another statistic.
4. §3.1 describes constant pump flow, then describes a flow reduction. Use fixed rotor speed from §2.5 as the protocol definition and retain the wording conflict in the evidence register.
5. The article does not publish state-wise initial compartment volumes.

The Healthy row in Table 3/4 remains a separate baseline/reference comparison; it must not be silently used as the pre-transition state for the Constant Speed protocol. The 5300 mL Healthy state in config/poincare_candidates_v1_0_19_smoke.json is a software smoke fixture, not a certified Constant Speed initial state.

The direct V1.0.15 code audit is recorded in reports/V1_0_15_RUNTIME_PARAMETER_AUDIT.md. It finds that the runtime scenario dictionary contains V_total_ml, but pressure_state() and volume_rhs() do not consume it; the actual volume change is applied through a separate proportional external sink.

The machine-readable source snapshot is config/target_paper_scenarios_v1_0_17.json.
It preserves the V1.0.17 benchmark comparison policy and does not make the
prescribed-flow benchmark equivalent to the coupled dynamic pump simulation.


## Sinusoidal reference phase and cycle period

Equation (13) is Qr = alpha + beta sin(2*pi*t/T + phi), and Figure 4
describes a phase shift relative to elastance. Section 2.5 writes the
scenario references as sin(2*pi*t/T) without an explicit phi value.

The archived V1.0.21 model schedule uses T=0.8 s (75 beats/min) and phi=0.
MBS exposes both T and phi as explicit arguments to reference_flow_lpm.
These defaults reproduce the legacy schedule, but they are not claimed as
numerically specified target-paper values. The phase should be refined against
Figure 4 and the Qr waveforms in Figures 6–7.


## Table 3 runtime parameter crosswalk

The four target values are now mapped to the selected CVS runtime in
`paper/TABLE3_RUNTIME_PARAMETER_CROSSWALK.md`.

- (E_{es,lv}): wired to `plant.base_cardiac["lv"]["Ees"]`.
- (E_{es,rv}): wired to `plant.base_cardiac["rv"]["Ees"]`.
- (R_{sa}): wired to `plant.base_resistances["R_sa"]`.
- (V_{total}): retained as metadata; the selected kernel does not consume it
  in `pressure_state()` or `volume_rhs()`.

The new `load_target_table3_baseline()` factory builds isolated Healthy and
HF plant instances using the exact three active Table 3 parameters. It returns
(V_{total}) separately and explicitly marks it as not applied to the CVS
runtime. The Healthy row remains a separate reference condition; Section 2.5
uses the HF row as the baseline for all three transition protocols.

The factory validates parameter ownership and runtime wiring only. It does
not create paper-published initial volumes or resolve the target (V_{total})
compartment-allocation mechanism.

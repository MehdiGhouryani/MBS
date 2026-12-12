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

- Constant-speed scenario: reduce total blood volume by 300 mL over the transition.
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
4. The article does not publish state-wise initial compartment volumes.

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

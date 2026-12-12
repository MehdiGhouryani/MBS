# Related estimator sources and boundaries

This note separates estimator evidence from the target paper from related
publications. Related controllers and numerical parameters must not be
silently substituted for the 2022 Fuzzy-PI reconstruction.

## Target paper

Bakouri et al., *In Silico Evaluation of a Physiological Controller for a
Rotary Blood Pump Based on a Sensorless Estimator*, Applied Sciences 12(22),
11537 (2022), DOI: 10.3390/app122211537.

The target article describes a dynamic estimator of average pump flow based
on PWM signals. It reports estimator tracking error around 0.25 L/min and
provides target-scenario Qhat-versus-Qp regression metrics:

- HF/Rest: slope 1.13, MAE 0.2637 L/min, R² 0.9949.
- HF/Exercise: slope 1.12, MAE 0.2430 L/min, R² 0.981.

The target article does not publish the fitted ARX coefficients, ARX orders,
delays, sampling interval, or the A/B/C/Kf matrices needed to reproduce the
state-estimator equations numerically.

## Supporting two-stage ARX architecture

Bakouri et al., *Evaluation of an advanced model reference sliding mode
control method for cardiac assist device using a numerical model*, IET Systems
Biology 12(2), 68–72 (2018), DOI: 10.1049/iet-syb.2017.0052.

Section 2.2 describes a two-ARX estimator architecture:

1. First ARX: average pulsatility index of rotor speed related to average PWM.
2. Second ARX: average pump flow estimated from the intermediate pulsatility
   signal.

The article says detailed model/parameter values are available in its
reference [15], Bakouri et al. (2014), *A Sliding Mode-Based Starling-Like
Controller for Implantable Rotary Blood Pumps*, Artificial Organs 38(7),
587–593, DOI: 10.1111/aor.12223.

The accessible 2014 abstract supports a linear relationship between estimated
mean pump flow and pump-flow pulsatility, but does not provide the numerical
ARX coefficient set. The 2018 article's controller is sliding-mode control,
not the target paper's Fuzzy-PI controller. Its controller equations and
scenario settings are not imported into the target reconstruction.

The 2018 article's Table 1 reports secondary validation values:

| Condition | Actual mean flow | Estimated mean flow |
|---|---:|---:|
| Normal | 4.50 L/min | 4.95 L/min |
| Preload | 3.40 L/min | 3.65 L/min |
| Afterload | 5.05 L/min | 5.52 L/min |

These are useful secondary estimator benchmarks, not target-paper scenario
values and not fitted coefficients.

## Earlier sensorless pump-model source

Choi et al., *A Sensorless Approach to Control of a Turbodynamic Left
Ventricular Assist System*, IEEE Transactions on Control Systems Technology
9(3), 473–482 (2001).

This paper estimates pump flow from motor current and rotor speed using an
empirical pump/motor model and describes a separate pulsatility-based fuzzy
controller whose output is rotor-speed change. It is useful background for
sensorless pump modelling, but its pump, signal definitions, fuzzy rule set,
and speed controller are not the target 2022 PWM/flow-reference Fuzzy-PI
controller.

## Implementation policy in MBS

- The two-stage ARX cascade is an evidence-backed architecture option.
- The repository's RLS update is a generic optional identification/adaptation
  algorithm; the sources reviewed do not establish that it is the target
  paper's exact coefficient-identification method.
- Coefficients, orders, delays, sample time, and observer matrices remain
  explicit inputs. No synthetic test coefficients are target parameters.
- The target paper's Table 2 Fuzzy rule base is implemented separately from
  the related papers' different fuzzy/SMC controllers.

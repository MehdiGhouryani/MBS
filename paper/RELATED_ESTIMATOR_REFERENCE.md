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


## Direct predecessor cited by the target paper: 2015 Electronics Letters

Bakouri, Savkin and Alomari, *Nonlinear modelling and control of left
ventricular assist device*, Electronics Letters 51(8), 613–615 (2015),
DOI: 10.1049/el.2014.4330. This is reference [20] in the 2022 target paper.

The 2015 paper explicitly describes the same two-stage sensorless estimator
architecture:

- Input: measured PWM.
- ARX stage 1: estimate pump-speed pulsatility index PIv.
- ARX stage 2: estimate average pump flow Qest using PIv.
- State vector: q = [q1, q2]^T = [PIv, Qest]^T.
- State model: q(k+1) = A q(k) + deltaA q(k) + B u(k) + zeta(k), y(k) = C q(k).

It states that the detailed model equations are in its reference [3], the 2013
ASCC paper *Feasible approach to control the operation of implantable rotary
blood pumps for heart failure patients*, DOI: 10.1109/ASCC.2013.6606105.
The accessible 2015 text does not expose the numerical A/B/C matrices, ARX
orders, delays, coefficients, or sample interval.

The 2015 paper's secondary validation reports a linear regression
Qest = Qmeas + 0.38 L/min, R² = 0.9955 and mean absolute error 0.3896 L/min.
These are predecessor-paper results, not target 2022 results and not fitted
coefficients for MBS.

Its controller is pole-placement sliding-mode control (PPSMC), and its
exercise protocol/reference values differ from the target 2022 Fuzzy-PI
paper. Only the estimator architecture/state definitions are used here;
its controller and scenario schedule are not imported.


## Earlier 2009 dynamic pulsatile-flow estimator (separate model)

AlOmari et al., *A Dynamical Model for Pulsatile Flow Estimation in a Left
Ventricular Assist Device*, BIOSIGNALS 2009, DOI: 10.5220/0001775604020405.

This earlier estimator is not the target 2022 two-stage PWM -> PIv -> Qest
model. Its input is a static estimate f(VI, omega, HCT), using motor power,
rotor speed and hematocrit, followed by a stable dynamic ARX filter:

- Analysis sampling rate: 50 Hz (mock-loop recordings were downsampled from 4 kHz).
- ARX output order n=3, input order m=2.
- Published coefficients: a0=1, a1=-2.25, a2=1.49, a3=-0.24,
  b1=0.27, b2=-0.25.
- Equivalent recursive coefficients for the repository regressor ordering:
  [1.98, -1.24, 0.24, 0.27, -0.25].
- Stability requirement: all poles inside the unit circle.
- Steady-state requirement: Qest_ss=f_ss.

The published model reports mock-loop R²=0.957 and MAE=0.364 L/min, and
ex-vivo pig R²=0.902 and MAE=0.317 L/min. The static-map coefficients
(a,b,c,d,e,p) are not numerically specified in the accessible source extract
and depend on hematocrit.

MBS stores these coefficients only as a secondary ARX regression benchmark
and tests stability and unity DC gain. They are not substituted for the target
paper's PWM -> PIv -> Qest estimator.


## 2014 thesis: full two-stage ARX and state-space structure

Bakouri, *Sensorless Physiological Control of Implantable Rotary Blood Pumps
for Heart Failure Patients Using Modern Control Techniques*, arXiv:1405.2419
(2014), Chapter 2.

The thesis gives details that are absent from the 2015 short paper:

- Stage 1: average PWM -> average pump-speed pulsatility index (PI_\omega).
- Stage 2: estimated (PI_\omega) -> average pump flow (\bar Q_p).
- Both ARX models use the best reported order (n=m=1) and delays (l=q=1).
- RLS with a constant forgetting factor tracks time-varying coefficients.
- The signals are averaged over 10-second windows. Raw data were recorded at
  150 Hz; the text says they would be downsampled to 50 Hz in future work.
- The state vector is (q=[PI_\omega,\bar Q_p]^T), with

[
A(k)=\begin{bmatrix}-a(k)&0\\d(k)&-c(k)\end{bmatrix},\quad
B(k)=\begin{bmatrix}b(k)\\0\end{bmatrix},\quad
C=\begin{bmatrix}0&1\end{bmatrix}.
]

The thesis does not publish a fixed numeric set of (a,b,c,d) values; they
are time-varying RLS estimates. MBS now builds these matrices from explicit
coefficient inputs and has a time-varying fixed-gain observer. No coefficient
values are fabricated.

### Kalman equation-form discrepancy

The thesis prints (K_f=PC^TR^{-1}) and the algebraic Riccati equation
(AP+PA^T-PC^TR^{-1}CP+Q=0) (Eq. 4.18–4.19), which is the continuous-time
ARE form, while the state model is written as a discrete-time
(q(k+1)=Aq(k)+Bu(k)) system. This is a source-level formulation mismatch.
The target 2022 article does not provide numerical (Q/R/K_f) or resolve
this distinction. MBS's discrete DARE solver remains a generic discrete-time
option, not a claimed reproduction of the thesis's printed ARE.


MBS also provides `BlockAverager(sample_period_s, window_duration_s)` to
reproduce the thesis's non-overlapping 10-second signal averages. The input
sample period is required explicitly; the utility is not wired into the
real-time controller until the source's online sampling interpretation is
resolved.


## Directly cited 2015 predecessor: two-stage PWM estimator

Bakouri, Savkin and Alomari, *Nonlinear Modelling and Control of Left
Ventricular Assist Device*, Electronics Letters 51(8), 613–615 (2015),
DOI: 10.1049/el.2014.4330. This is reference [20] in the target 2022 paper.

The 2015 article explicitly describes the estimator structure:
- Input: PWM voltage signal.
- ARX stage 1: PWM -> pump-speed pulsatility index PI_omega.
- ARX stage 2: PI_omega -> estimated average pump flow Q_est.
- State vector: q=[PI_omega, Q_est]^T.
- State model: q(k+1)=Aq(k)+deltaA*q(k)+B*u(k)+zeta(k), y(k)=Cq(k).
- The time-varying term deltaA represents parameter variation. The article says the detailed ARX equations are in its reference [3]; it does not publish the numeric RLS/ARX coefficients in the three-page Letter.

The 2015 study reports a linear-regression fit Q_est = Q_meas + 0.38 L/min,
R-squared 0.9955 and MAE 0.3896 L/min. Its control algorithm is a pole-
placement sliding-mode controller (PPSMC), not the Fuzzy-PI controller used
in the 2022 target paper.

The 2015 reference-flow equation is Q_pr = alpha + beta*sin(2*pi*t/T + phi)
with the explicit condition alpha > beta. Its examples use:
- Rest: alpha=4.0, beta=2.7 L/min.
- Exercise: alpha=5.5, beta=2.7 L/min.
The exercise transition changes R_sa by -50%, E_es,lv and E_es,rv by +20%,
and V_0,sv by +500 mL. The pump speed rises from about 2900 to 3400 rpm.

This is a direct methodological predecessor, not a replacement for the 2022
target's scenario values or Fuzzy-PI control law. However, its alpha>beta
condition is inconsistent with the target 2022 paper's printed amplitude
4 L/min when the final means are 2.0 L/min (HF/Rest) or 3.0 L/min
(HF/Exercise). That cross-paper inconsistency strengthens the need to resolve
the target equation from the authors' original model or data; it does not
prove that beta should be 2.7, 0.4, or any other value in the 2022 study.

## Kalman extension is not in the 2015 Letter

The directly cited 2015 paper gives the time-varying two-stage ARX state
model but does not specify a Kalman correction, Q/R covariances or K_f.
The target 2022 paper adds a Kalman-gain observer equation but does not
publish those numerical values or a precise online measurement definition.
MBS therefore keeps the Kalman observer as a separate tested utility; it
does not invent a measurement signal or silently wire a flow-sensor correction
into the sensorless loop.


## Related 2019 state-space estimator and full-state-feedback controller

Bakouri, *Flow Pulsatility of Heart Pump: State Space Modeling and Control*,
Journal of Engineering and Applied Sciences 6(1), May 2019.

This is a related follow-on study, not the target 2022 Fuzzy-PI/PWM estimator.
It uses a different input and identification method:
- Estimator input: pulsatility index of motor current (PI_I), not PWM.
- Data: dog experiments.
- Identification: 4SID state-space structure with a constant forgetting
  factor of 0.98.
- Output: mean pulsatile pump flow Qp.
- Reported Table 1 results:
  - 2900 rpm: R²=0.9955, slope=1, MAE=0.0863 L/min.
  - 2100 rpm: R²=0.9955, slope=1, MAE=0.1418 L/min.
- Full-state-feedback gain: K=[0.1154, 0.2249].
- Reference parameters: alpha=0.9902, delta=2.372; the article explicitly
  prints delta>alpha.
- Reported safe estimated-flow range: 3.35–5.2 L/min.
- HF/rest: total blood volume decreases by 500 mL, heart rate change -10 bpm,
  pump speed about 2850→1800 rpm.
- Exercise: total blood volume increases by 500 mL, Ees increases by 20%,
  systemic peripheral resistance decreases by 15%, heart rate change +30 bpm,
  pump speed about 2850→3400 rpm.

The 2019 paper's printed reference condition delta>alpha contrasts with the
2015 Letter's examples where alpha>beta. Its numerical reference parameters
also produce a negative mathematical minimum, while its reported actual
estimated pump flow remains within 3.35–5.2 L/min. This is evidence that
related studies may treat the sinusoidal reference as a controller demand
rather than an actuator-realizable flow trajectory, but the exact signal
semantics and saturation are not fully specified in the 2019 text.

Do not transfer its 4SID coefficients, forgetting factor, state-feedback
gain, 500 mL volume changes, or flow limits into the 2022 target simulation.
It is a separate reference benchmark and a useful clue for interpreting
reference-flow saturation.

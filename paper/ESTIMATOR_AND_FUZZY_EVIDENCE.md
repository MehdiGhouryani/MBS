# Estimator and Fuzzy-PI — source evidence

## Target article: Bakouri et al. (2022), Applied Sciences 12(22), 11537

### Flow estimator

Section 2.2 states that the estimator is empirical, sensorless and dynamic, was developed from continuous dog data, and uses two ARX models. The target article then gives a state-estimator form with a Kalman gain:

    x_hat(k+1) = A*x_hat(k) + B*u(k) + Kf*(y(k) - C*x_hat(k))
    y_hat(k)   = C*x_hat(k)

The output is described as estimated average pump flow Q_hat_est. The article does not publish the numerical A, B, C, Kf matrices or the underlying ARX coefficients.

### Related estimator architecture (cross-reference only)

A related 2022 paper by the same research group, Mathematics 10(5), 731, Section 2.2, describes two time-varying SISO ARX stages in series:
1. PWM -> pulsatility index of rotor speed (PI_omega).
2. PI_omega -> pulsatile pump flow (Qp).

It states that recursive least squares (RLS) is used to estimate time-varying model coefficients. This provides a useful architectural cross-reference to the target paper's two-ARX statement, but the Mathematics paper evaluates a different H-infinity / Starling-like controller. Its controller must not be substituted for the target paper's Fuzzy-PI controller.

The related paper also does not supply the complete numeric coefficient trajectories, model orders, delays, sampling interval, or the target paper's Kalman matrices. These remain unresolved.

## Target article: Fuzzy-PI controller

The target article provides:
- Error: err(k) = Qr(k) - Q_hat_est(k)
- Error difference: delta_err(k) = err(k) - err(k-1)
- PI increment: delta_u_PWM(k) = Kp*delta_err(k) + Ki*err(k)
- PWM update: u_PWM(k+1) = u_PWM(k) + delta_u_PWM(k)
- Kp = 0.66 and Ki = 2.20.
- Seven linguistic sets: NG3, NG2, NG1, Z, PO1, PO2, PO3.
- Mamdani min/max inference and Center-of-Area defuzzification.
- A 7x7 rule table (Table 2):

| err  delta_err | NG3 | NG2 | NG1 | Z | PO1 | PO2 | PO3 |
|---|---|---|---|---|---|---|---|
| NG3 | NG3 | NG3 | NG3 | NG2 | NG1 | NG1 | Z |
| NG2 | NG3 | NG3 | NG2 | NG1 | NG1 | Z | PO1 |
| NG1 | NG3 | NG2 | NG1 | NG1 | Z | PO1 | PO1 |
| Z | NG2 | NG1 | NG1 | Z | PO1 | PO1 | PO2 |
| PO1 | NG1 | NG1 | Z | PO1 | PO1 | PO2 | PO3 |
| PO2 | NG1 | Z | PO1 | PO1 | PO2 | PO3 | PO3 |
| PO3 | Z | PO1 | PO1 | PO2 | PO3 | PO3 | PO3 |

Figure 3 shows seven asymmetric triangular/shoulder membership functions. The plotted universes are approximately:
- error: -10 to 10
- delta error: -0.05 to 0.05
- output: -1 to 1

The article does not tabulate the membership-function vertices or provide a MATLAB FIS file. Exact vertices therefore require traceable digitization of Figure 3; visual approximations must be labeled as such and must not be presented as exact published parameters.

## Implementation policy

- Preserve the distinction between target-paper statements and related-paper architectural clues.
- Do not invent ARX coefficients, model orders, delays, sampling interval, Kalman matrices, or membership vertices.
- Implement generic estimator/controller components with explicit parameter inputs first.
- Only claim target-paper reproduction after the relevant parameterization is supported and the closed loop is validated.

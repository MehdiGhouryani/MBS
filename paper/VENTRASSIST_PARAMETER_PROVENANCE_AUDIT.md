# VentrAssist Motor and Pump Parameter Provenance Audit

Date: 2026-12-12

## Purpose

Separate target-paper equations and target-identified parameters from related VentrAssist device data. The goal is to accelerate the coupled model without silently promoting another study's operating point or fitted coefficients into target-human defaults.

## 1. Target 2022 paper

Bakouri et al. (2022), Section 2.2, identifies the pump as a VentrAssist centrifugal pump and gives three equations:

- Motor winding: v = k*omega + R*I + L*dI/dt.
- Electromagnetic torque: T = J*domega/dt + a*Q^2*omega + b*Q*omega^2 + c*omega + d*omega^3.
- Hydraulic pump head: DeltaP = e + f*Q^3 + g*omega^2.

The article states that a, b, c and d were obtained by least-squares fitting to steady-flow experimental data, and describes e, f and g as constants. It does not publish their numerical values, J, or a complete PWM-to-terminal-voltage map.

Target article: https://doi.org/10.3390/app122211537

## 2. Same model equations in the 2018 VentrAssist-related study

Ahmad Bakir et al. (2018), *A Multiphysics Biventricular Cardiac Model: Simulations With a Left-Ventricular Assist Device*, explicitly states that its LVAD model was developed by Lim et al. (2010). Its Equations (25)–(30) reproduce the same three-component model structure: motor electrical dynamics, torque transfer, hydraulic head, pump-flow dynamics and flow-dependent pump resistance.

The 2018 study reports the following related-model operating points:

| Operating condition | Pump speed | Baseline pump flow | Peak pump flow | Baseline current | Peak current |
|---|---:|---:|---:|---:|---:|
| Low-speed LVAD | 2100 RPM | 2.2 L/min | 6.2 L/min | 0.35 A | 0.57 A |
| Increased-speed LVAD | 3150 RPM | 7.0 L/min | about 9 L/min | 1.2 A | 1.5 A |

These are results from a different dilated-heart finite-element model with a proportional pump-speed controller. They are useful as related-device plausibility envelopes, not as target 2022 Table 4 values or target controller settings.

Source: https://doi.org/10.3389/fphys.2018.01259

## 3. Motor electrical convention crosswalk

The related VentrAssist electrical source profile used by MBS records:

- Winding resistance R = 1.38 ohm.
- Winding inductance L = 0.439 mH.
- Back-EMF coefficient ke = 8.48 mV per electrical rad/s.
- Electrical speed is twice mechanical impeller speed.

The 2018 formulation writes the back-EMF term as -2*ke*omega when omega is mechanical speed. Therefore the equivalent mechanical-speed coefficient is:

    k_emf,mechanical = 2 * 0.00848 = 0.01696 V*s/rad

The 2018 torque relation uses Te = 3*ke*I, giving a related-device torque constant:

    kt = 3 * 0.00848 = 0.02544 N*m/A

This convention mapping is supported for the related VentrAssist motor model. It does not identify the target patient's pump-load coefficients or rotor inertia.

## 4. What cannot be identified from the published operating points alone

The two 2018 operating conditions provide only sparse operating-point information. They cannot uniquely identify:

- Rotor inertia J.
- All four mechanical load coefficients a, b, c and d.
- All three hydraulic head coefficients e, f and g.
- Target 2022 PWM duty-to-terminal-voltage mapping and saturation/anti-windup behavior.

For example, each steady torque point gives one scalar equation:

    3*ke*I = a*Q^2*omega + b*Q*omega^2 + c*omega + d*omega^3

Two operating points cannot uniquely solve four unknown coefficients, even before considering measurement uncertainty and model mismatch.

Likewise, the 2018 paper's speed/current/flow points do not by themselves provide the three hydraulic head coefficients.

## 5. Implementation decision

1. Keep the related VentrAssist R, L, ke and kt values in the explicitly labelled related-device profile.
2. Keep J, a–d and e–g required caller inputs; do not add guessed defaults.
3. Use the 2018 speed/current/flow values only for plausibility checks and sensitivity ranges, with the different heart/controller context stated.
4. Do not fit a–g to the target Table 4 mean/peak summaries alone; the existing identifiability audit shows this inverse problem is underdetermined/ill-conditioned.
5. Continue to mark all synthetic actuator fixtures as software smoke tests only.

## Evidence boundary

- Target 2022 equation structure and parameter-identification statements: Bakouri et al. (2022), Section 2.2.
- Related VentrAssist equation structure and operating points: Ahmad Bakir et al. (2018), Sections 2.2.2, 3.3.2–3.3.3.
- Related-device motor constants: Alonazi et al. (2014) as represented in the existing MBS source crosswalk; they are not target-human calibration values.

No target pump coefficients have been inferred or changed by this audit.


## 6. Electrical polarity/sign convention — do not silently merge

A direct comparison of the two papers exposes a sign-convention difference that must remain explicit:

- The target 2022 paper writes Eq. (1) as `v = k*omega + R*I + L*dI/dt`. The current target RHS implements this convention as `dI/dt = (v - k*omega - R*I)/L`.
- Ahmad Bakir et al. (2018), Eq. (25), prints `V_pump = -2*k_e*omega + R_pump*I + L*dI/dt`; its Eq. (27) prints `T_e = 3*k_e*I`.

The magnitude conversion `2*0.00848 = 0.01696 V*s/rad` is supported by the electrical-speed relation, but it is not by itself a signed, drop-in coefficient for the target 2022 RHS. The 2018 voltage/current polarity convention must be reconciled before using its electrical constants in a target-convention simulation. The existing related profile is opt-in and must not be treated as a target default.

No sign was silently flipped and no target simulation coefficient was changed by this audit.

Sources:
- Target 2022, Section 2.2, Eq. (1): https://doi.org/10.3390/app122211537
- Ahmad Bakir et al. (2018), Section 2.2.2, Eqs. (25) and (27): https://doi.org/10.3389/fphys.2018.01259

# Related VentrAssist pump/cannula evidence

## Directly related source

Lim et al. (2010), *Parameter-Optimized Model of Cardiovascular–Rotary
Blood Pump Interactions*, IEEE Transactions on Biomedical Engineering,
57(2), 254–266. DOI: 10.1109/TBME.2009.2031629.

The paper models the VentrAssist implantable rotary blood pump and its
cardiovascular interaction. It describes flow-dependent cannula resistance,
constant cannula inertance, and a dynamic Starling/suction resistance.

### Values recovered from Table I

| Parameter | Published value | Scope |
|---|---:|---|
| (k_R) | 0.006 mmHg·s²/mL² | Pig 1 and Pig 2 |
| (L_f=L_{in}+L_{out}) | 0.054 mmHg·s²/mL | Pig 1 and Pig 2 |
| (k_{s1}) | 0.5 | Suction model; table unit needs PDF-resolution confirmation |
| (k_{s2}) | -1.3 mL⁻¹ | Suction model |
| (	au_{R_{suc}}) | 0.05 s | Suction model |

The threshold (V_{th}) is defined as the LV volume corresponding to an
end-systolic LV pressure of 5 mmHg; the numeric volume is not reported in the
table and remains a required input.

The same table's healthy CVS values include (T=0.8) s, (V_{total}=5300)
mL, (E_{es,lv}=3.54) mmHg/mL, (E_{es,rv}=1.75) mmHg/mL and
(R_{sa}=0.740) mmHg·s/mL. These match the 2022 target paper's Table 3
healthy baseline, supporting a direct model lineage. They do not prove that
the pig-specific cannula/suction values are the target 2022 patient values.

## Equations

The 2010 paper gives the flow-dependent cannula relation:

[
R_{in}+R_{out}=k_R Q_p
]

so for forward flow the pressure drop is (k_R Q_p^2).

Its suction model is:

[
R_{suc,infty} =
egin{cases}
k_{s1}exp(k_{s2}(V_{lv}-V_{th})), & V_{lv}<V_{th}\
0, & V_{lv}ge V_{th}
end{cases}
]

with first-order dynamics:

[
rac{dR_{suc}}{dt}=
rac{-R_{suc}+R_{suc,infty}}{	au_{R_{suc}}}.
]

MBS implements these relations in `src/mbs/related_pump_models.py` as
standalone, opt-in functions. The current 16-state coupled runner still uses
an explicit constant suction resistance and does not yet integrate (R_{suc})
as a dynamic state. The 2010 equations are therefore available for the next
coupling step but have not been silently inserted into the target simulation.

## Related steady-flow estimator source

Lim et al. (2008), *Noninvasive Average Flow and Differential Pressure
Estimation for an Implantable Rotary Blood Pump Using Dimensional Analysis*,
IEEE Transactions on Biomedical Engineering, 55(8), 2094–2101.
DOI: 10.1109/TBME.2008.919723.

This VentrAssist study estimates average flow from average electrical input
power, rotor speed and viscosity, and estimates pressure head from a
dimensionless pressure-flow relationship. It reports validation over
0.5–8.0 L/min, with flow-estimation MAE 0.20 ± 0.14 L/min and (R^2=0.9848);
pressure-estimation MAE 1.84 ± 1.54 mmHg and (R^2=0.997).

The 2008 method is explicitly a steady-flow estimator. Its discussion says
that pulsatile use must account for fluid inertia, rotor inertia and speed
controller time constants. It is a secondary validation reference, not a
replacement for the target 2022 dynamic motor/pump equations or its PWM→PIv→Qest
estimator.


## 2008 VentrAssist steady-flow estimator

Lim et al. (2008), *Noninvasive Average Flow and Differential Pressure
Estimation for an Implantable Rotary Blood Pump Using Dimensional Analysis*,
IEEE Transactions on Biomedical Engineering, 55(8), 2094–2101,
DOI: 10.1109/TBME.2008.919723.

The article provides these dimensionless relationships:

- (m=0.5067(\mu/\mu_{39\%})+0.4918).
- (d=0.0018+0.001642/(\omega_{39\%}/\omega_d)^2).
- (\Pi'=\Pi/m-d).
- (\Phi=-241.19(\Pi')^2+3.556\Pi'-0.0049).
- (\Psi=-170959\Phi^3+1024\Phi^2-1.7444\Phi+0.1528).

The paper's training/validation domain includes pump flows 0.5–8.0 L/min,
pump speeds 1800–3000 rpm, and glycerol viscosities 2.323, 3.394 and
4.823 mPa·s. It reports flow MAE 0.20 ± 0.14 L/min (R²=0.9848) and
differential-pressure MAE 1.84 ± 1.54 mmHg (R²=0.997).

The article explicitly describes this as a **steady-flow** estimator. It says
pulsatile application must additionally account for fluid inertia, rotor
inertia and speed-controller time constants. The dimensionless coefficient
functions are implemented for independent regression testing, but dimensional
conversion to L/min and mmHg is not exposed yet: the pump geometry and Table II
unit constants have not been verified at sufficient resolution. This model is
not substituted for the target 2022 dynamic motor/pump model.


## Alonazi et al. (2014): VentrAssist motor electrical constants

Alonazi, Lovell and Dokos, *Simulation of Motor Current Waveform as an Index
for Aortic Valve Open-Close Condition During Ventricular Support*, IEEE EMBC
2014, pp. 3013–3016, DOI: 10.1109/EMBC.2014.6944257.

This related VentrAssist model reports:
- Winding resistance R = 1.38 ohm.
- Winding inductance L = 0.439 mH.
- Back-EMF coefficient k_e = 8.48 mV per electrical rad/s.
- Electrical speed omega_e = 2 times mechanical impeller speed.

The current MBS motor equation uses mechanical rotor speed directly. The
corresponding coefficient in that convention is therefore
k_emf = 2 * 0.00848 = 0.01696 V*s/rad. The opt-in helper
related_ventrassist_2014_electrical_reference() returns this profile.

These are device-level values from a related VentrAssist FSI study, not
numerical parameters reported by the target 2022 paper and not a patient-
specific calibration. The target model's torque constant/inertia and the
pump-load coefficients a–d and e–g remain unresolved. The profile is not
installed as a default and should be used only for clearly labelled
sensitivity experiments.


### Back-EMF lower-bound audit

Using the converted mechanical-speed coefficient 0.01696 V*s/rad, the
ideal no-current back-EMF levels at the target paper's reported rotor speeds
are:

| Rotor speed | Back-EMF |
|---:|---:|
| 2100 rpm | 3.730 V |
| 2800 rpm | 4.973 V |
| 2950 rpm | 5.239 V |
| 3500 rpm | 6.216 V |

These are no-load lower bounds: terminal voltage must be higher when winding
current and resistive/inductive drops are present. Consequently, the earlier
4.0 V constant-voltage smoke tests using a synthetic k_emf=0.01 V*s/rad
must not be interpreted as target motor operation. With the related 2014
electrical reference profile, 4.0 V cannot sustain even the 2800–3500 rpm
range in the ideal no-current limit. This strengthens the need to identify
the PWM-to-terminal-voltage map and the target motor constants before
closed-loop waveform comparisons.

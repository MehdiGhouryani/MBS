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

# Next steps

## First complete approximate simulation

1. Add one CLI runner for Constant Speed, HF/Rest and HF/Exercise. Reuse the existing schedules, 16-state integrator, periodic initializer and sampled controller. Start each run from its HF baseline and integrate through the 60–70 s transition to at least 80 s. Keep the Healthy Table 3 benchmark separate.
2. Put provisional pump/motor and PWM settings, estimator coefficients and the V_total transfer rule in an explicit approximation profile with units and provenance. Use fixed rotor speed for Constant Speed and the existing ARX/Fuzzy-PI loop for HF/Rest and HF/Exercise. Record any omitted Kalman correction and document the provisional choices.
3. Run all three protocols before refining individual parameters. Save time series for pump speed, reference/estimated/actual pump flow, pressures and total volume. Print one diagnostic summary per scenario with status, end time, flow/pressure ranges and mass-balance error. Preserve partial traces and report the first failure. The current proportional sink has previously failed near 69.57 s in HF/Rest, so verify this transition first when selecting the approximate transfer rule.
4. Call the same runner from [MBS Paper Simulation](notebooks/MBS_PAPER_SIMULATION.ipynb). Export the traces and compare the paper's available Table 4 statistics and Figure 6/7 trends. Record residuals with the chosen statistic conventions and mark the run as an engineering approximation.

The first milestone is three executable, repeatable transitions with inspectable traces. Source-calibrated reproduction is a separate milestone covering the pump/motor parameters, V_total mapping, estimator/Kalman and PWM settings, and source-based comparison tolerances. See [project status](PROJECT_STATUS.md) and the [previous research backlog](https://github.com/MehdiGhouryani/MBS/blob/e591c24cab2b528550e6163c222b597a88e86dd3/NEXT_STEPS.md).

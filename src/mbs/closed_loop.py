"""Sampled-data closed-loop runner for the MBS CVS–pump–estimator–controller chain.

The estimator receives only the applied PWM command. The true pump-flow state
is never passed to the estimator during inference. The PWM-to-terminal-voltage
mapping is an explicit caller-supplied function because the target article does
not publish its numerical conversion or actuator saturation.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Mapping, Sequence

import numpy as np

from .coupled import (
    CVSPlant,
    CoupledParameters,
    CoupledModelError,
    STATE_SIZE,
    STATE_SIZE_WITH_DYNAMIC_SUCTION,
    _unpack_state,
    integrate_coupled,
)
from .estimator import TwoStageARXFlowEstimator
from .fuzzy import FuzzyPIController
from .related_pump_models import DynamicSuctionParameters


@dataclass(frozen=True)
class ClosedLoopTrace:
    sample_times_s: np.ndarray
    states_at_sample: np.ndarray
    reference_flow_lpm: np.ndarray
    estimated_flow_lpm: np.ndarray
    true_pump_flow_lpm: np.ndarray
    error_lpm: np.ndarray
    pwm_command: np.ndarray
    requested_pwm_command: np.ndarray
    terminal_voltage_v: np.ndarray
    final_time_s: float
    final_state: np.ndarray
    initial_total_volume_ml: float
    final_total_volume_ml: float
    external_reservoir_transfer_ml: float
    extended_mass_balance_error_ml: float
    success: bool
    message: str
    nfev: int


def simulate_sampled_closed_loop(
    plant: CVSPlant,
    physical_parameters: CoupledParameters,
    initial_state: Sequence[float],
    estimator: TwoStageARXFlowEstimator,
    controller: FuzzyPIController,
    reference_flow: Callable[[float], float],
    pwm_to_terminal_voltage: Callable[[float], float],
    t_span: tuple[float, float],
    sample_period_s: float,
    scenario_parameters: Mapping[str, float] | Callable[[float], Mapping[str, float]] | None = None,
    total_volume_rate_ml_s: float | Callable[[float], float] = 0.0,
    total_volume_rate_breakpoints_s: Sequence[float] = (),
    method: str = "RK45",
    rtol: float = 1e-6,
    atol: float = 1e-8,
    pwm_saturation: Callable[[float], float] | None = None,
    dynamic_suction_parameters: DynamicSuctionParameters | None = None,
    max_step_s: float | None = None,
) -> ClosedLoopTrace:
    """Run sampled feedback with zero-order-held terminal voltage.

    Each sample estimates average flow from the previously applied PWM command,
    computes the new Fuzzy-PI command, optionally applies caller-supplied PWM
    saturation/back-calculation, converts applied PWM to terminal voltage, then
    integrates the coupled ODE to the next sample. No target PWM limits are
    assumed; without saturation, the caller asserts the mapping is unsaturated.
    """
    y = np.asarray(initial_state, dtype=float).reshape(-1)
    _unpack_state(y)
    expected_state_size = (
        STATE_SIZE_WITH_DYNAMIC_SUCTION
        if dynamic_suction_parameters is not None else STATE_SIZE
    )
    if y.size != expected_state_size:
        raise CoupledModelError(
            f"dynamic suction mode requires {expected_state_size} initial-state values; got {y.size}"
        )
    t0, tf = map(float, t_span)
    dt = float(sample_period_s)
    if not np.isfinite(t0) or not np.isfinite(tf) or tf <= t0:
        raise CoupledModelError("t_span must be finite and increasing")
    if not np.isfinite(dt) or dt <= 0.0:
        raise CoupledModelError("sample_period_s must be finite and positive")
    if rtol <= 0.0 or atol <= 0.0:
        raise CoupledModelError("solver tolerances must be positive")
    if max_step_s is not None and (not np.isfinite(max_step_s) or max_step_s <= 0.0):
        raise CoupledModelError("max_step_s must be finite and positive when supplied")

    volume_breakpoints = np.asarray(total_volume_rate_breakpoints_s, dtype=float).reshape(-1)
    if np.any(~np.isfinite(volume_breakpoints)) or np.any(np.diff(volume_breakpoints) <= 0.0):
        raise CoupledModelError("total_volume_rate_breakpoints_s must be finite and strictly increasing")
    initial_total_volume = float(np.sum(y[:10]))
    external_reservoir_transfer = 0.0

    times, states = [], []
    q_refs, q_hats, q_true = [], [], []
    errors, pwm_values, requested_pwm_values, voltage_values = [], [], [], []
    nfev = 0
    t = t0
    applied_pwm = float(controller.pwm_command)
    if pwm_saturation is not None:
        applied_pwm = float(pwm_saturation(applied_pwm))
        if not np.isfinite(applied_pwm):
            raise CoupledModelError("pwm_saturation returned a non-finite initial command")
        controller.pwm_command = applied_pwm
    success = True
    message = "sampled closed-loop integration completed"

    while t < tf - 1e-12:
        q_ref = float(reference_flow(t))
        if not np.isfinite(q_ref):
            raise CoupledModelError("reference_flow returned a non-finite value")

        # Sensorless inference: only PWM is provided. Qp is recorded separately
        # for post-run validation and never passed to the estimator/controller.
        _, q_hat = estimator.step(applied_pwm)
        control = controller.step(q_ref, q_hat)
        requested_pwm = float(control.pwm_command)
        applied_pwm = (
            float(pwm_saturation(requested_pwm))
            if pwm_saturation is not None else requested_pwm
        )
        if not np.isfinite(applied_pwm):
            raise CoupledModelError("pwm_saturation returned a non-finite value")
        if pwm_saturation is not None:
            # Back-calculate the controller accumulator to the applied command.
            controller.pwm_command = applied_pwm
        voltage = float(pwm_to_terminal_voltage(applied_pwm))
        if not np.isfinite(voltage):
            raise CoupledModelError("pwm_to_terminal_voltage returned a non-finite value")

        times.append(t)
        states.append(y.copy())
        q_refs.append(q_ref)
        q_hats.append(float(q_hat))
        q_true.append(float(y[13]))
        errors.append(float(q_ref - q_hat))
        pwm_values.append(applied_pwm)
        requested_pwm_values.append(requested_pwm)
        voltage_values.append(voltage)

        t_next = min(tf, t + dt)
        local_breakpoints = volume_breakpoints[
            (volume_breakpoints > t + 1e-12) & (volume_breakpoints < t_next - 1e-12)
        ].tolist()
        sol = integrate_coupled(
            plant, physical_parameters, y, (t, t_next),
            terminal_voltage_v=voltage,
            scenario_parameters=scenario_parameters,
            total_volume_rate_ml_s=total_volume_rate_ml_s,
            total_volume_rate_breakpoints_s=local_breakpoints,
            method=method, rtol=rtol, atol=atol,
            dynamic_suction_parameters=dynamic_suction_parameters,
            max_step_s=max_step_s,
        )
        nfev += int(sol.nfev)
        external_reservoir_transfer += float(sol.external_reservoir_transfer_final_ml)
        if not sol.success or sol.y.shape[1] == 0:
            # If an earlier active-set segment completed before a later segment
            # failed, preserve its last valid state and accumulated volume ledger.
            if sol.y.shape[1] > 0:
                y = sol.y[:, -1].copy()
                t = float(sol.last_valid_time_s)
            success = False
            message = sol.message
            break
        y = sol.y[:, -1].copy()
        t = float(sol.t[-1])
        if t < t_next - 1e-10:
            success = False
            message = "solver stopped before the next controller sample"
            break

    final_total_volume = float(np.sum(y[:10]))
    extended_mass_error = final_total_volume + external_reservoir_transfer - initial_total_volume
    return ClosedLoopTrace(
        sample_times_s=np.asarray(times, dtype=float),
        states_at_sample=np.asarray(states, dtype=float).reshape((-1, y.size)),
        reference_flow_lpm=np.asarray(q_refs, dtype=float),
        estimated_flow_lpm=np.asarray(q_hats, dtype=float),
        true_pump_flow_lpm=np.asarray(q_true, dtype=float),
        error_lpm=np.asarray(errors, dtype=float),
        pwm_command=np.asarray(pwm_values, dtype=float),
        requested_pwm_command=np.asarray(requested_pwm_values, dtype=float),
        terminal_voltage_v=np.asarray(voltage_values, dtype=float),
        final_time_s=t,
        final_state=y,
        initial_total_volume_ml=initial_total_volume,
        final_total_volume_ml=final_total_volume,
        external_reservoir_transfer_ml=external_reservoir_transfer,
        extended_mass_balance_error_ml=float(extended_mass_error),
        success=success,
        message=message,
        nfev=nfev,
    )

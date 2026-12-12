"""Poincare initializer for the fully coupled CVS–motor–pump model.

This solver iterates the complete 16-state return map. It requires every
unidentified motor, pump, cannula and actuator parameter from the caller.
It does not invent target-paper coefficients or treat a synthetic orbit as
physiological validation.
"""
from __future__ import annotations

from typing import Callable, Mapping, Sequence
import math

import numpy as np

from .coupled import (
    CoupledParameters,
    CVSPlant,
    STATE_SIZE,
    STORAGE_NODES,
    VALVE_IDS,
    integrate_coupled,
    _unpack_state,
)


def solve_periodic_coupled_state(
    plant: CVSPlant,
    parameters: CoupledParameters,
    initial_state: Sequence[float],
    *,
    period_s: float,
    terminal_voltage_v: float | Callable[[float, np.ndarray], float],
    scenario_parameters: Mapping[str, float] | Callable[[float], Mapping[str, float]] | None = None,
    max_cycles: int = 120,
    volume_tolerance_ml: float = 0.05,
    valve_flow_tolerance_ml_s: float = 0.05,
    pump_flow_tolerance_lpm: float = 0.01,
    rotor_speed_tolerance_rad_s: float = 0.1,
    motor_current_tolerance_a: float = 0.01,
    mass_balance_tolerance_ml: float = 1e-3,
    method: str = "Radau",
    rtol: float = 1e-7,
    atol: float = 1e-9,
    max_step_s: float = 0.005,
    start_time_s: float = 0.0,
    expected_total_volume_ml: float | None = None,
) -> dict:
    """Iterate the complete 16-state, phase-locked one-cycle return map.

    State order is ten CVS storage volumes, three valve flows, pump flow,
    rotor speed, and motor current. The pre-transition initializer deliberately
    has no external volume source/sink. A nonzero transition belongs after the
    periodic baseline has converged.

    Convergence is checked separately for every state group. Numerical
    convergence is not a physiological validation claim.
    """
    y = np.asarray(initial_state, dtype=float).reshape(-1)
    if y.size != STATE_SIZE:
        raise ValueError(f"initial_state must contain exactly {STATE_SIZE} states")
    if not np.all(np.isfinite(y)):
        raise ValueError("initial_state must be finite")
    _unpack_state(y)
    if np.any(y[10:13] < -1e-10):
        raise ValueError("initial valve flows must be non-negative")
    initial_total_volume_ml = float(np.sum(y[:10]))
    if expected_total_volume_ml is not None:
        expected_total_volume_ml = float(expected_total_volume_ml)
        if not math.isfinite(expected_total_volume_ml) or expected_total_volume_ml <= 0:
            raise ValueError("expected_total_volume_ml must be finite and positive")
        if abs(initial_total_volume_ml - expected_total_volume_ml) > float(mass_balance_tolerance_ml):
            raise ValueError(
                f"initial total volume {initial_total_volume_ml:.9g} mL does not match "
                f"expected {expected_total_volume_ml:.9g} mL"
            )
    if not math.isfinite(float(period_s)) or period_s <= 0:
        raise ValueError("period_s must be finite and positive")
    if not math.isfinite(float(start_time_s)):
        raise ValueError("start_time_s must be finite")
    if int(max_cycles) < 2:
        raise ValueError("max_cycles must be >= 2")
    tolerances = {
        "volume": float(volume_tolerance_ml),
        "valve_flow": float(valve_flow_tolerance_ml_s),
        "pump_flow": float(pump_flow_tolerance_lpm),
        "rotor_speed": float(rotor_speed_tolerance_rad_s),
        "motor_current": float(motor_current_tolerance_a),
        "mass_balance": float(mass_balance_tolerance_ml),
    }
    if any(not math.isfinite(v) or v <= 0 for v in tolerances.values()):
        raise ValueError("all convergence tolerances must be finite and positive")
    if not math.isfinite(float(max_step_s)) or max_step_s <= 0:
        raise ValueError("max_step_s must be finite and positive")

    if not parameters.pump_flow_min_lpm <= y[13] <= parameters.pump_flow_max_lpm:
        raise ValueError("initial pump flow must lie within configured pump-flow limits")

    history: list[dict] = []
    status = "MAX_CYCLES_REACHED"
    failure = None
    last_result = None
    last_residual = None

    for cycle in range(1, int(max_cycles) + 1):
        t0 = float(start_time_s) + (cycle - 1) * float(period_s)
        result = integrate_coupled(
            plant,
            parameters,
            y,
            (t0, t0 + float(period_s)),
            terminal_voltage_v=terminal_voltage_v,
            scenario_parameters=scenario_parameters,
            total_volume_rate_ml_s=0.0,
            method=method,
            rtol=rtol,
            atol=atol,
            max_step_s=max_step_s,
        )
        last_result = result
        if not result.success or result.y.size == 0 or result.y.shape[1] < 2:
            status = "ABORTED_CYCLE_INTEGRATION"
            failure = {
                "cycle": cycle,
                "message": result.message,
                "failure_time_s": result.failure_time_s,
                "failure_type": result.failure_type,
                "failure_detail": result.failure_detail,
                "last_valid_time_s": result.last_valid_time_s,
                "last_valid_state": (
                    np.asarray(result.y[:, -1], dtype=float).tolist()
                    if result.y.size and result.y.ndim == 2 and result.y.shape[1] else None
                ),
            }
            break

        y_next = np.asarray(result.y[:, -1], dtype=float).reshape(-1)
        if y_next.size != STATE_SIZE or not np.all(np.isfinite(y_next)):
            status = "ABORTED_INVALID_RETURN_STATE"
            failure = {"cycle": cycle, "message": "return state is not a finite 16-vector"}
            break

        trajectory = np.asarray(result.y, dtype=float)
        minimum_volume = float(np.min(trajectory[:10]))
        minimum_pump_flow = float(np.min(trajectory[13]))
        maximum_pump_flow = float(np.max(trajectory[13]))
        minimum_rotor_speed = float(np.min(trajectory[14]))
        cycle_mass_drift = float(np.sum(y_next[:10]) - np.sum(y[:10]))
        cumulative_mass_drift = float(np.sum(y_next[:10]) - initial_total_volume_ml)
        if minimum_volume <= 0.0:
            status = "ABORTED_NONPOSITIVE_VOLUME"
            failure = {"cycle": cycle, "minimum_volume_ml": minimum_volume}
            break
        if minimum_rotor_speed < -1e-9:
            status = "ABORTED_NEGATIVE_ROTOR_SPEED"
            failure = {"cycle": cycle, "minimum_rotor_speed_rad_s": minimum_rotor_speed}
            break
        if minimum_pump_flow < parameters.pump_flow_min_lpm - 1e-7 or maximum_pump_flow > parameters.pump_flow_max_lpm + 1e-7:
            status = "ABORTED_PUMP_FLOW_LIMIT"
            failure = {
                "cycle": cycle,
                "minimum_pump_flow_lpm": minimum_pump_flow,
                "maximum_pump_flow_lpm": maximum_pump_flow,
            }
            break
        if (abs(cycle_mass_drift) > tolerances["mass_balance"]
                or abs(cumulative_mass_drift) > tolerances["mass_balance"]):
            status = "ABORTED_MASS_BALANCE"
            failure = {
                "cycle": cycle,
                "cycle_mass_drift_ml": cycle_mass_drift,
                "cumulative_mass_drift_ml": cumulative_mass_drift,
            }
            break

        delta = y_next - y
        residual = {
            "max_volume_delta_ml": float(np.max(np.abs(delta[:10]))),
            "max_valve_flow_delta_ml_s": float(np.max(np.abs(delta[10:13]))),
            "pump_flow_delta_lpm": float(abs(delta[13])),
            "rotor_speed_delta_rad_s": float(abs(delta[14])),
            "motor_current_delta_a": float(abs(delta[15])),
            "cycle_mass_drift_ml": cycle_mass_drift,
            "cumulative_mass_drift_ml": cumulative_mass_drift,
            "minimum_volume_ml": minimum_volume,
            "minimum_pump_flow_lpm": minimum_pump_flow,
            "maximum_pump_flow_lpm": maximum_pump_flow,
            "minimum_rotor_speed_rad_s": minimum_rotor_speed,
            "solver_nfev": int(result.nfev),
            "active_set_events": len(result.events),
        }
        history.append({"cycle": cycle, **residual})
        last_residual = residual

        converged = (
            residual["max_volume_delta_ml"] <= tolerances["volume"]
            and residual["max_valve_flow_delta_ml_s"] <= tolerances["valve_flow"]
            and residual["pump_flow_delta_lpm"] <= tolerances["pump_flow"]
            and residual["rotor_speed_delta_rad_s"] <= tolerances["rotor_speed"]
            and residual["motor_current_delta_a"] <= tolerances["motor_current"]
        )
        y = y_next
        if converged and cycle >= 3:
            status = "CONVERGED"
            break

    volumes, valve_flows, pump_flow, rotor_speed, motor_current = _unpack_state(y)
    return {
        "solver_version": "1.0.0",
        "status": status,
        "failure": failure,
        "cycles": len(history),
        "period_s": float(period_s),
        "initial_total_volume_ml": initial_total_volume_ml,
        "expected_total_volume_ml": expected_total_volume_ml,
        "final_total_volume_ml": float(np.sum(y[:10])),
        "state_dimension": STATE_SIZE,
        "state_order": list(STORAGE_NODES) + list(VALVE_IDS) + [
            "pump_flow_lpm", "rotor_speed_rad_s", "motor_current_a"
        ],
        "pump_flow_mode": "DYNAMIC_COUPLED_STATE",
        "terminal_voltage_mode": "CALLABLE" if callable(terminal_voltage_v) else "CONSTANT",
        "scenario_parameter_mode": (
            "CALLABLE" if callable(scenario_parameters)
            else "MAPPING" if scenario_parameters is not None else "PLANT_BASELINE"
        ),
        "initial_state": np.asarray(initial_state, dtype=float).tolist(),
        "periodic_state": y.tolist(),
        "periodic_state_volumes_ml": volumes,
        "periodic_state_valve_flows_ml_s": valve_flows,
        "pump_flow_lpm": pump_flow,
        "rotor_speed_rad_s": rotor_speed,
        "motor_current_a": motor_current,
        "final_residual": last_residual,
        "tolerances": tolerances,
        "minimum_compartment_volume_ml": (
            last_residual["minimum_volume_ml"] if last_residual else None
        ),
        "mass_balance_error_ml": (
            last_residual["cumulative_mass_drift_ml"] if last_residual else None
        ),
        "history": history,
        "limitations": [
            "All motor, pump, cannula and actuator coefficients are caller-supplied; no target-paper-unpublished value is inferred.",
            "A converged return map is a numerical phase-locked orbit, not proof of physiological validity.",
            "The baseline solve has no external total-volume sink; apply the 60–70 s transition only after this pre-transition state is accepted.",
            "The solver does not identify the PWM-to-terminal-voltage map or controller parameters.",
        ],
    }

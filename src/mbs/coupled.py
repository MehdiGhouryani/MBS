"""Coupled cardiovascular–motor–pump ODE interface.

This module couples the pump-flow state to the CVS volume balance and adds
motor current/speed states. All unidentified motor, pump and cannula constants
are explicit inputs. The voltage command is terminal voltage in volts; the
paper's PWM-to-terminal-voltage mapping is not published and is not guessed.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Mapping, Protocol, Sequence

import numpy as np
from scipy.integrate import solve_ivp

from .related_pump_models import DynamicSuctionParameters, suction_resistance_rhs
from .pump_motor import (
    MotorElectricalParameters,
    MotorMechanicalParameters,
    PumpHeadParameters,
    motor_electrical_rhs,
    motor_mechanical_rhs,
    pump_head_mm_hg,
)


STORAGE_NODES = (
    "P_pu", "P_pa", "P_la", "P_lv", "P_rv",
    "P_ra", "P_ao", "P_sa", "P_sv", "P_vc",
)
VALVE_IDS = ("LA_TO_LV", "RA_TO_RV", "RV_TO_PA")
STATE_SIZE = len(STORAGE_NODES) + len(VALVE_IDS) + 3
STATE_SIZE_WITH_DYNAMIC_SUCTION = STATE_SIZE + 1


class CoupledModelError(ValueError):
    """Raised for invalid coupled-system states or parameters."""


class CVSPlant(Protocol):
    """Minimum interface required from the validated CVS kernel."""
    storage_nodes: Sequence[str]

    def pressure_state(self, volumes_ml: Mapping[str, float], t_s: float,
                       scenario_parameters: Mapping[str, float] | None = None) -> Mapping[str, float]: ...
    def volume_rhs(self, pressures: Mapping[str, float], valve_flows_ml_s: Mapping[str, float],
                   pump_flow_ml_s: float,
                   scenario_parameters: Mapping[str, float] | None = None) -> Mapping[str, float]: ...
    def valve_flow_rhs(self, valve_id: str, p_upstream: float, p_downstream: float,
                       q_ml_s: float) -> float: ...


@dataclass(frozen=True)
class CoupledParameters:
    """Explicitly supplied parameters; no article-unpublished defaults."""
    motor_electrical: MotorElectricalParameters
    motor_mechanical: MotorMechanicalParameters
    pump_head: PumpHeadParameters
    torque_constant_nm_per_a: float
    cannula_resistance_coefficient: float
    cannula_inertance_mm_hg_s2_per_ml: float
    suction_resistance_mm_hg_s_per_ml: float
    pump_flow_min_lpm: float = 2.5
    pump_flow_max_lpm: float = 6.0

    def __post_init__(self) -> None:
        vals = {
            "torque_constant_nm_per_a": self.torque_constant_nm_per_a,
            "cannula_resistance_coefficient": self.cannula_resistance_coefficient,
            "cannula_inertance_mm_hg_s2_per_ml": self.cannula_inertance_mm_hg_s2_per_ml,
            "suction_resistance_mm_hg_s_per_ml": self.suction_resistance_mm_hg_s_per_ml,
            "pump_flow_min_lpm": self.pump_flow_min_lpm,
            "pump_flow_max_lpm": self.pump_flow_max_lpm,
        }
        for name, raw in vals.items():
            value = float(raw)
            if not np.isfinite(value):
                raise CoupledModelError(f"{name} must be finite")
            if name == "cannula_inertance_mm_hg_s2_per_ml" and value <= 0.0:
                raise CoupledModelError(f"{name} must be positive")
            if name != "cannula_inertance_mm_hg_s2_per_ml" and value < 0.0:
                raise CoupledModelError(f"{name} must be non-negative")
        if self.pump_flow_max_lpm <= self.pump_flow_min_lpm:
            raise CoupledModelError("pump_flow_max_lpm must exceed pump_flow_min_lpm")


def pack_state(
    volumes_ml: Mapping[str, float],
    valve_flows_ml_s: Mapping[str, float],
    pump_flow_lpm: float,
    rotor_speed_rad_s: float,
    motor_current_a: float,
    suction_resistance_mm_hg_s_per_ml: float | None = None,
) -> np.ndarray:
    """Pack the 16-state system, or append R_suc as an optional 17th state."""
    missing = [key for key in STORAGE_NODES if key not in volumes_ml]
    if missing:
        raise CoupledModelError(f"missing storage volumes: {missing}")
    missing_valves = [key for key in VALVE_IDS if key not in valve_flows_ml_s]
    if missing_valves:
        raise CoupledModelError(f"missing valve flows: {missing_valves}")
    values = [float(volumes_ml[k]) for k in STORAGE_NODES]
    values += [float(valve_flows_ml_s[k]) for k in VALVE_IDS]
    values += [float(pump_flow_lpm), float(rotor_speed_rad_s), float(motor_current_a)]
    if suction_resistance_mm_hg_s_per_ml is not None:
        values.append(float(suction_resistance_mm_hg_s_per_ml))
    state = np.asarray(values, dtype=float)
    if not np.all(np.isfinite(state)):
        raise CoupledModelError("initial state must be finite")
    if np.any(state[:10] <= 0.0) or np.any(state[10:15] < 0.0):
        raise CoupledModelError("volumes must be positive; valve flow, pump flow and speed non-negative")
    if state.size == STATE_SIZE_WITH_DYNAMIC_SUCTION and state[16] < 0.0:
        raise CoupledModelError("dynamic suction resistance must be non-negative")
    return state


def _unpack_state(y: Sequence[float]):
    state = np.asarray(y, dtype=float).reshape(-1)
    if state.size not in (STATE_SIZE, STATE_SIZE_WITH_DYNAMIC_SUCTION) or not np.all(np.isfinite(state)):
        raise CoupledModelError(
            f"state must contain {STATE_SIZE} or {STATE_SIZE_WITH_DYNAMIC_SUCTION} finite values"
        )
    if state.size == STATE_SIZE_WITH_DYNAMIC_SUCTION and state[16] < 0.0:
        raise CoupledModelError("dynamic suction resistance must be non-negative")
    volumes = {key: float(state[i]) for i, key in enumerate(STORAGE_NODES)}
    valve_flows = {key: max(0.0, float(state[10 + j])) for j, key in enumerate(VALVE_IDS)}
    q_lpm, omega, current = map(float, state[13:16])
    if any(v <= 0.0 for v in volumes.values()) or q_lpm < 0.0 or omega < 0.0:
        raise CoupledModelError("non-physical state: volumes > 0 and pump flow/speed >= 0 required")
    return volumes, valve_flows, q_lpm, omega, current


def hydraulic_flow_rhs_lpm_s(
    pump_flow_lpm: float,
    p_lv_mm_hg: float,
    p_ao_mm_hg: float,
    rotor_speed_rad_s: float,
    parameters: CoupledParameters,
    suction_resistance_override_mm_hg_s_per_ml: float | None = None,
) -> float:
    """Pump/cannula inertance balance; output dQ/dt in L/min/s.

    The pressure-head polynomial is Eq. (3) of the target article. Cannula
    inertance/resistance form is a supporting lumped hydraulic relation; its
    coefficients remain explicit because target human values are unpublished.
    """
    q = float(pump_flow_lpm)
    p_lv, p_ao, omega = map(float, (p_lv_mm_hg, p_ao_mm_hg, rotor_speed_rad_s))
    if not np.all(np.isfinite([q, p_lv, p_ao, omega])) or q < 0.0 or omega < 0.0:
        raise CoupledModelError("hydraulic state inputs must be finite and non-negative where applicable")
    q_ml_s = q * (1000.0 / 60.0)
    head = pump_head_mm_hg(q, omega, parameters.pump_head)
    r_cannula = parameters.cannula_resistance_coefficient * q_ml_s
    suction_resistance = (
        parameters.suction_resistance_mm_hg_s_per_ml
        if suction_resistance_override_mm_hg_s_per_ml is None
        else float(suction_resistance_override_mm_hg_s_per_ml)
    )
    if not np.isfinite(suction_resistance) or suction_resistance < 0.0:
        raise CoupledModelError("suction resistance must be finite and non-negative")
    resistance_drop = (r_cannula + suction_resistance) * q_ml_s
    dp_drive = head - (p_ao - p_lv) - resistance_drop
    dq_ml_s2 = dp_drive / parameters.cannula_inertance_mm_hg_s2_per_ml
    return float(dq_ml_s2 * (60.0 / 1000.0))


def coupled_rhs(
    t_s: float,
    y: Sequence[float],
    plant: CVSPlant,
    parameters: CoupledParameters,
    terminal_voltage_v: float | Callable[[float, np.ndarray], float],
    scenario_parameters: Mapping[str, float] | Callable[[float], Mapping[str, float]] | None = None,
    total_volume_rate_ml_s: float | Callable[[float], float] = 0.0,
    dynamic_suction_parameters: DynamicSuctionParameters | None = None,
) -> np.ndarray:
    """RHS for the base 16-state model or optional 17-state dynamic-suction model."""
    if tuple(plant.storage_nodes) != STORAGE_NODES:
        raise CoupledModelError("CVS plant storage-node order does not match the coupled state contract")
    volumes, valve_flows, q_lpm, omega, current = _unpack_state(y)
    raw_state = np.asarray(y, dtype=float)
    expected_size = (
        STATE_SIZE_WITH_DYNAMIC_SUCTION
        if dynamic_suction_parameters is not None else STATE_SIZE
    )
    if raw_state.size != expected_size:
        raise CoupledModelError(
            f"dynamic suction mode requires {expected_size} state values; got {raw_state.size}"
        )
    suction_resistance = (
        float(raw_state[16]) if dynamic_suction_parameters is not None else None
    )
    voltage = terminal_voltage_v(t_s, raw_state.copy()) if callable(terminal_voltage_v) else terminal_voltage_v
    voltage = float(voltage)
    if not np.isfinite(voltage):
        raise CoupledModelError("terminal voltage command must be finite")

    active_scenario_parameters = (
        scenario_parameters(float(t_s))
        if callable(scenario_parameters)
        else scenario_parameters
    )
    pressures = plant.pressure_state(volumes, float(t_s), active_scenario_parameters)
    valve_up_down = {
        "LA_TO_LV": ("P_la", "P_lv"),
        "RA_TO_RV": ("P_ra", "P_rv"),
        "RV_TO_PA": ("P_rv", "P_pa"),
    }
    d_valves = []
    for valve_id in VALVE_IDS:
        upstream, downstream = valve_up_down[valve_id]
        valve_index = VALVE_IDS.index(valve_id)
        q_valve = float(raw_state[10 + valve_index])
        dq_valve = float(plant.valve_flow_rhs(
            valve_id, pressures[upstream], pressures[downstream], q_valve
        ))
        if q_valve <= 1e-9 and dq_valve < 0.0:
            dq_valve = 0.0
        d_valves.append(dq_valve)

    q_ml_s = q_lpm * (1000.0 / 60.0)
    d_volumes = dict(plant.volume_rhs(pressures, valve_flows, q_ml_s, active_scenario_parameters))
    external_rate = (
        float(total_volume_rate_ml_s(float(t_s)))
        if callable(total_volume_rate_ml_s)
        else float(total_volume_rate_ml_s)
    )
    if not np.isfinite(external_rate):
        raise CoupledModelError("total volume source/sink rate must be finite")
    if external_rate != 0.0:
        total_storage = float(sum(volumes.values()))
        if not np.isfinite(total_storage) or total_storage <= 0.0:
            raise CoupledModelError("total storage volume must be finite and positive")
        # Proportional allocation is the explicit initialization assumption used
        # by the V1.0.21 benchmark; it is not specified by the target paper.
        for key in STORAGE_NODES:
            d_volumes[key] += float(volumes[key]) / total_storage * external_rate
    d_q = hydraulic_flow_rhs_lpm_s(
        q_lpm, pressures["P_lv"], pressures["P_ao"], omega, parameters,
        suction_resistance_override_mm_hg_s_per_ml=suction_resistance,
    )
    if q_lpm <= parameters.pump_flow_min_lpm + 1e-9 and d_q < 0.0:
        d_q = 0.0
    if q_lpm >= parameters.pump_flow_max_lpm - 1e-9 and d_q > 0.0:
        d_q = 0.0
    d_current = motor_electrical_rhs(voltage, omega, current, parameters.motor_electrical)
    motor_torque = parameters.torque_constant_nm_per_a * current
    d_omega = motor_mechanical_rhs(q_lpm, omega, motor_torque, parameters.motor_mechanical)

    derivatives = [float(d_volumes[k]) for k in STORAGE_NODES]
    derivatives += d_valves + [d_q, d_omega, d_current]
    if dynamic_suction_parameters is not None:
        d_suction = suction_resistance_rhs(
            suction_resistance, volumes["P_lv"],
            dynamic_suction_parameters.threshold_volume_ml,
            dynamic_suction_parameters.k_s1_mm_hg_s_per_ml,
            dynamic_suction_parameters.k_s2_per_ml,
            dynamic_suction_parameters.time_constant_s,
        )
        derivatives.append(float(d_suction))
    result = np.asarray(derivatives, dtype=float)
    if result.size != expected_size or not np.all(np.isfinite(result)):
        raise CoupledModelError("coupled RHS returned invalid derivatives")
    return result


def _active_set_events(parameters: CoupledParameters, epsilon: float = 1e-8):
    """Terminal events for one-way valves and the published pump-flow limits."""
    events = []
    for j, valve_id in enumerate(VALVE_IDS):
        def event(t, y, index=10 + j):
            return float(y[index] - epsilon)
        event.terminal = True
        event.direction = -1
        events.append((f"valve:{valve_id}", event, 10 + j, 0.0))

    def lower(t, y):
        return float(y[13] - (parameters.pump_flow_min_lpm + epsilon))
    lower.terminal = True
    lower.direction = -1
    events.append(("pump:min", lower, 13, parameters.pump_flow_min_lpm))

    def upper(t, y):
        return float(y[13] - (parameters.pump_flow_max_lpm - epsilon))
    upper.terminal = True
    upper.direction = 1
    events.append(("pump:max", upper, 13, parameters.pump_flow_max_lpm))
    return events


def integrate_coupled(
    plant: CVSPlant,
    parameters: CoupledParameters,
    initial_state: Sequence[float],
    t_span: tuple[float, float],
    terminal_voltage_v: float | Callable[[float, np.ndarray], float],
    t_eval: Sequence[float] | None = None,
    scenario_parameters: Mapping[str, float] | Callable[[float], Mapping[str, float]] | None = None,
    total_volume_rate_ml_s: float | Callable[[float], float] = 0.0,
    total_volume_rate_breakpoints_s: Sequence[float] = (),
    method: str = "RK45",
    rtol: float = 1e-6,
    atol: float = 1e-8,
    max_step_s: float | None = None,
    dynamic_suction_parameters: DynamicSuctionParameters | None = None,
):
    """Integrate coupled states with an internal external-volume accounting ledger.

    Pump flow is constrained to the explicitly configured operating interval.
    One-way valve flows are projected to zero when their forward flow closes.
    ``external_reservoir_transfer_ml`` is positive when volume is removed from
    the CVS and negative when supplied to it. It is a signed mass-accounting
    accumulator, not a physical pressure compartment or a claim about where
    the paper removes/adds blood.
    """
    from types import SimpleNamespace

    y0 = np.asarray(initial_state, dtype=float).reshape(-1)
    _unpack_state(y0)
    expected_size = (
        STATE_SIZE_WITH_DYNAMIC_SUCTION
        if dynamic_suction_parameters is not None else STATE_SIZE
    )
    if y0.size != expected_size:
        raise CoupledModelError(
            f"dynamic suction mode requires {expected_size} initial-state values; got {y0.size}"
        )
    t0, tf = map(float, t_span)
    if not np.isfinite(t0) or not np.isfinite(tf) or tf <= t0:
        raise CoupledModelError("t_span must be finite and increasing")
    if rtol <= 0.0 or atol <= 0.0:
        raise CoupledModelError("solver tolerances must be positive")
    if max_step_s is not None and (not np.isfinite(max_step_s) or max_step_s <= 0.0):
        raise CoupledModelError("max_step_s must be finite and positive when supplied")
    if not parameters.pump_flow_min_lpm <= y0[13] <= parameters.pump_flow_max_lpm:
        raise CoupledModelError("initial pump flow must lie within the configured operating limits")

    breakpoints = np.asarray(total_volume_rate_breakpoints_s, dtype=float).reshape(-1)
    if (
        np.any(~np.isfinite(breakpoints))
        or np.any(np.diff(breakpoints) <= 0.0)
        or np.any(breakpoints <= t0)
        or np.any(breakpoints >= tf)
    ):
        raise CoupledModelError(
            "total_volume_rate_breakpoints_s must be strictly increasing and inside t_span"
        )
    event_specs = _active_set_events(parameters)
    model_state_size = int(y0.size)
    ledger_index = model_state_size
    # Keep the public model state at 16/17 dimensions; the final internal state
    # is an accounting accumulator for signed external volume transfer.
    segments = []
    t = t0
    y = np.concatenate((y0.copy(), np.asarray([0.0], dtype=float)))
    nfev = 0
    success = True
    message = "coupled integration completed"
    event_log = []
    failure_probe = {}

    while t < tf - 1e-12:
        def guarded_rhs(tau, state):
            try:
                model_state = np.asarray(state[:model_state_size], dtype=float)
                external_rate = (
                    float(total_volume_rate_ml_s(float(tau)))
                    if callable(total_volume_rate_ml_s)
                    else float(total_volume_rate_ml_s)
                )
                model_derivative = coupled_rhs(
                    tau, model_state, plant, parameters, terminal_voltage_v,
                    scenario_parameters, external_rate,
                    dynamic_suction_parameters,
                )
                # The ledger sign is opposite to the CVS source/sink rate.
                return np.concatenate((model_derivative, np.asarray([-external_rate])))
            except Exception as exc:
                failure_probe.clear()
                failure_probe.update({
                    "time_s": float(tau),
                    "state": np.asarray(state, dtype=float).copy(),
                    "type": type(exc).__name__,
                    "message": str(exc),
                })
                raise

        next_breakpoints = breakpoints[breakpoints > t + 1e-12]
        segment_tf = float(next_breakpoints[0]) if next_breakpoints.size else tf
        try:
            sol = solve_ivp(
                guarded_rhs,
                (t, segment_tf), y, method=method,
                events=[spec[1] for spec in event_specs],
                dense_output=True, rtol=rtol, atol=atol,
                max_step=float(max_step_s) if max_step_s is not None else np.inf,
            )
        except Exception as exc:
            success = False
            if failure_probe:
                message = (
                    f"RHS failure at t={failure_probe['time_s']:.9g}s: "
                    f"{failure_probe['type']}: {failure_probe['message']}"
                )
            else:
                message = f"solver exception near t={t:.9g}s: {type(exc).__name__}: {exc}"
            break
        nfev += int(sol.nfev)
        if not sol.success:
            success = False
            message = sol.message
            break
        segments.append((float(sol.t[0]), float(sol.t[-1]), sol))
        triggered = [
            i for i, times in enumerate(sol.t_events)
            if len(times) > 0 and abs(float(times[-1]) - float(sol.t[-1])) <= 1e-8
        ]
        if not triggered:
            y = sol.y[:, -1].copy()
            t = float(sol.t[-1])
            if t < tf - 1e-12:
                # A declared source/sink discontinuity was reached; restart
                # the integrator at the exact breakpoint with continuous state.
                continue
            break
        y = sol.y_events[triggered[0]][-1].copy()
        t = float(sol.t[-1])
        for i in triggered:
            name, _, state_index, projected_value = event_specs[i]
            y[state_index] = projected_value
            event_log.append((t, name, projected_value))
        if t >= tf - 1e-12:
            break

    if t_eval is not None:
        requested = np.asarray(t_eval, dtype=float).reshape(-1)
        if np.any(~np.isfinite(requested)) or np.any(requested < t0) or np.any(requested > tf):
            raise CoupledModelError("t_eval values must be finite and within t_span")
        values = []
        valid_times = []
        for sample_t in requested:
            candidates = [seg for seg in segments if seg[0] - 1e-10 <= sample_t <= seg[1] + 1e-10]
            if not candidates:
                if success:
                    raise CoupledModelError(f"no integration segment covers t_eval={sample_t}")
                continue
            chosen = max(candidates, key=lambda seg: seg[0])
            values.append(chosen[2].sol(float(sample_t)))
            valid_times.append(float(sample_t))
        out_y = np.asarray(values, dtype=float).T if values else np.empty((y0.size, 0))
        out_t = np.asarray(valid_times, dtype=float)
    else:
        out_t_values, out_y_values = [], []
        for seg_index, (seg_start, seg_end, sol) in enumerate(segments):
            for col, sample_t in enumerate(sol.t):
                state = sol.y[:, col]
                if out_t_values and abs(float(sample_t) - out_t_values[-1]) <= 1e-10:
                    out_y_values[-1] = state
                else:
                    out_t_values.append(float(sample_t))
                    out_y_values.append(state)
            if seg_index < len(segments) - 1:
                out_y_values[-1] = segments[seg_index + 1][2].y[:, 0]
        out_t = np.asarray(out_t_values, dtype=float)
        out_y = np.asarray(out_y_values, dtype=float).T if out_y_values else np.empty((y0.size, 0))

    augmented_y = out_y
    external_transfer_trace = (
        augmented_y[ledger_index].copy()
        if augmented_y.shape[0] > ledger_index else np.empty((0,), dtype=float)
    )
    model_y = augmented_y[:model_state_size, :]
    final_model_state = np.asarray(y[:model_state_size], dtype=float)
    final_external_transfer = float(y[ledger_index])
    initial_total_volume = float(np.sum(y0[:10]))
    final_total_volume = float(np.sum(final_model_state[:10]))
    extended_mass_error = (
        final_total_volume + final_external_transfer - initial_total_volume
    )
    failure_state = failure_probe.get("state")
    if failure_state is not None:
        failure_state = np.asarray(failure_state, dtype=float)[:model_state_size].copy()
    failure_time_s = failure_probe.get("time_s")
    return SimpleNamespace(
        t=out_t, y=model_y, success=success, message=message,
        nfev=nfev, events=event_log, status=0 if success else -1,
        failure_time_s=failure_time_s,
        failure_state=failure_state,
        failure_type=failure_probe.get("type"),
        failure_detail=failure_probe.get("message"),
        last_valid_time_s=float(out_t[-1]) if out_t.size else t0,
        external_reservoir_transfer_ml=external_transfer_trace,
        external_reservoir_transfer_final_ml=final_external_transfer,
        initial_total_volume_ml=initial_total_volume,
        final_total_volume_ml=final_total_volume,
        extended_mass_balance_error_ml=float(extended_mass_error),
        failure_external_reservoir_transfer_ml=(
            float(np.asarray(failure_probe["state"], dtype=float)[ledger_index])
            if failure_probe.get("state") is not None else None
        ),
    )

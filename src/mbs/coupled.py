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

    def __post_init__(self) -> None:
        vals = {
            "torque_constant_nm_per_a": self.torque_constant_nm_per_a,
            "cannula_resistance_coefficient": self.cannula_resistance_coefficient,
            "cannula_inertance_mm_hg_s2_per_ml": self.cannula_inertance_mm_hg_s2_per_ml,
            "suction_resistance_mm_hg_s_per_ml": self.suction_resistance_mm_hg_s_per_ml,
        }
        for name, raw in vals.items():
            value = float(raw)
            if not np.isfinite(value):
                raise CoupledModelError(f"{name} must be finite")
            if name == "cannula_inertance_mm_hg_s2_per_ml" and value <= 0.0:
                raise CoupledModelError(f"{name} must be positive")
            if name != "cannula_inertance_mm_hg_s2_per_ml" and value < 0.0:
                raise CoupledModelError(f"{name} must be non-negative")


def pack_state(
    volumes_ml: Mapping[str, float],
    valve_flows_ml_s: Mapping[str, float],
    pump_flow_lpm: float,
    rotor_speed_rad_s: float,
    motor_current_a: float,
) -> np.ndarray:
    """Pack 10 volumes, 3 valve flows, pump flow, rotor speed and motor current."""
    missing = [key for key in STORAGE_NODES if key not in volumes_ml]
    if missing:
        raise CoupledModelError(f"missing storage volumes: {missing}")
    missing_valves = [key for key in VALVE_IDS if key not in valve_flows_ml_s]
    if missing_valves:
        raise CoupledModelError(f"missing valve flows: {missing_valves}")
    values = [float(volumes_ml[k]) for k in STORAGE_NODES]
    values += [float(valve_flows_ml_s[k]) for k in VALVE_IDS]
    values += [float(pump_flow_lpm), float(rotor_speed_rad_s), float(motor_current_a)]
    state = np.asarray(values, dtype=float)
    if not np.all(np.isfinite(state)):
        raise CoupledModelError("initial state must be finite")
    if np.any(state[:10] <= 0.0) or np.any(state[10:15] < 0.0):
        raise CoupledModelError("volumes must be positive; valve flow, pump flow and speed non-negative")
    return state


def _unpack_state(y: Sequence[float]):
    state = np.asarray(y, dtype=float).reshape(-1)
    if state.size != STATE_SIZE or not np.all(np.isfinite(state)):
        raise CoupledModelError(f"state must contain {STATE_SIZE} finite values")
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
    resistance_drop = (
        r_cannula + parameters.suction_resistance_mm_hg_s_per_ml
    ) * q_ml_s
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
) -> np.ndarray:
    """RHS for the 10-storage CVS + 3 valve + pump-flow + speed + current states."""
    if tuple(plant.storage_nodes) != STORAGE_NODES:
        raise CoupledModelError("CVS plant storage-node order does not match the coupled state contract")
    volumes, valve_flows, q_lpm, omega, current = _unpack_state(y)
    raw_state = np.asarray(y, dtype=float)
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
        d_valves.append(float(plant.valve_flow_rhs(
            valve_id, pressures[upstream], pressures[downstream],
            float(raw_state[10 + VALVE_IDS.index(valve_id)]),
        )))

    q_ml_s = q_lpm * (1000.0 / 60.0)
    d_volumes = plant.volume_rhs(pressures, valve_flows, q_ml_s, active_scenario_parameters)
    d_q = hydraulic_flow_rhs_lpm_s(q_lpm, pressures["P_lv"], pressures["P_ao"], omega, parameters)
    d_current = motor_electrical_rhs(voltage, omega, current, parameters.motor_electrical)
    motor_torque = parameters.torque_constant_nm_per_a * current
    d_omega = motor_mechanical_rhs(q_lpm, omega, motor_torque, parameters.motor_mechanical)

    derivatives = [float(d_volumes[k]) for k in STORAGE_NODES]
    derivatives += d_valves + [d_q, d_omega, d_current]
    result = np.asarray(derivatives, dtype=float)
    if result.size != STATE_SIZE or not np.all(np.isfinite(result)):
        raise CoupledModelError("coupled RHS returned invalid derivatives")
    return result


def integrate_coupled(
    plant: CVSPlant,
    parameters: CoupledParameters,
    initial_state: Sequence[float],
    t_span: tuple[float, float],
    terminal_voltage_v: float | Callable[[float, np.ndarray], float],
    t_eval: Sequence[float] | None = None,
    scenario_parameters: Mapping[str, float] | None = None,
    method: str = "RK45",
    rtol: float = 1e-6,
    atol: float = 1e-8,
):
    """Integrate the coupled system; all initial states and physical parameters are explicit."""
    y0 = np.asarray(initial_state, dtype=float).reshape(-1)
    _unpack_state(y0)
    t0, tf = map(float, t_span)
    if not np.isfinite(t0) or not np.isfinite(tf) or tf <= t0:
        raise CoupledModelError("t_span must be finite and increasing")
    if rtol <= 0.0 or atol <= 0.0:
        raise CoupledModelError("solver tolerances must be positive")
    return solve_ivp(
        lambda t, y: coupled_rhs(t, y, plant, parameters, terminal_voltage_v, scenario_parameters),
        (t0, tf), y0, method=method, t_eval=t_eval, rtol=rtol, atol=atol,
    )

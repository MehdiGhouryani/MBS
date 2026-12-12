"""Traceable motor and rotary-pump equations from Bakouri et al. (2022).

The paper publishes the equation forms but not all numerical coefficients.
This module therefore requires every unidentified coefficient explicitly;
it deliberately provides no guessed physiological defaults.

Conventions retained from the reconstruction baseline:
- flow Q: L/min
- rotor speed omega: rad/s
- motor current: A
- terminal voltage: V
- motor torque: N m
- pressure head: mmHg
- time: s
"""
from __future__ import annotations

from dataclasses import dataclass
import math


class ModelDomainError(ValueError):
    """Raised when a model input or parameter is outside its valid domain."""


def _finite(name: str, value: float) -> float:
    value = float(value)
    if not math.isfinite(value):
        raise ModelDomainError(f"{name} must be finite")
    return value


def _nonnegative(name: str, value: float) -> float:
    value = _finite(name, value)
    if value < 0.0:
        raise ModelDomainError(f"{name} must be non-negative")
    return value


def _positive(name: str, value: float) -> float:
    value = _finite(name, value)
    if value <= 0.0:
        raise ModelDomainError(f"{name} must be positive")
    return value


@dataclass(frozen=True)
class MotorElectricalParameters:
    """Parameters for Eq. (1); numeric values are not supplied by the paper."""
    k_emf_v_s: float
    resistance_ohm: float
    inductance_h: float

    def __post_init__(self) -> None:
        _positive("k_emf_v_s", self.k_emf_v_s)
        _nonnegative("resistance_ohm", self.resistance_ohm)
        _positive("inductance_h", self.inductance_h)


@dataclass(frozen=True)
class MotorMechanicalParameters:
    """Parameters for Eq. (2); a,b,c,d and J require identification."""
    inertia_kg_m2: float
    a: float
    b: float
    c: float
    d: float

    def __post_init__(self) -> None:
        _positive("inertia_kg_m2", self.inertia_kg_m2)
        for name in ("a", "b", "c", "d"):
            _finite(name, getattr(self, name))


@dataclass(frozen=True)
class PumpHeadParameters:
    """Parameters for Eq. (3); e,f,g require source data or identification."""
    e_mm_hg: float
    f_mm_hg_per_lpm3: float
    g_mm_hg_per_rad_s2: float

    def __post_init__(self) -> None:
        for name in ("e_mm_hg", "f_mm_hg_per_lpm3", "g_mm_hg_per_rad_s2"):
            _finite(name, getattr(self, name))


def motor_electrical_rhs(
    terminal_voltage_v: float,
    rotor_speed_rad_s: float,
    current_a: float,
    parameters: MotorElectricalParameters,
) -> float:
    """Return dI/dt from Eq. (1): v = k*omega + R*I + L*dI/dt."""
    voltage = _finite("terminal_voltage_v", terminal_voltage_v)
    speed = _nonnegative("rotor_speed_rad_s", rotor_speed_rad_s)
    current = _finite("current_a", current_a)
    return (
        voltage
        - parameters.k_emf_v_s * speed
        - parameters.resistance_ohm * current
    ) / parameters.inductance_h


def motor_mechanical_rhs(
    flow_lpm: float,
    rotor_speed_rad_s: float,
    motor_torque_nm: float,
    parameters: MotorMechanicalParameters,
) -> float:
    """Return d(omega)/dt from Eq. (2), using the paper's polynomial load law."""
    flow = _nonnegative("flow_lpm", flow_lpm)
    speed = _nonnegative("rotor_speed_rad_s", rotor_speed_rad_s)
    torque = _finite("motor_torque_nm", motor_torque_nm)
    load = (
        parameters.a * flow**2 * speed
        + parameters.b * flow * speed**2
        + parameters.c * speed
        + parameters.d * speed**3
    )
    return (torque - load) / parameters.inertia_kg_m2


def pump_head_mm_hg(
    flow_lpm: float,
    rotor_speed_rad_s: float,
    parameters: PumpHeadParameters,
) -> float:
    """Return pump pressure head from Eq. (3): deltaP = e + f*Q^3 + g*omega^2."""
    flow = _nonnegative("flow_lpm", flow_lpm)
    speed = _nonnegative("rotor_speed_rad_s", rotor_speed_rad_s)
    return (
        parameters.e_mm_hg
        + parameters.f_mm_hg_per_lpm3 * flow**3
        + parameters.g_mm_hg_per_rad_s2 * speed**2
    )


def related_ventrassist_2014_electrical_reference() -> MotorElectricalParameters:
    """Return an opt-in VentrAssist electrical profile from Alonazi et al. (2014).

    The source reports k_e=8.48 mV/(electrical rad/s), electrical speed
    omega_e=2*omega_mechanical, R=1.38 ohm and L=0.439 mH. This code's
    convention multiplies mechanical rotor speed, so k_emf is converted to
    0.01696 V*s/rad. This is a related-device reference profile, not a
    target-2022 identified parameter set; do not use as a default.
    """
    return MotorElectricalParameters(
        k_emf_v_s=0.01696,
        resistance_ohm=1.38,
        inductance_h=0.439e-3,
    )


def related_ventrassist_2018_torque_constant_nm_per_a() -> float:
    """Return the related VentrAssist torque constant derived from the ODE source.

    Alonazi et al. (2014) report k_e=0.00848 V*s/electrical-rad.
    Ahmad Bakir et al. (2018), Eq. (27), give T_e=3*k_e*I.
    The derived torque constant is 3*0.00848=0.02544 N*m/A.
    This is a related-device reference, not a target-2022 patient calibration.
    """
    return 3.0 * 0.00848

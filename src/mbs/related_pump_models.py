"""Related VentrAssist cannula and suction equations from Lim et al. (2010).

These functions are deliberately separate from the target 2022 pump equations.
Published pig-model coefficients are accepted as explicit arguments; no
patient-specific target values or LV suction threshold volume are guessed.
"""
from __future__ import annotations

from dataclasses import dataclass
import math


class RelatedPumpModelError(ValueError):
    """Invalid input for a related-source pump/cannula model."""


@dataclass(frozen=True)
class DynamicSuctionParameters:
    """Explicit Lim et al. (2010) dynamic suction parameters; not target defaults."""
    threshold_volume_ml: float
    k_s1_mm_hg_s_per_ml: float
    k_s2_per_ml: float
    time_constant_s: float

    def __post_init__(self) -> None:
        values = {
            "threshold_volume_ml": self.threshold_volume_ml,
            "k_s1_mm_hg_s_per_ml": self.k_s1_mm_hg_s_per_ml,
            "k_s2_per_ml": self.k_s2_per_ml,
            "time_constant_s": self.time_constant_s,
        }
        for name, raw in values.items():
            value = float(raw)
            if not math.isfinite(value):
                raise RelatedPumpModelError(f"{name} must be finite")
            object.__setattr__(self, name, value)
        if self.threshold_volume_ml <= 0.0:
            raise RelatedPumpModelError("threshold_volume_ml must be positive")
        if self.k_s1_mm_hg_s_per_ml < 0.0:
            raise RelatedPumpModelError("k_s1 must be non-negative")
        if self.time_constant_s <= 0.0:
            raise RelatedPumpModelError("time_constant_s must be positive")


def _finite(name: str, value: float) -> float:
    value = float(value)
    if not math.isfinite(value):
        raise RelatedPumpModelError(f"{name} must be finite")
    return value


def cannula_pressure_drop_mm_hg(
    flow_ml_s: float,
    k_r_mm_hg_s2_per_ml2: float,
) -> float:
    """Return the flow-dependent cannula drop k_R * Q * |Q| (mmHg).

    For forward flow this is exactly Eq. (7) in Lim et al. (2010), where
    R_in + R_out = k_R * Q_p and the pressure drop is R_total * Q_p.
    """
    flow = _finite("flow_ml_s", flow_ml_s)
    coefficient = _finite("k_r_mm_hg_s2_per_ml2", k_r_mm_hg_s2_per_ml2)
    if coefficient < 0.0:
        raise RelatedPumpModelError("k_R must be non-negative")
    return coefficient * flow * abs(flow)


def suction_resistance_steady_state_mm_hg_s_per_ml(
    lv_volume_ml: float,
    threshold_volume_ml: float,
    k_s1_mm_hg_s_per_ml: float,
    k_s2_per_ml: float,
) -> float:
    """Return Eq. (9): exponential suction resistance below V_th, else zero."""
    volume = _finite("lv_volume_ml", lv_volume_ml)
    threshold = _finite("threshold_volume_ml", threshold_volume_ml)
    k_s1 = _finite("k_s1_mm_hg_s_per_ml", k_s1_mm_hg_s_per_ml)
    k_s2 = _finite("k_s2_per_ml", k_s2_per_ml)
    if volume <= 0.0 or threshold <= 0.0:
        raise RelatedPumpModelError("LV and threshold volumes must be positive")
    if k_s1 < 0.0:
        raise RelatedPumpModelError("k_s1 must be non-negative")
    if volume >= threshold or k_s1 == 0.0:
        return 0.0
    exponent = k_s2 * (volume - threshold)
    try:
        result = k_s1 * math.exp(exponent)
    except OverflowError as exc:
        raise RelatedPumpModelError("suction resistance overflowed") from exc
    if not math.isfinite(result):
        raise RelatedPumpModelError("suction resistance must be finite")
    return result


def suction_resistance_rhs(
    suction_resistance_mm_hg_s_per_ml: float,
    lv_volume_ml: float,
    threshold_volume_ml: float,
    k_s1_mm_hg_s_per_ml: float,
    k_s2_per_ml: float,
    time_constant_s: float,
) -> float:
    """Return Eq. (10): dR_suc/dt = (R_suc,infinity - R_suc)/tau."""
    current = _finite(
        "suction_resistance_mm_hg_s_per_ml",
        suction_resistance_mm_hg_s_per_ml,
    )
    tau = _finite("time_constant_s", time_constant_s)
    if current < 0.0:
        raise RelatedPumpModelError("suction resistance must be non-negative")
    if tau <= 0.0:
        raise RelatedPumpModelError("time constant must be positive")
    target = suction_resistance_steady_state_mm_hg_s_per_ml(
        lv_volume_ml, threshold_volume_ml, k_s1_mm_hg_s_per_ml, k_s2_per_ml
    )
    return (target - current) / tau


def ventrassist_2008_viscosity_factor(viscosity_ratio: float) -> float:
    """Return m from Eq. (8) of Lim et al. (2008), given mu/mu_39%."""
    ratio = _finite("viscosity_ratio", viscosity_ratio)
    if ratio <= 0.0:
        raise RelatedPumpModelError("viscosity_ratio must be positive")
    return 0.5067 * ratio + 0.4918


def ventrassist_2008_speed_offset(speed_ratio: float) -> float:
    """Return the speed-dependent offset d in Eq. (6), given omega_39/omega_d."""
    ratio = _finite("speed_ratio", speed_ratio)
    if ratio <= 0.0:
        raise RelatedPumpModelError("speed_ratio must be positive")
    return 0.0018 + 0.001642 / (ratio**2)


def ventrassist_2008_corrected_power_coefficient(
    power_coefficient: float,
    viscosity_ratio: float,
    speed_ratio: float,
) -> float:
    """Return Pi' = Pi/m - d from Eq. (9) of Lim et al. (2008)."""
    power = _finite("power_coefficient", power_coefficient)
    m = ventrassist_2008_viscosity_factor(viscosity_ratio)
    offset = ventrassist_2008_speed_offset(speed_ratio)
    return power / m - offset


def ventrassist_2008_flow_coefficient(corrected_power_coefficient: float) -> float:
    """Return Phi from the published quadratic fit, Eq. (10)."""
    pi_corrected = _finite("corrected_power_coefficient", corrected_power_coefficient)
    return (
        -241.19 * pi_corrected**2
        + 3.556 * pi_corrected
        - 0.0049
    )


def ventrassist_2008_pressure_coefficient(flow_coefficient: float) -> float:
    """Return Psi from the published cubic fit, Eq. (11)."""
    phi = _finite("flow_coefficient", flow_coefficient)
    return -170959.0 * phi**3 + 1024.0 * phi**2 - 1.7444 * phi + 0.1528


def lim2012_cannula_resistance(
    flow_ml_s: float,
    k_r_negative_mm_hg_s_per_ml: float,
    k_r_positive_mm_hg_s_per_ml: float,
    k_r2_positive_mm_hg_s17_per_ml17: float,
    transition_flow_ml_s: float,
) -> float:
    """Piecewise VentrAssist cannula resistance from Lim et al. (2012), Eq. (4).

    Q<0: constant regurgitant resistance.
    0<=Q<Qr: constant laminar forward-flow resistance.
    Q>=Qr: increasing turbulent resistance.
    All flow inputs use mL/s; return units are mmHg*s/mL.
    """
    q = _finite("flow_ml_s", flow_ml_s)
    krn = _finite("k_r_negative_mm_hg_s_per_ml", k_r_negative_mm_hg_s_per_ml)
    krp = _finite("k_r_positive_mm_hg_s_per_ml", k_r_positive_mm_hg_s_per_ml)
    kr2 = _finite("k_r2_positive_mm_hg_s17_per_ml17", k_r2_positive_mm_hg_s17_per_ml17)
    qr = _finite("transition_flow_ml_s", transition_flow_ml_s)
    if min(krn, krp, kr2, qr) < 0.0:
        raise RelatedPumpModelError("cannula coefficients and transition flow must be non-negative")
    if q < 0.0:
        return krn
    if q < qr:
        return krp
    return krp + kr2 * (q - qr) ** 0.7


def lim2012_cannula_pressure_drop_mm_hg(
    flow_ml_s: float,
    k_r_negative_mm_hg_s_per_ml: float,
    k_r_positive_mm_hg_s_per_ml: float,
    k_r2_positive_mm_hg_s17_per_ml17: float,
    transition_flow_ml_s: float,
) -> float:
    """Return signed cannula pressure drop R(Q)*Q from Lim et al. (2012)."""
    q = _finite("flow_ml_s", flow_ml_s)
    resistance = lim2012_cannula_resistance(
        q,
        k_r_negative_mm_hg_s_per_ml,
        k_r_positive_mm_hg_s_per_ml,
        k_r2_positive_mm_hg_s17_per_ml17,
        transition_flow_ml_s,
    )
    return resistance * q

"""Schedules ported from the selected V1.0.15 CVS kernel in the V1.0.21 snapshot."""
from __future__ import annotations

import math
from typing import Callable, Mapping

from .legacy_plant import load_target_plant_module


def _scenario_key(scenario: str) -> str:
    key = scenario.strip().lower()
    return {"healthy": "constant_speed", "normal": "constant_speed", "hf_rest": "rest", "hf_exercise": "exercise"}.get(key, key)


def scenario_protocol(t_s: float, scenario: str) -> dict[str, float | bool]:
    """Return the published 60–70 s schedule for constant-speed, rest or exercise."""
    return dict(load_target_plant_module().scenario_protocol(float(t_s), _scenario_key(scenario)))


def scenario_total_volume_rate_ml_s(t_s: float, scenario: str) -> float:
    """Return the explicit external total-volume source/sink rate."""
    return float(load_target_plant_module().scenario_total_volume_rate_ml_s(float(t_s), _scenario_key(scenario)))


def scenario_parameter_provider(scenario: str) -> Callable[[float], Mapping[str, float]]:
    """Build a time-varying parameter provider suitable for the coupled ODE."""
    return lambda t_s: scenario_protocol(t_s, scenario)


def total_volume_rate_provider(scenario: str) -> Callable[[float], float]:
    """Build the 60–70 s external volume source/sink schedule."""
    return lambda t_s: scenario_total_volume_rate_ml_s(t_s, scenario)


def reference_flow_envelope_lpm(
    t_s: float,
    scenario: str,
    exercise_interpretation: str = "methods",
) -> tuple[float, float] | None:
    """Return the literal sinusoidal Qr minimum/maximum without clipping.

    The target article prints an amplitude of 4 L/min. This audit exposes the
    resulting mathematical envelope against pump limits; it does not assume
    the amplitude is a typo or alter the published expression.
    """
    key = _scenario_key(scenario)
    protocol = scenario_protocol(t_s, key)
    if not bool(protocol["control_enabled"]):
        return None
    mean = float(protocol["reference_mean_lpm"])
    amplitude = abs(float(protocol["reference_amplitude_lpm"]))
    if key in {"exercise", "transition_to_exercise"}:
        if exercise_interpretation == "results_text":
            mean = 3.0
        elif exercise_interpretation != "methods":
            raise ValueError("exercise_interpretation must be 'methods' or 'results_text'")
    if not math.isfinite(mean) or not math.isfinite(amplitude):
        raise ValueError("reference mean and amplitude must be finite")
    return mean - amplitude, mean + amplitude


DEFAULT_REFERENCE_PHASE_RAD = -math.pi / 2.0  # Figure 4: Qr mean occurs at peak elastance.


def reference_flow_lpm(
    t_s: float,
    scenario: str,
    exercise_interpretation: str = "methods",
    period_s: float | None = None,
    phase_rad: float | None = None,
) -> float | None:
    """Return Qr(t); None when the controller is disabled.

    Exercise methods protocol is 2.5 -> 3.0 L/min. The results paragraph
    appears to say 3.0 -> 3.0; select 'results_text' to preserve that alternative.
    """
    key = _scenario_key(scenario)
    protocol = scenario_protocol(t_s, key)
    if not bool(protocol["control_enabled"]):
        return None
    mean = float(protocol["reference_mean_lpm"])
    amplitude = float(protocol["reference_amplitude_lpm"])
    period = float(protocol["period_s"]) if period_s is None else float(period_s)
    if not math.isfinite(period) or period <= 0.0:
        raise ValueError("period_s must be finite and positive")
    phase = DEFAULT_REFERENCE_PHASE_RAD if phase_rad is None else float(phase_rad)
    if not math.isfinite(phase):
        raise ValueError("phase_rad must be finite")
    if key in {"exercise", "transition_to_exercise"}:
        if exercise_interpretation == "results_text":
            mean = 3.0
        elif exercise_interpretation != "methods":
            raise ValueError("exercise_interpretation must be 'methods' or 'results_text'")
    return mean + amplitude * math.sin(2.0 * math.pi * float(t_s) / period + phase)

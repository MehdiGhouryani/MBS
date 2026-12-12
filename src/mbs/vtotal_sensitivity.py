"""Static sensitivity screen for the unresolved target V_total allocation.

This module does not implement a physiological transition. It compares a small
set of explicitly hypothetical volume-allocation patterns at a fixed CVS
state/phase while leaving all pressure-volume parameters unchanged.
"""
from __future__ import annotations

import math
from typing import Mapping, Sequence

STORAGE_NODES = (
    "P_pu", "P_pa", "P_la", "P_lv", "P_rv",
    "P_ra", "P_ao", "P_sa", "P_sv", "P_vc",
)
PRESSURE_NODES = (
    "P_la", "P_lv", "P_ra", "P_ao", "P_sa",
    "P_sv", "P_vc", "P_sc", "P_pc",
)
ALLOCATION_GROUPS = {
    "proportional_all_storage": STORAGE_NODES,
    "venous_only_stress_test": ("P_sv", "P_vc"),
    "vascular_only_stress_test": ("P_pu", "P_pa", "P_ao", "P_sa", "P_sv", "P_vc"),
}


def static_vtotal_allocation_screen(
    plant,
    initial_volumes_ml: Mapping[str, float],
    target_total_volume_ml: float,
    period_s: float,
    phase_samples: int = 81,
) -> dict:
    """Compare hypothetical static allocations for a fixed total-volume change.

    The function preserves positive storage volumes, exact total-volume
    accounting and the plant's existing V0/Ees/R parameters. It does not
    integrate the ODE, identify a transition rule, or assert that any profile
    matches the target paper's Simulink implementation.
    """
    if set(initial_volumes_ml) != set(STORAGE_NODES):
        raise ValueError("initial_volumes_ml must contain exactly the ten storage nodes")
    volumes = {key: float(initial_volumes_ml[key]) for key in STORAGE_NODES}
    if any(not math.isfinite(v) or v <= 0.0 for v in volumes.values()):
        raise ValueError("all initial storage volumes must be finite and positive")
    target = float(target_total_volume_ml)
    period = float(period_s)
    if not math.isfinite(target) or target <= 0.0:
        raise ValueError("target_total_volume_ml must be finite and positive")
    if not math.isfinite(period) or period <= 0.0:
        raise ValueError("period_s must be finite and positive")
    if isinstance(phase_samples, bool) or int(phase_samples) < 2:
        raise ValueError("phase_samples must be an integer >= 2")

    initial_total = sum(volumes.values())
    delta_total = target - initial_total
    if abs(delta_total) <= 1e-12:
        raise ValueError("target total volume must differ from the initial total")

    phases = [period * i / int(phase_samples) for i in range(int(phase_samples))]
    baseline_pressures = [plant.pressure_state(volumes, t) for t in phases]
    baseline_pressure_ranges = {
        key: {
            "minimum_mmHg": min(float(p[key]) for p in baseline_pressures),
            "maximum_mmHg": max(float(p[key]) for p in baseline_pressures),
        }
        for key in PRESSURE_NODES
    }

    profiles = {}
    for profile_name, eligible_nodes in ALLOCATION_GROUPS.items():
        eligible_total = sum(volumes[key] for key in eligible_nodes)
        if eligible_total <= 0.0:
            raise ValueError(f"allocation group {profile_name} has no positive volume")
        weights = {
            key: (volumes[key] / eligible_total if key in eligible_nodes else 0.0)
            for key in STORAGE_NODES
        }
        weight_sum = sum(weights.values())
        if not math.isclose(weight_sum, 1.0, rel_tol=0.0, abs_tol=1e-12):
            raise ArithmeticError(f"allocation weights for {profile_name} do not sum to one")

        post_volumes = {
            key: volumes[key] + delta_total * weights[key]
            for key in STORAGE_NODES
        }
        post_total = sum(post_volumes.values())
        mass_error = post_total - target
        minimum_volume = min(post_volumes.values())
        result = {
            "allocation_weights": weights,
            "post_volumes_ml": post_volumes,
            "post_total_volume_ml": post_total,
            "minimum_compartment_volume_ml": minimum_volume,
            "extended_volume_accounting_error_ml": mass_error,
        }
        if minimum_volume <= 0.0:
            result.update({
                "status": "INFEASIBLE_NONPOSITIVE_STORAGE_VOLUME",
                "negative_pressure_nodes": [],
                "pressure_ranges_mmHg": {},
            })
        else:
            pressure_trace = [plant.pressure_state(post_volumes, t) for t in phases]
            ranges = {
                key: {
                    "minimum_mmHg": min(float(p[key]) for p in pressure_trace),
                    "maximum_mmHg": max(float(p[key]) for p in pressure_trace),
                    "negative_phase_samples": sum(float(p[key]) < 0.0 for p in pressure_trace),
                }
                for key in PRESSURE_NODES
            }
            negative_nodes = [
                key for key, stats in ranges.items()
                if stats["minimum_mmHg"] < 0.0
            ]
            result.update({
                "status": (
                    "NEGATIVE_PRESSURE_IN_STATIC_SCREEN"
                    if negative_nodes else "NO_NEGATIVE_PRESSURE_IN_STATIC_SCREEN"
                ),
                "negative_pressure_nodes": negative_nodes,
                "pressure_ranges_mmHg": ranges,
            })
        profiles[profile_name] = result

    return {
        "screen_type": "STATIC_INSTANTANEOUS_ALLOCATION_SENSITIVITY_NOT_ODE",
        "physiological_validation": False,
        "target_mapping_claim": False,
        "initial_total_volume_ml": initial_total,
        "target_total_volume_ml": target,
        "total_volume_change_ml": delta_total,
        "cardiac_period_s": period,
        "phase_samples": int(phase_samples),
        "baseline_pressure_ranges_mmHg": baseline_pressure_ranges,
        "profiles": profiles,
        "interpretation": (
            "Allocation profiles are hypothetical stress tests only. They do not "
            "identify the target Simulink mechanism. Negative pressure results show "
            "that the tested allocation plus fixed pressure-volume parameters cannot "
            "be accepted as a physiological reproduction without further source "
            "evidence and parameter/state analysis."
        ),
    }

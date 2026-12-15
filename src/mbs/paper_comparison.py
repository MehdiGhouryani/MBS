"""Cycle statistics and comparisons with the published paper targets."""
from __future__ import annotations

import numpy as np

from .control_audit import sampled_control_metrics
from .vascular_audit import SYSTEMIC_PRESSURE_TERMS

PRESSURES = ("P_la", "P_ao", "P_lv")


def cycle_statistics(trace, signal, start_s, end_s):
    samples = trace[["time_s", signal]].dropna().to_numpy(dtype=float)
    times, values = samples.T
    if len(times) < 2 or np.any(np.diff(times) <= 0):
        raise ValueError(f"{signal}: expected distinct, increasing sample times")
    if times[0] > start_s + 1e-8 or times[-1] < end_s - 1e-8:
        raise ValueError(f"{signal}: missing samples for [{start_s}, {end_s}] s")

    inside = (times > start_s) & (times < end_s)
    cycle_times = np.r_[start_s, times[inside], end_s]
    cycle_values = np.r_[np.interp(start_s, times, values), values[inside], np.interp(end_s, times, values)]
    integral = np.dot(np.diff(cycle_times), (cycle_values[:-1] + cycle_values[1:]) / 2)
    return {
        "cycle_mean": float(integral / (end_s - start_s)),
        "cycle_min": float(cycle_values.min()),
        "cycle_max": float(cycle_values.max()),
    }


def compare_trace(trace, scenario, targets, period, end_s):
    pre = (60.0 - period, 60.0)
    post = (end_s - period, end_s)
    signals = ["speed_rpm", "systemic_flow_lpm", "pump_flow_lpm", *[f"{p}_mmHg" for p in PRESSURES]]
    pre_stats = {key: cycle_statistics(trace, key, *pre) for key in signals}
    post_stats = {key: cycle_statistics(trace, key, *post) for key in signals}
    result = {
        "comparison_windows_s": {"pre": pre, "post": post},
        "pre_mean": {key: stats["cycle_mean"] for key, stats in pre_stats.items()},
        "post_mean": {key: stats["cycle_mean"] for key, stats in post_stats.items()},
    }

    if all(key in trace for key in SYSTEMIC_PRESSURE_TERMS):
        terms = {key: cycle_statistics(trace, key, *post)["cycle_mean"] for key in SYSTEMIC_PRESSURE_TERMS}
        result["post_systemic_pressure_budget"] = {
            **terms, "closure_error_mmHg": sum(terms.values()) - result["post_mean"]["P_ao_mmHg"],
        }

    if "requested_pwm_duty" in trace:
        result["control_diagnostics"] = {
            name: sampled_control_metrics(trace, *window)
            for name, window in {"pre": pre, "transition": (60.0, 70.0), "post": post}.items()
        }

    if "estimated_flow_lpm" in trace:
        # Controller estimates are sampled and held through the terminal state.
        for label, signal in (("estimate_vs_actual", "pump_flow_lpm"), ("estimate_vs_reference", "reference_flow_lpm")):
            error = (trace["estimated_flow_lpm"].ffill() - trace[signal]).abs()
            result[f"{label}_mae_lpm"] = cycle_statistics(
                trace.assign(absolute_error=error), "absolute_error", *post,
            )["cycle_mean"]

    if scenario in targets["table_4"]:
        fields = {"Qp_lpm": "pump_flow_lpm", **{f"{key}_mmHg": f"{key}_mmHg" for key in PRESSURES}}
        comparison = {}
        for key, column in fields.items():
            target = targets["table_4"][scenario][key]
            stats = post_stats[column]
            comparison[key] = {
                "target": target, **stats,
                "mean_minus_target": stats["cycle_mean"] - target,
                "distance_to_cycle_range": max(stats["cycle_min"] - target, target - stats["cycle_max"], 0.0),
            }
        result["table4"] = comparison

    figure_targets = targets["figure_text_targets"].get(scenario)
    if figure_targets:
        trends = {}
        for signal in ("speed_rpm", "systemic_flow_lpm"):
            before, after = figure_targets[signal]
            model_delta = result["post_mean"][signal] - result["pre_mean"][signal]
            trends[signal] = {
                "paper_before": before, "paper_after": after, "model_delta": model_delta,
                "direction_agrees": bool(np.sign(model_delta) == np.sign(after - before)),
            }
        result["figure_text"] = {
            "source": targets["figure_text_targets"]["source"],
            "trend": trends, "paper_estimate_vs_actual_mae_lpm": figure_targets["estimate_vs_actual_mae_lpm"],
        }
    return result


def compare_raster_windows(trace, reference):
    """Compare like-for-like signals on the raster's original time axis."""
    for row in reference:
        signal = row["signal"]
        if signal not in trace:
            continue
        model = cycle_statistics(trace, signal, row["start_s"], row["end_s"])
        yield {
            **row,
            "model_mean": model["cycle_mean"],
            "model_min": model["cycle_min"],
            "model_max": model["cycle_max"],
            "model_mean_minus_raster_center": model["cycle_mean"] - row["center_mean"],
        }


RASTER_SCORE_WINDOWS_S = {"fit": (42.0, 70.0), "holdout": (72.0, 78.0)}


def raster_window_errors(comparisons):
    """Report per-signal MAE on disjoint fit and late-time holdout windows."""
    scores = {}
    for split, (start, end) in RASTER_SCORE_WINDOWS_S.items():
        split_errors = {}
        for row in comparisons:
            if start <= row["start_s"] and row["end_s"] <= end:
                split_errors.setdefault(row["signal"], []).append(
                    abs(row["model_mean_minus_raster_center"])
                )
        scores[split] = {
            signal: {"mae": float(np.mean(errors)), "windows": len(errors)}
            for signal, errors in split_errors.items()
        }
    return scores

"""Cycle diagnostics for the sampled flow controller."""
from __future__ import annotations

import numpy as np


def sampled_control_metrics(trace, start_s, end_s):
    columns = [
        "time_s", "pump_flow_lpm", "estimated_flow_lpm", "reference_flow_lpm",
        "requested_pwm_duty", "pwm_duty",
    ]
    commands = trace[columns].dropna()
    times = commands["time_s"].to_numpy()
    stops = np.r_[times[1:], trace["time_s"].iloc[-1]]
    duration = np.maximum(0.0, np.minimum(stops, end_s) - np.maximum(times, start_s))
    coverage = duration.sum()
    if not np.isclose(coverage, end_s - start_s, rtol=0.0, atol=1e-8):
        raise ValueError(f"Controller trace does not cover [{start_s}, {end_s}]")

    def mean(values):
        return float(np.dot(duration, values) / coverage)

    estimate_error = commands["estimated_flow_lpm"] - commands["pump_flow_lpm"]
    tracking_error = commands["estimated_flow_lpm"] - commands["reference_flow_lpm"]
    actual_tracking_error = commands["pump_flow_lpm"] - commands["reference_flow_lpm"]
    clipped = commands["pwm_duty"] - commands["requested_pwm_duty"]
    return {
        "estimate_bias_lpm": mean(estimate_error),
        "estimate_mae_lpm": mean(abs(estimate_error)),
        "estimated_tracking_mae_lpm": mean(abs(tracking_error)),
        "actual_tracking_mae_lpm": mean(abs(actual_tracking_error)),
        "lower_pwm_clipped_fraction": mean(clipped > 1e-9),
        "upper_pwm_clipped_fraction": mean(clipped < -1e-9),
    }

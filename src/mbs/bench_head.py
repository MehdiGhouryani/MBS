"""Fit the article's head equation to independent VentrAssist bench curves."""
from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np


def fit_bench_head(path: Path, baseline_head: dict[str, float]) -> dict:
    with path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    speeds = np.array([float(row["rpm"]) for row in rows])
    flows = np.array([float(row["flow_lpm"]) for row in rows])
    head = np.array([float(row["head_mmHg"]) for row in rows])
    split = np.array([row["split"] for row in rows])
    if not len(rows) or not np.isfinite(np.r_[speeds, flows, head]).all():
        raise ValueError("Bench curve data must contain finite values")
    fit, holdout = split == "fit", split == "holdout"
    if not all(fit | holdout) or not any(fit) or not any(holdout):
        raise ValueError("Both fit and holdout speed groups are required")
    if set(speeds[fit]) & set(speeds[holdout]):
        raise ValueError("Whole speed curves must be held out together")

    design = np.column_stack((np.ones(len(rows)), flows**3, (speeds * math.tau / 60)**2))
    names = ("e_mm_hg", "f_mm_hg_per_lpm3", "g_mm_hg_per_rad_s2")
    coefficient, _, rank, _ = np.linalg.lstsq(design[fit], head[fit], rcond=None)
    if rank != 3 or coefficient[1] > 0 or coefficient[2] <= 0:
        raise ValueError("Bench data did not identify a decreasing-flow, increasing-speed head curve")
    residual = design @ coefficient - head
    baseline_residual = design @ np.array([baseline_head[key] for key in names]) - head
    return {
        "source": "Stanfield (2012), Figure 2.2, Centrifugal 2 (VentrAssist), digitized bench data",
        "parameters": dict(zip(names, map(float, coefficient))),
        "observed_ranges": {"rpm": [float(speeds.min()), float(speeds.max())],
                            "flow_lpm": [float(flows.min()), float(flows.max())]},
        "partition_metrics": {
            name: {
                "points": int(mask.sum()), "rpm": sorted(map(int, np.unique(speeds[mask]))),
                "fit_mae_mmHg": float(np.mean(np.abs(residual[mask]))),
                "baseline_mae_mmHg": float(np.mean(np.abs(baseline_residual[mask]))),
            }
            for name, mask in (("fit", fit), ("holdout", holdout))
        },
    }

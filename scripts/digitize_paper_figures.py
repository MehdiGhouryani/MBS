"""Regenerate documented raster-derived comparison windows and Figure 5 bounds."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mbs.figure_digitization import AxisCalibration, digitize_trace

EVIDENCE = ROOT / "paper/evidence"


def read_source(directory, asset, metadata):
    path = directory / f"{asset}-550.jpg"
    if hashlib.sha256(path.read_bytes()).hexdigest() != metadata["sha256"]:
        raise ValueError(f"Unexpected raster bytes: {path}")
    with Image.open(path) as source:
        return np.asarray(source.convert("RGB"), dtype=np.int16)


def extract_pixels(image, roi, color, threshold=130):
    left, right, top, bottom = roi
    patch = image[top:bottom + 1, left:right + 1]
    dark = patch.mean(axis=2) < threshold
    blue = patch[:, :, 2] - patch[:, :, 0] > 24
    mask = {"dark": dark, "blue": blue, "overlay": dark | blue}[color]
    y, x = np.nonzero(mask)
    return np.column_stack((x + left, y + top))


def calibrated(points, panel, uncertainty):
    x_axis = AxisCalibration.from_ticks(*panel["x_ticks"])
    y_axis = AxisCalibration.from_ticks(*panel["y_ticks"])
    return digitize_trace(points, x_axis, y_axis, uncertainty)


def panel_windows(images, settings):
    for panel in settings["panels"]:
        color = "overlay" if panel["signal"] == "flow_overlay_lpm" else "dark"
        pixels = extract_pixels(images[panel["asset"]], panel["roi"], color, panel["dark_threshold"])
        trace = calibrated(pixels, panel, settings["pixel_uncertainty_px"])
        for start, end in settings["windows_s"]:
            selected = (trace.x >= start) & (trace.x < end)
            if np.unique(pixels[selected, 0]).size < 4:
                raise ValueError(f"Panel {panel['panel']}: insufficient trace pixels in {start}–{end} s")
            values = trace.y[selected]
            x_pixels, y_pixels = pixels[selected].T
            centers = [np.median(values[x_pixels == x]) for x in np.unique(x_pixels)]
            yield {
                "panel": panel["panel"],
                "scenario": "hf_rest" if panel["panel"].startswith("6") else "hf_exercise",
                "signal": panel["signal"], "start_s": start, "end_s": end,
                "center_mean": float(np.mean(centers)), "raster_min": float(values.min()),
                "raster_max": float(values.max()), "columns": len(centers),
                "ink_y_min_px": int(y_pixels.min()), "ink_y_max_px": int(y_pixels.max()),
                "time_pixel_uncertainty_s": float(trace.sigma_x[0]),
                "value_pixel_uncertainty": float(trace.sigma_y[0]),
            }


def pv_bounds(images, settings):
    panel = settings["pv_figure_5"]
    for label, curve in panel["curves"].items():
        pixels = extract_pixels(images[panel["asset"]], curve["roi"], curve["color"])
        trace = calibrated(pixels, panel, settings["pixel_uncertainty_px"])
        yield {
            "panel": "5", "curve": label, "lv_volume_min_ml": float(trace.x.min()),
            "lv_volume_max_ml": float(trace.x.max()), "lv_pressure_min_mmHg": float(trace.y.min()),
            "lv_pressure_max_mmHg": float(trace.y.max()),
            "volume_pixel_uncertainty_ml": float(trace.sigma_x[0]),
            "pressure_pixel_uncertainty_mmHg": float(trace.sigma_y[0]),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=EVIDENCE)
    args = parser.parse_args()
    settings = json.loads((EVIDENCE / "figure_raster_calibration.json").read_text())
    images = {
        asset: read_source(args.source_dir, asset, metadata)
        for asset, metadata in settings["assets"].items()
    }
    windows = pd.DataFrame(panel_windows(images, settings))
    bounds = pd.DataFrame(pv_bounds(images, settings))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    windows.to_csv(args.output_dir / "figure_reference_windows.csv", index=False, float_format="%.5f")
    bounds.to_csv(args.output_dir / "figure5_pv_bounds.csv", index=False, float_format="%.5f")
    print(f"panels={windows.panel.nunique()} windows={len(windows)} pv_curves={len(bounds)}")


if __name__ == "__main__":
    main()

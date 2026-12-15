"""Traceable pixel-to-data calibration helpers for paper figure digitization.

No paper trace values are embedded here. Calibrations must be built from
visible axis ticks, and the pixel uncertainty must be carried with each point.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Sequence

import numpy as np


class DigitizationError(ValueError):
    """Raised for invalid axis ticks or digitized pixel coordinates."""


@dataclass(frozen=True)
class AxisCalibration:
    """Least-squares mapping from pixel coordinates to a linear/log data axis.

    Pixel coordinates may increase or decrease with data values. This handles
    the inverted vertical pixel axis without a special-case sign convention.
    """

    scale: Literal["linear", "log"]
    slope: float
    intercept: float
    rms_residual_transformed: float
    tick_count: int

    @classmethod
    def from_ticks(
        cls,
        pixel_positions: Sequence[float],
        values: Sequence[float],
        scale: Literal["linear", "log"] = "linear",
    ) -> "AxisCalibration":
        pixels = np.asarray(pixel_positions, dtype=float).reshape(-1)
        data = np.asarray(values, dtype=float).reshape(-1)
        if scale not in {"linear", "log"}:
            raise DigitizationError("scale must be 'linear' or 'log'")
        if pixels.size < 2 or data.size != pixels.size:
            raise DigitizationError("at least two matching pixel/value ticks are required")
        if not np.all(np.isfinite(pixels)) or not np.all(np.isfinite(data)):
            raise DigitizationError("axis ticks must be finite")
        if np.unique(pixels).size != pixels.size or np.unique(data).size != data.size:
            raise DigitizationError("pixel positions and tick values must be unique")
        if scale == "log":
            if np.any(data <= 0.0):
                raise DigitizationError("log-axis tick values must be positive")
            transformed = np.log(data)
        else:
            transformed = data
        slope, intercept = np.polyfit(pixels, transformed, 1)
        if not np.isfinite(slope) or abs(float(slope)) <= 1e-15:
            raise DigitizationError("axis calibration is degenerate")
        residuals = transformed - (slope * pixels + intercept)
        rms = float(np.sqrt(np.mean(residuals**2)))
        return cls(
            scale=scale,
            slope=float(slope),
            intercept=float(intercept),
            rms_residual_transformed=rms,
            tick_count=int(pixels.size),
        )

    def pixel_to_value(self, pixel: float | Sequence[float]) -> float | np.ndarray:
        coordinates = np.asarray(pixel, dtype=float)
        if not np.all(np.isfinite(coordinates)):
            raise DigitizationError("pixel coordinates must be finite")
        transformed = self.slope * coordinates + self.intercept
        values = np.exp(transformed) if self.scale == "log" else transformed
        return float(values) if values.ndim == 0 else values

    def pixel_uncertainty_to_value(
        self,
        pixel: float | Sequence[float],
        uncertainty_px: float | Sequence[float],
    ) -> float | np.ndarray:
        coordinates = np.asarray(pixel, dtype=float)
        sigma_px = np.asarray(uncertainty_px, dtype=float)
        if not np.all(np.isfinite(coordinates)) or not np.all(np.isfinite(sigma_px)):
            raise DigitizationError("pixel coordinates and uncertainties must be finite")
        if np.any(sigma_px < 0.0):
            raise DigitizationError("pixel uncertainty must be non-negative")
        value = np.asarray(self.pixel_to_value(coordinates), dtype=float)
        if sigma_px.ndim > 0 and sigma_px.shape != coordinates.shape:
            raise DigitizationError("uncertainty array must match the pixel coordinate shape")
        if self.scale == "linear":
            sigma_value = np.broadcast_to(abs(self.slope) * sigma_px, coordinates.shape)
        else:
            # First-order propagation through value = exp(slope*pixel + intercept).
            sigma_value = value * abs(self.slope) * sigma_px
        return float(sigma_value) if np.asarray(sigma_value).ndim == 0 else sigma_value


@dataclass(frozen=True)
class DigitizedTrace:
    """Digitized x/y coordinates with first-order uncertainty estimates."""

    x: np.ndarray
    y: np.ndarray
    sigma_x: np.ndarray
    sigma_y: np.ndarray


def digitize_trace(
    pixel_points: Sequence[Sequence[float]],
    x_axis: AxisCalibration,
    y_axis: AxisCalibration,
    pixel_uncertainty_px: float | tuple[float, float] = 0.5,
) -> DigitizedTrace:
    """Convert an ordered sequence of (x_pixel, y_pixel) points to data units."""
    points = np.asarray(pixel_points, dtype=float)
    if points.ndim != 2 or points.shape[1] != 2 or points.shape[0] < 2:
        raise DigitizationError("pixel_points must have shape (n>=2, 2)")
    if not np.all(np.isfinite(points)):
        raise DigitizationError("pixel_points must be finite")
    if np.isscalar(pixel_uncertainty_px):
        sigma_x_px = sigma_y_px = float(pixel_uncertainty_px)
    else:
        if len(pixel_uncertainty_px) != 2:
            raise DigitizationError("pixel_uncertainty_px tuple must be (sigma_x, sigma_y)")
        sigma_x_px, sigma_y_px = map(float, pixel_uncertainty_px)
    if not np.isfinite(sigma_x_px) or not np.isfinite(sigma_y_px):
        raise DigitizationError("pixel uncertainties must be finite")
    if sigma_x_px < 0.0 or sigma_y_px < 0.0:
        raise DigitizationError("pixel uncertainties must be non-negative")
    x_px, y_px = points[:, 0], points[:, 1]
    return DigitizedTrace(
        x=np.asarray(x_axis.pixel_to_value(x_px), dtype=float),
        y=np.asarray(y_axis.pixel_to_value(y_px), dtype=float),
        sigma_x=np.asarray(x_axis.pixel_uncertainty_to_value(x_px, sigma_x_px), dtype=float),
        sigma_y=np.asarray(y_axis.pixel_uncertainty_to_value(y_px, sigma_y_px), dtype=float),
    )

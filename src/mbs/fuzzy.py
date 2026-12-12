"""Mamdani Fuzzy-PI building block based on the target paper's Table 2.

The seven-set rule table is transcribed from the article. Figure 3 vertices are
not tabulated; an explicitly provisional visual approximation is provided as
a separate JSON config, with unquantified digitization uncertainty.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Mapping, Sequence

import numpy as np


LINGUISTIC_LABELS = ("NG3", "NG2", "NG1", "Z", "PO1", "PO2", "PO3")

# Rows: error; columns: delta-error. Transcribed from Bakouri et al. (2022), Table 2.
TARGET_RULE_TABLE = (
    ("NG3", "NG3", "NG3", "NG2", "NG1", "NG1", "Z"),
    ("NG3", "NG3", "NG2", "NG1", "NG1", "Z", "PO1"),
    ("NG3", "NG2", "NG1", "NG1", "Z", "PO1", "PO1"),
    ("NG2", "NG1", "NG1", "Z", "PO1", "PO1", "PO2"),
    ("NG1", "NG1", "Z", "PO1", "PO1", "PO2", "PO3"),
    ("NG1", "Z", "PO1", "PO1", "PO2", "PO3", "PO3"),
    ("Z", "PO1", "PO1", "PO2", "PO3", "PO3", "PO3"),
)


class FuzzyDomainError(ValueError):
    """Raised for invalid membership definitions or inference inputs."""


@dataclass(frozen=True)
class TriangleMembership:
    """Triangular membership, including left/right shoulders."""

    left: float
    peak: float
    right: float

    def __post_init__(self) -> None:
        vals = (float(self.left), float(self.peak), float(self.right))
        if not all(np.isfinite(vals)) or not vals[0] <= vals[1] <= vals[2] or vals[0] == vals[2]:
            raise FuzzyDomainError("membership vertices must be finite with left <= peak <= right and left < right")

    def value(self, x: float) -> float:
        x = float(x)
        if not np.isfinite(x):
            raise FuzzyDomainError("membership input must be finite")
        if x < self.left or x > self.right:
            return 0.0
        if x == self.peak:
            return 1.0
        if x < self.peak:
            if self.left == self.peak:
                return 1.0
            return float((x - self.left) / (self.peak - self.left))
        if self.peak == self.right:
            return 1.0
        return float((self.right - x) / (self.right - self.peak))


@dataclass(frozen=True)
class TrapezoidMembership:
    """Trapezoidal membership with optional left/right shoulder plateaus."""

    left: float
    left_top: float
    right_top: float
    right: float

    def __post_init__(self) -> None:
        vals = tuple(float(v) for v in (self.left, self.left_top, self.right_top, self.right))
        if not all(np.isfinite(vals)) or not vals[0] <= vals[1] <= vals[2] <= vals[3] or vals[0] == vals[3]:
            raise FuzzyDomainError("trapezoid vertices must be finite and ordered with left < right")

    def value(self, x: float) -> float:
        x = float(x)
        if not np.isfinite(x):
            raise FuzzyDomainError("membership input must be finite")
        if x < self.left or x > self.right:
            return 0.0
        if self.left_top <= x <= self.right_top:
            return 1.0
        if x < self.left_top:
            if self.left == self.left_top:
                return 1.0
            return float((x - self.left) / (self.left_top - self.left))
        if self.right_top == self.right:
            return 1.0
        return float((self.right - x) / (self.right - self.right_top))


class MamdaniFIS:
    """Seven-by-seven Mamdani min/max inference with discrete centroid."""

    def __init__(
        self,
        error_memberships: Mapping[str, TriangleMembership | TrapezoidMembership],
        delta_error_memberships: Mapping[str, TriangleMembership | TrapezoidMembership],
        output_memberships: Mapping[str, TriangleMembership | TrapezoidMembership],
        output_universe: Sequence[float],
        rule_table: Sequence[Sequence[str]] = TARGET_RULE_TABLE,
    ) -> None:
        for name, sets in (
            ("error_memberships", error_memberships),
            ("delta_error_memberships", delta_error_memberships),
            ("output_memberships", output_memberships),
        ):
            if set(sets) != set(LINGUISTIC_LABELS):
                raise FuzzyDomainError(f"{name} must define exactly {LINGUISTIC_LABELS}")
        rules = tuple(tuple(row) for row in rule_table)
        if len(rules) != 7 or any(len(row) != 7 for row in rules):
            raise FuzzyDomainError("rule_table must be 7x7")
        if any(label not in LINGUISTIC_LABELS for row in rules for label in row):
            raise FuzzyDomainError("rule_table contains an unknown output label")
        universe = np.asarray(output_universe, dtype=float).reshape(-1)
        if universe.size < 3 or not np.all(np.isfinite(universe)) or np.any(np.diff(universe) <= 0):
            raise FuzzyDomainError("output_universe must be finite, strictly increasing, and contain >=3 points")
        self.error_sets = dict(error_memberships)
        self.delta_sets = dict(delta_error_memberships)
        self.output_sets = dict(output_memberships)
        self.output_universe = universe
        self.rule_table = rules
        self._output_curves = {
            label: np.asarray([self.output_sets[label].value(x) for x in universe])
            for label in LINGUISTIC_LABELS
        }

    def infer(self, error: float, delta_error: float) -> float:
        """Return crisp fuzzy output using min implication, max aggregation, COA."""
        error_mu = {k: v.value(error) for k, v in self.error_sets.items()}
        delta_mu = {k: v.value(delta_error) for k, v in self.delta_sets.items()}
        aggregate = np.zeros_like(self.output_universe)
        for i, e_label in enumerate(LINGUISTIC_LABELS):
            for j, de_label in enumerate(LINGUISTIC_LABELS):
                strength = min(error_mu[e_label], delta_mu[de_label])
                if strength <= 0.0:
                    continue
                out_label = self.rule_table[i][j]
                clipped = np.minimum(strength, self._output_curves[out_label])
                aggregate = np.maximum(aggregate, clipped)
        area = float(np.sum(aggregate))
        if area <= 0.0:
            raise FuzzyDomainError("no rule fired; check input membership coverage")
        return float(np.sum(self.output_universe * aggregate) / area)


def fis_from_vertex_config(config: Mapping[str, object]) -> MamdaniFIS:
    """Build a FIS from explicit 3-vertex triangles or 4-vertex trapezoids."""
    def parse_sets(key: str):
        raw = config.get(key)
        if not isinstance(raw, Mapping):
            raise FuzzyDomainError(f"missing membership map: {key}")
        result = {}
        for label, vertices in raw.items():
            values = tuple(float(v) for v in vertices)
            if len(values) == 3:
                result[str(label)] = TriangleMembership(*values)
            elif len(values) == 4:
                result[str(label)] = TrapezoidMembership(*values)
            else:
                raise FuzzyDomainError(f"{key}.{label} must contain 3 or 4 vertices")
        return result

    universe_cfg = config.get("output_universe")
    if not isinstance(universe_cfg, Mapping):
        raise FuzzyDomainError("output_universe config is required")
    low = float(universe_cfg["minimum"])
    high = float(universe_cfg["maximum"])
    samples = int(universe_cfg["samples"])
    if samples < 3 or high <= low:
        raise FuzzyDomainError("invalid output_universe configuration")
    return MamdaniFIS(
        parse_sets("input_error"),
        parse_sets("input_delta_error"),
        parse_sets("output_delta_pwm"),
        np.linspace(low, high, samples),
    )


def load_fis_vertex_config(path: str | Path) -> tuple[MamdaniFIS, dict]:
    """Load FIS vertices and return both the FIS and its provenance metadata."""
    with Path(path).open(encoding="utf-8") as stream:
        config = json.load(stream)
    return fis_from_vertex_config(config), config


@dataclass(frozen=True)
class FuzzyPIOutput:
    error_lpm: float
    delta_error_lpm: float
    scaled_error: float
    scaled_delta_error: float
    delta_pwm: float
    pwm_command: float


class FuzzyPIController:
    """Stateful Fuzzy-PI block following the Figure 2 signal ordering.

    The published gains scale the two FIS inputs: Ki*error and Kp*delta_error.
    The FIS produces delta_PWM, which is accumulated as in Eq. (12). Actuator
    saturation and PWM-to-terminal-voltage conversion are explicit caller
    responsibilities because the paper does not quantify them.
    """

    def __init__(
        self,
        fis: MamdaniFIS,
        kp: float,
        ki: float,
        initial_pwm_command: float,
        initial_error_lpm: float,
        clip_fis_inputs: bool = False,
    ) -> None:
        vals = np.asarray([kp, ki, initial_pwm_command, initial_error_lpm], dtype=float)
        if not np.all(np.isfinite(vals)) or kp < 0.0 or ki < 0.0:
            raise FuzzyDomainError("controller gains and initial values must be finite; gains non-negative")
        self.fis = fis
        self.kp = float(kp)
        self.ki = float(ki)
        self.pwm_command = float(initial_pwm_command)
        self.previous_error = float(initial_error_lpm)
        self.clip_fis_inputs = bool(clip_fis_inputs)

        def plateau_bounds(sets):
            lower = [
                float(getattr(m, "left_top", getattr(m, "peak", m.left)))
                for m in sets.values()
            ]
            upper = [
                float(getattr(m, "right_top", getattr(m, "peak", m.right)))
                for m in sets.values()
            ]
            return min(lower), max(upper)

        self.error_input_bounds = plateau_bounds(fis.error_sets)
        self.delta_input_bounds = plateau_bounds(fis.delta_sets)

    def step(self, reference_flow_lpm: float, estimated_flow_lpm: float) -> FuzzyPIOutput:
        values = np.asarray([reference_flow_lpm, estimated_flow_lpm], dtype=float)
        if not np.all(np.isfinite(values)):
            raise FuzzyDomainError("reference and estimated flow must be finite")
        error = float(reference_flow_lpm - estimated_flow_lpm)
        delta_error = float(error - self.previous_error)
        scaled_error = self.ki * error
        scaled_delta_error = self.kp * delta_error
        if self.clip_fis_inputs:
            scaled_error = float(np.clip(scaled_error, *self.error_input_bounds))
            scaled_delta_error = float(np.clip(scaled_delta_error, *self.delta_input_bounds))
        delta_pwm = self.fis.infer(scaled_error, scaled_delta_error)
        self.pwm_command += delta_pwm
        self.previous_error = error
        return FuzzyPIOutput(
            error_lpm=error,
            delta_error_lpm=delta_error,
            scaled_error=scaled_error,
            scaled_delta_error=scaled_delta_error,
            delta_pwm=delta_pwm,
            pwm_command=self.pwm_command,
        )


def incremental_pi_output(error: float, delta_error: float, kp: float, ki: float) -> float:
    """Target paper Eq. (8): delta_u_PWM = Kp*delta_error + Ki*error."""
    values = np.asarray([error, delta_error, kp, ki], dtype=float)
    if not np.all(np.isfinite(values)):
        raise FuzzyDomainError("PI inputs and gains must be finite")
    if kp < 0.0 or ki < 0.0:
        raise FuzzyDomainError("PI gains must be non-negative")
    return float(kp * delta_error + ki * error)

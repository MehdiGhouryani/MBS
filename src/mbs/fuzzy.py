"""Mamdani Fuzzy-PI building block based on the target paper's Table 2.

The seven-set rule table is transcribed from the article. Figure 3 does not
publish numeric membership vertices, so callers must provide digitized
vertices explicitly. The module deliberately supplies no guessed FIS defaults.
"""
from __future__ import annotations

from dataclasses import dataclass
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


class MamdaniFIS:
    """Seven-by-seven Mamdani min/max inference with discrete centroid."""

    def __init__(
        self,
        error_memberships: Mapping[str, TriangleMembership],
        delta_error_memberships: Mapping[str, TriangleMembership],
        output_memberships: Mapping[str, TriangleMembership],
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


def incremental_pi_output(error: float, delta_error: float, kp: float, ki: float) -> float:
    """Target paper Eq. (8): delta_u_PWM = Kp*delta_error + Ki*error."""
    values = np.asarray([error, delta_error, kp, ki], dtype=float)
    if not np.all(np.isfinite(values)):
        raise FuzzyDomainError("PI inputs and gains must be finite")
    if kp < 0.0 or ki < 0.0:
        raise FuzzyDomainError("PI gains must be non-negative")
    return float(kp * delta_error + ki * error)

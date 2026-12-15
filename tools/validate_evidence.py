#!/usr/bin/env python3
"""Fast integrity checks for the paper-evidence register (standard library only)."""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "paper/evidence/paper_evidence_v1_0_21.csv"
CONFLICTS = ROOT / "paper/evidence/source_conflicts_v1_0_21.csv"


def read_rows(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def main() -> int:
    evidence = read_rows(EVIDENCE)
    conflicts = read_rows(CONFLICTS)
    assert len(evidence) == 34, f"expected 34 evidence anchors, got {len(evidence)}"
    assert len(conflicts) == 10, f"expected 10 source conflicts, got {len(conflicts)}"
    required = {"id", "scenario", "signal", "value", "unit", "evidence_type", "source", "objective_role"}
    assert required.issubset(evidence[0]), "evidence schema is incomplete"
    ids = [row["id"] for row in evidence]
    assert len(ids) == len(set(ids)), "duplicate evidence IDs"
    conflict_ids = [row["id"] for row in conflicts]
    assert len(conflict_ids) == len(set(conflict_ids)), "duplicate conflict IDs"
    signal_names = {row["signal"] for row in evidence}
    assert {"Qr_mean", "Qs", "Qhat_vs_Qp_MAE"}.issubset(signal_names)
    print(
        f"PASS: {len(evidence)} evidence anchors; {len(conflicts)} source conflicts; "
        "schemas and signal separation valid."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Explicit Table 3 baseline construction for the target CVS kernel.

The four Table 3 quantities are not equally represented in the current runtime:
Ees_lv, Ees_rv and R_sa are active CVS parameters; V_total is carried as
metadata because the recovered kernel has no total-volume constraint.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import json
import math
from pathlib import Path
from typing import Any, Mapping

from .legacy_plant import load_target_plant


@dataclass(frozen=True)
class TargetTable3Baseline:
    """A target Table 3 parameter row plus a separately configured CVS plant."""

    case: str
    v_total_ml: float
    ees_lv_mmHg_per_ml: float
    ees_rv_mmHg_per_ml: float
    r_sa_mmHg_s_per_ml: float
    plant: Any = field(compare=False, repr=False)
    source: str = ""
    v_total_runtime_status: str = "METADATA_ONLY_NOT_APPLIED_TO_CVS_RUNTIME"


def _case_key(case: str) -> str:
    key = str(case).strip().lower().replace("-", "_").replace(" ", "_")
    if key in {"hf", "heartfailure"}:
        return "heart_failure"
    if key not in {"healthy", "heart_failure"}:
        raise ValueError("case must be 'healthy' or 'heart_failure' (aliases: 'hf')")
    return key


def load_target_table3_baseline(case: str) -> TargetTable3Baseline:
    """Build an isolated plant using the exact Table 3 Ees and Rsa row.

    The remaining CVS parameters retain their existing Lim/Smith/inferred
    provenance from the selected V1.0.15 kernel. V_total is returned as
    metadata only: it is not injected into pressure_state() or volume_rhs().
    All three transition protocols in target Section 2.5 use the HF row as
    their starting parameterization; the Healthy row is a separate reference.
    """
    key = _case_key(case)
    root = Path(__file__).resolve().parents[2]
    config_path = root / "config" / "target_paper_scenarios_v1_0_17.json"
    if not config_path.is_file():
        raise FileNotFoundError(f"target Table 3 configuration not found: {config_path}")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    try:
        values = config["table_3"][key]
    except (KeyError, TypeError) as exc:
        raise ValueError(f"missing Table 3 baseline row: {key}") from exc

    v_total = float(values["V_total_ml"])
    ees_lv = float(values["Ees_lv_mmHg_per_ml"])
    ees_rv = float(values["Ees_rv_mmHg_per_ml"])
    r_sa = float(values["R_sa_mmHg_s_per_ml"])
    for name, value in (
        ("V_total_ml", v_total),
        ("Ees_lv_mmHg_per_ml", ees_lv),
        ("Ees_rv_mmHg_per_ml", ees_rv),
        ("R_sa_mmHg_s_per_ml", r_sa),
    ):
        if not math.isfinite(value) or value <= 0.0:
            raise ValueError(f"Table 3 {name} must be finite and positive")

    baseline_plant = load_target_plant()
    cardiac = {
        name: dict(parameters) if isinstance(parameters, Mapping) else parameters
        for name, parameters in baseline_plant.base_cardiac.items()
    }
    cardiac["lv"]["Ees"] = ees_lv
    cardiac["rv"]["Ees"] = ees_rv
    resistances = dict(baseline_plant.base_resistances)
    resistances["R_sa"] = r_sa

    plant = type(baseline_plant)(
        use_target_eq4=baseline_plant.use_target_eq4,
        pulmonary_split=baseline_plant.pulmonary_split,
        base_cardiac=cardiac,
        base_resistances=resistances,
        base_vessels=baseline_plant.base_vessels,
    )
    return TargetTable3Baseline(
        case=key,
        v_total_ml=v_total,
        ees_lv_mmHg_per_ml=ees_lv,
        ees_rv_mmHg_per_ml=ees_rv,
        r_sa_mmHg_s_per_ml=r_sa,
        plant=plant,
        source=str(config.get("source", "")),
    )

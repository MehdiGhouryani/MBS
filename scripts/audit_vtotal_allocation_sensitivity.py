#!/usr/bin/env python3
"""Run the static HF/Rest V_total allocation sensitivity screen."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mbs.scenarios import scenario_protocol
from mbs.target_baselines import load_target_table3_baseline
from mbs.vtotal_sensitivity import static_vtotal_allocation_screen


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        default=str(ROOT / "reports" / "MBS_V1_0_21_VTOTAL_ALLOCATION_SENSITIVITY.json"),
    )
    args = parser.parse_args()

    candidates_path = ROOT / "config" / "transition_initial_state_candidates_v1_0_21.json"
    candidates = json.loads(candidates_path.read_text(encoding="utf-8"))
    candidate = candidates["scenarios"]["hf_rest_pretransition_proxy"]
    start = scenario_protocol(60.0, "hf_rest")
    end = scenario_protocol(70.0, "hf_rest")
    baseline = load_target_table3_baseline("heart_failure")

    result = static_vtotal_allocation_screen(
        plant=baseline.plant,
        initial_volumes_ml=candidate["compartment_volumes_ml"],
        target_total_volume_ml=float(end["V_total_ml"]),
        period_s=float(start["period_s"]),
    )
    result["source_candidate"] = "config/transition_initial_state_candidates_v1_0_21.json::hf_rest_pretransition_proxy"
    result["candidate_metadata"] = {
        "source_release": candidates["source_release"],
        "method": candidates["method"],
        "status": candidate["status"],
        "poincare_cycles": candidate["poincare_cycles"],
        "prescribed_Qp_lpm_proxy": candidate["prescribed_Qp_lpm_proxy"],
        "important_limitations": candidates["important_limitations"],
    }
    result["target_protocol"] = {
        "scenario": "hf_rest",
        "start_V_total_ml": float(start["V_total_ml"]),
        "end_V_total_ml": float(end["V_total_ml"]),
        "transition_start_s": 60.0,
        "transition_end_s": 70.0,
    }
    result["baseline_parameters"] = {
        "Ees_lv_mmHg_per_ml": baseline.ees_lv_mmHg_per_ml,
        "Ees_rv_mmHg_per_ml": baseline.ees_rv_mmHg_per_ml,
        "R_sa_mmHg_s_per_ml": baseline.r_sa_mmHg_s_per_ml,
        "V_total_runtime_status": baseline.v_total_runtime_status,
    }
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Static V_total allocation screen: {output}")
    for name, profile in result["profiles"].items():
        print({
            "profile": name,
            "status": profile["status"],
            "minimum_volume_ml": profile["minimum_compartment_volume_ml"],
            "negative_pressure_nodes": profile["negative_pressure_nodes"],
            "mass_error_ml": profile["extended_volume_accounting_error_ml"],
        })
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

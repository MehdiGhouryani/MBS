"""Measure one-at-a-time volume and exercise schedule sensitivity."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from run_paper_simulation import read_config, run_scenario, scenario_parameter_provider

CASES = {
    "rest_baseline": ("hf_rest", None, ()),
    "rest_70": ("hf_rest", 0.70, ()),
    "rest_95": ("hf_rest", 0.95, ()),
    "exercise_baseline": ("hf_exercise", None, ()),
    "exercise_fixed_resistance": ("hf_exercise", None, ("R_sa",)),
    "exercise_fixed_reference_mean": ("hf_exercise", None, ("reference_mean_lpm",)),
    "exercise_fixed_elastance": ("hf_exercise", None, ("Ees_lv", "Ees_rv")),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=CASES, action="append", help="Repeat to select multiple cases.")
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/protocol_sensitivity"))
    args = parser.parse_args()
    config = read_config("approximate_paper_simulation.json")
    candidates = read_config("transition_initial_state_candidates_v1_0_21.json")["scenarios"]
    targets = read_config("target_paper_scenarios_v1_0_17.json")
    failed = False
    for case in dict.fromkeys(args.case or CASES):
        scenario, fraction, fields = CASES[case]
        profile = dict(config)
        if fraction is not None:
            profile["vascular_unstressed_reduction_fraction"] = fraction
        protocol = scenario_parameter_provider(scenario)
        frozen = {field: protocol(0.0)[field] for field in fields}

        def schedule(time_s):
            return {**protocol(time_s), **frozen}

        out = args.output_dir / case
        out.mkdir(parents=True, exist_ok=True)
        report = run_scenario(scenario, profile, candidates, targets, out, schedule=schedule)
        report.update(case=case, frozen_inputs=frozen, profile=profile)
        (out / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        failed |= report["status"] != "COMPLETE"
        trend = report.get("figure_text", {}).get("trend", {}).get("systemic_flow_lpm", {})
        print(json.dumps({
            "case": case, "status": report["status"], "end_time_s": report.get("end_time_s"),
            "post_aortic_pressure_mmHg": report.get("post_mean", {}).get("P_ao_mmHg"),
            "systemic_flow_delta_lpm": trend.get("model_delta"),
            "mass_error_ml": report.get("mass_error_ml"),
            **({"detail": report["detail"]} if report["status"] != "COMPLETE" else {}),
        }), flush=True)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())

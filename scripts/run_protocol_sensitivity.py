"""Run one-at-a-time paper-protocol and pump-hydraulics experiments."""
from __future__ import annotations

import argparse
from copy import deepcopy
from dataclasses import dataclass
import json
from pathlib import Path

from run_paper_simulation import read_config, run_scenario, scenario_parameter_provider

@dataclass(frozen=True)
class Experiment:
    scenario: str
    frozen_fields: tuple[str, ...] = ()
    fraction: float | None = None
    head_offset_mmHg: float | None = None
    cannula_resistance_factor: float | None = None


PROTOCOL_CASES = {
    "rest_baseline": Experiment("hf_rest"),
    "rest_70": Experiment("hf_rest", fraction=0.70),
    "rest_95": Experiment("hf_rest", fraction=0.95),
    "exercise_baseline": Experiment("hf_exercise"),
    "exercise_fixed_resistance": Experiment("hf_exercise", frozen_fields=("R_sa",)),
    "exercise_fixed_reference_mean": Experiment("hf_exercise", frozen_fields=("reference_mean_lpm",)),
    "exercise_fixed_elastance": Experiment("hf_exercise", frozen_fields=("Ees_lv", "Ees_rv")),
}
HYDRAULIC_CASES = {
    "rest_baseline": PROTOCOL_CASES["rest_baseline"],
    "rest_head_low": Experiment("hf_rest", head_offset_mmHg=-10.0),
    "rest_head_high": Experiment("hf_rest", head_offset_mmHg=30.0),
    "rest_cannula_low": Experiment("hf_rest", cannula_resistance_factor=0.5),
    "rest_cannula_high": Experiment("hf_rest", cannula_resistance_factor=1.5),
}
CASES = {**PROTOCOL_CASES, **HYDRAULIC_CASES}


def experiment_profile(config, experiment):
    profile = deepcopy(config)
    if experiment.fraction is not None:
        profile["vascular_unstressed_reduction_fraction"] = experiment.fraction
    if experiment.head_offset_mmHg is not None:
        profile["pump_head"]["e_mm_hg"] += experiment.head_offset_mmHg
    if experiment.cannula_resistance_factor is not None:
        profile["coupling"]["cannula_resistance_coefficient"] *= experiment.cannula_resistance_factor
    return profile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--group", choices=("protocol", "hydraulics"), default="protocol")
    selection.add_argument("--case", choices=CASES, action="append", help="Repeat to select multiple cases.")
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/protocol_sensitivity"))
    args = parser.parse_args()
    config = read_config("approximate_paper_simulation.json")
    candidates = read_config("transition_initial_state_candidates_v1_0_21.json")["scenarios"]
    targets = read_config("target_paper_scenarios_v1_0_17.json")
    failed = False
    group = HYDRAULIC_CASES if args.group == "hydraulics" else PROTOCOL_CASES
    for case in dict.fromkeys(args.case or group):
        experiment = CASES[case]
        scenario = experiment.scenario
        profile = experiment_profile(config, experiment)
        protocol = scenario_parameter_provider(scenario)
        frozen = {field: protocol(0.0)[field] for field in experiment.frozen_fields}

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
            "post_left_atrial_pressure_mmHg": report.get("post_mean", {}).get("P_la_mmHg"),
            "post_pump_flow_lpm": report.get("post_mean", {}).get("pump_flow_lpm"),
            "systemic_flow_delta_lpm": trend.get("model_delta"),
            "mass_error_ml": report.get("mass_error_ml"),
            **({"detail": report["detail"]} if report["status"] != "COMPLETE" else {}),
        }), flush=True)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())

"""Run the real-CVS 16-state periodic smoke test with synthetic actuator fixtures.

These coefficients are for software integration only. They are not identified
target-paper or target-device parameters and must not be used for physiology.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mbs.coupled import CoupledParameters, pack_state
from mbs.legacy_plant import load_target_plant
from mbs.periodic_coupled import solve_periodic_coupled_state
from mbs.pump_motor import (
    MotorElectricalParameters,
    MotorMechanicalParameters,
    PumpHeadParameters,
)
from mbs.scenarios import scenario_parameter_provider


def synthetic_smoke_parameters(scenario: str) -> CoupledParameters:
    # The HF/Exercise fixture uses higher synthetic cannula loss to keep the
    # lower-bound 2.5 L/min proxy stationary during this numerical smoke test.
    exercise = scenario == "hf_exercise"
    return CoupledParameters(
        MotorElectricalParameters(0.01, 1.0, 0.01),
        MotorMechanicalParameters(0.01, 0.0, 0.0, 0.001, 0.0),
        PumpHeadParameters(85.0, -0.001, 0.0005) if exercise else PumpHeadParameters(60.0, -0.001, 0.001),
        torque_constant_nm_per_a=0.2,
        cannula_resistance_coefficient=0.02 if exercise else 0.0005,
        cannula_inertance_mm_hg_s2_per_ml=10000.0,
        suction_resistance_mm_hg_s_per_ml=0.0,
        pump_flow_min_lpm=2.0 if exercise else 2.5,
        pump_flow_max_lpm=6.0,
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario", choices=("hf_rest", "hf_exercise", "all"), default="all")
    parser.add_argument("--max-cycles", type=int, default=120)
    parser.add_argument("--output-dir", default="reports")
    args = parser.parse_args()

    root = ROOT
    data = json.loads(
        (root / "config/transition_initial_state_candidates_v1_0_21.json").read_text(
            encoding="utf-8"
        )
    )
    scenarios = (
        ("hf_rest", "hf_rest_pretransition_proxy"),
        ("hf_exercise", "hf_exercise_pretransition_proxy"),
    )
    selected = scenarios if args.scenario == "all" else tuple(
        item for item in scenarios if item[0] == args.scenario
    )
    output_dir = Path(args.output_dir)
    if not output_dir.is_absolute():
        output_dir = root / output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    plant = load_target_plant()
    parameters_by_scenario = {scenario: synthetic_smoke_parameters(scenario) for scenario, _ in selected}
    failed = False
    for scenario, candidate_key in selected:
        candidate = data["scenarios"][candidate_key]
        initial_state = pack_state(
            candidate["compartment_volumes_ml"],
            candidate["valve_flows_ml_s"],
            candidate["prescribed_Qp_lpm_proxy"],
            200.0,
            1.0,
        )
        result = solve_periodic_coupled_state(
            plant,
            parameters_by_scenario[scenario],
            initial_state,
            period_s=float(candidate["period_s"]),
            terminal_voltage_v=3.0,
            expected_total_volume_ml=5800.0,
            scenario_parameters=scenario_parameter_provider(scenario),
            max_cycles=args.max_cycles,
            max_step_s=0.005,
        )
        result["scenario"] = scenario
        result["actuator_parameter_provenance"] = "SYNTHETIC_SOFTWARE_SMOKE_FIXTURE_NOT_PHYSIOLOGICAL"
        result["candidate_initial_state_provenance"] = candidate.get(
            "method", "CVS-only prescribed-flow Poincare candidate"
        )
        result["synthetic_actuator_parameters"] = {
            "motor_electrical": {"k_emf_v_s_per_rad": 0.01, "resistance_ohm": 1.0, "inductance_h": 0.01},
            "motor_mechanical": {"inertia_kg_m2": 0.01, "a": 0.0, "b": 0.0, "c": 0.001, "d": 0.0},
            "torque_constant_nm_per_a": 0.2,
            "pump_head": ({"e": 85.0, "f": -0.001, "g": 0.0005} if scenario == "hf_exercise" else {"e": 60.0, "f": -0.001, "g": 0.001}),
            "cannula_resistance_coefficient": (0.02 if scenario == "hf_exercise" else 0.0005),
            "pump_flow_min_lpm": (2.0 if scenario == "hf_exercise" else 2.5),
            "cannula_inertance_mm_hg_s2_per_ml": 10000.0,
            "suction_resistance_mm_hg_s_per_ml": 0.0,
            "terminal_voltage_v": 3.0,
            "initial_rotor_speed_rad_s": 200.0,
            "initial_motor_current_a": 1.0,
        }
        output = output_dir / f"MBS_V1_0_21_FULL_COUPLED_SMOKE_{scenario}.json"
        output.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        print({
            "scenario": scenario,
            "status": result["status"],
            "cycles": result["cycles"],
            "pump_flow_lpm": result["pump_flow_lpm"],
            "rotor_speed_rad_s": result["rotor_speed_rad_s"],
            "motor_current_a": result["motor_current_a"],
            "mass_balance_error_ml": result["mass_balance_error_ml"],
            "output": str(output),
        })
        failed = failed or result["status"] != "CONVERGED"
    return 2 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Run and export the three approximate paper protocols."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mbs.closed_loop import simulate_sampled_closed_loop
from mbs.coupled import CoupledParameters, STORAGE_NODES, integrate_coupled, pack_state
from mbs.estimator import ARXStructure, RecursiveARX, TwoStageARXFlowEstimator
from mbs.fuzzy import FuzzyPIController, load_fis_vertex_config
from mbs.periodic_coupled import solve_periodic_coupled_state
from mbs.pump_motor import MotorElectricalParameters, MotorMechanicalParameters, PumpHeadParameters
from mbs.scenarios import DEFAULT_REFERENCE_PHASE_RAD, scenario_parameter_provider, total_volume_rate_provider
from mbs.target_baselines import load_target_table3_baseline

SCENARIOS = ("constant_speed", "hf_rest", "hf_exercise")
PRESSURES = ("P_la", "P_ao", "P_lv")
END_TIME_S = 80.0


def read_config(name):
    return json.loads((ROOT / "config" / name).read_text(encoding="utf-8"))


class ApproximateVolumePlant:
    def __init__(self, baseline, reduction_fraction):
        self.plant = baseline.plant
        self.baseline_volume_ml = baseline.v_total_ml
        self.storage_nodes = self.plant.storage_nodes
        self.volume_rhs = self.plant.volume_rhs
        self.valve_flow_rhs = self.plant.valve_flow_rhs
        self.passive_flows = self.plant.passive_flows
        self.vascular_offsets = {
            node: values["V0"] for node, values in self.plant.base_vessels.items()
        }
        self.unstressed_total = sum(self.vascular_offsets.values())
        self.reduction_fraction = reduction_fraction

    def pressure_state(self, volumes_ml, time_s, scenario):
        removed = self.baseline_volume_ml - scenario["V_total_ml"]
        adjustment = min(self.reduction_fraction * max(removed, 0.0), self.unstressed_total)
        if adjustment:
            volumes_ml = dict(volumes_ml)
            for node, unstressed in self.vascular_offsets.items():
                volumes_ml[node] += adjustment * unstressed / self.unstressed_total
        return self.plant.pressure_state(volumes_ml, time_s, scenario)


def make_estimator(config, initial_command):
    first, second = config["pwm_to_proxy_arx"], config["proxy_to_flow_arx"]
    initial_proxy = first[1] * initial_command / (1 - first[0])
    initial_flow = second[1] * initial_proxy / (1 - second[0])

    def model(theta, previous_input, previous_output):
        return RecursiveARX(
            ARXStructure(1, 1, 1), theta, [previous_output], [previous_input], np.eye(2), 1.0,
        )

    return TwoStageARXFlowEstimator(
        model(first, initial_command, initial_proxy), model(second, initial_proxy, initial_flow)
    )


def make_trace(plant, schedule, times, states):
    records = []
    for time_s, state in zip(times, states):
        scenario = schedule(time_s)
        volumes = dict(zip(STORAGE_NODES, state[:10]))
        pressures = plant.pressure_state(volumes, time_s, scenario)
        records.append({
            "time_s": time_s,
            "speed_rpm": state[14] * 60 / math.tau,
            "pump_flow_lpm": state[13],
            "systemic_flow_lpm": plant.passive_flows(pressures, scenario)["SA_TO_SC"] * 0.06,
            "lv_volume_ml": volumes["P_lv"],
            "total_volume_ml": sum(volumes.values()),
            "scheduled_total_volume_ml": scenario["V_total_ml"],
            **{f"{key}_mmHg": pressures[key] for key in PRESSURES},
        })
    return pd.DataFrame.from_records(records, columns=[
        "time_s", "speed_rpm", "pump_flow_lpm", "systemic_flow_lpm", "lv_volume_ml",
        "total_volume_ml", "scheduled_total_volume_ml", *[f"{key}_mmHg" for key in PRESSURES],
    ])


def cycle_statistics(trace, signal, start_s, end_s):
    samples = trace[["time_s", signal]].dropna().to_numpy(dtype=float)
    times, values = samples.T
    if len(times) < 2 or np.any(np.diff(times) <= 0):
        raise ValueError(f"{signal}: expected distinct, increasing sample times")
    if times[0] > start_s + 1e-8 or times[-1] < end_s - 1e-8:
        raise ValueError(f"{signal}: missing samples for [{start_s}, {end_s}] s")

    inside = (times > start_s) & (times < end_s)
    cycle_times = np.r_[start_s, times[inside], end_s]
    cycle_values = np.r_[np.interp(start_s, times, values), values[inside], np.interp(end_s, times, values)]
    integral = np.dot(np.diff(cycle_times), (cycle_values[:-1] + cycle_values[1:]) / 2)
    return {
        "cycle_mean": float(integral / (end_s - start_s)),
        "cycle_min": float(cycle_values.min()),
        "cycle_max": float(cycle_values.max()),
    }


def compare_trace(trace, scenario, targets, period, end_s):
    pre = (60.0 - period, 60.0)
    post = (end_s - period, end_s)
    signals = ["speed_rpm", "systemic_flow_lpm", "pump_flow_lpm", *[f"{p}_mmHg" for p in PRESSURES]]
    pre_stats = {key: cycle_statistics(trace, key, *pre) for key in signals}
    post_stats = {key: cycle_statistics(trace, key, *post) for key in signals}
    result = {
        "comparison_windows_s": {"pre": pre, "post": post},
        "pre_mean": {key: stats["cycle_mean"] for key, stats in pre_stats.items()},
        "post_mean": {key: stats["cycle_mean"] for key, stats in post_stats.items()},
    }

    if "estimated_flow_lpm" in trace:
        # Controller estimates are sampled and held through the terminal state.
        for label, signal in (("estimate_vs_actual", "pump_flow_lpm"), ("estimate_vs_reference", "reference_flow_lpm")):
            error = (trace["estimated_flow_lpm"].ffill() - trace[signal]).abs()
            result[f"{label}_mae_lpm"] = cycle_statistics(
                trace.assign(absolute_error=error), "absolute_error", *post,
            )["cycle_mean"]

    if scenario in targets["table_4"]:
        fields = {"Qp_lpm": "pump_flow_lpm", **{f"{key}_mmHg": f"{key}_mmHg" for key in PRESSURES}}
        comparison = {}
        for key, column in fields.items():
            target = targets["table_4"][scenario][key]
            stats = post_stats[column]
            comparison[key] = {
                "target": target, **stats,
                "mean_minus_target": stats["cycle_mean"] - target,
                "distance_to_cycle_range": max(stats["cycle_min"] - target, target - stats["cycle_max"], 0.0),
            }
        result["table4"] = comparison

    figure_targets = targets["figure_text_targets"].get(scenario)
    if figure_targets:
        trends = {}
        for signal in ("speed_rpm", "systemic_flow_lpm"):
            before, after = figure_targets[signal]
            model_delta = result["post_mean"][signal] - result["pre_mean"][signal]
            trends[signal] = {
                "paper_before": before, "paper_after": after, "model_delta": model_delta,
                "direction_agrees": bool(np.sign(model_delta) == np.sign(after - before)),
            }
        result["figure_text"] = {
            "source": targets["figure_text_targets"]["source"],
            "trend": trends, "paper_estimate_vs_actual_mae_lpm": figure_targets["estimate_vs_actual_mae_lpm"],
        }
    return result


def run_scenario(scenario, config, candidates, targets, output_dir, *, schedule=None):
    baseline = load_target_table3_baseline("heart_failure")
    plant = ApproximateVolumePlant(baseline, config["vascular_unstressed_reduction_fraction"])
    if schedule is None:
        schedule = scenario_parameter_provider(scenario)
    volume_rate = total_volume_rate_provider(scenario)
    electrical = MotorElectricalParameters(**config["motor_electrical"])
    mechanical = MotorMechanicalParameters(**config["motor_mechanical"])
    parameters = CoupledParameters(
        electrical, mechanical, PumpHeadParameters(**config["pump_head"]), **config["coupling"],
    )
    candidate_key = "hf_exercise" if scenario == "hf_exercise" else "hf_rest"
    candidate = candidates[f"{candidate_key}_pretransition_proxy"]
    omega = config["baseline_speed_rpm"][scenario] * math.tau / 60
    current = mechanical.c * omega / parameters.torque_constant_nm_per_a
    voltage = electrical.k_emf_v_s * omega + electrical.resistance_ohm * current
    initial = pack_state(
        candidate["compartment_volumes_ml"], candidate["valve_flows_ml_s"],
        candidate["prescribed_Qp_lpm_proxy"], omega, current,
    )
    period = candidate["period_s"]
    orbit = solve_periodic_coupled_state(
        plant, parameters, initial, period_s=period, terminal_voltage_v=voltage,
        scenario_parameters=schedule(0.0), expected_total_volume_ml=baseline.v_total_ml,
        max_cycles=100, max_step_s=0.025, rtol=1e-5, atol=1e-7,
        volume_tolerance_ml=0.2, valve_flow_tolerance_ml_s=0.15,
    )
    summary = {"scenario": scenario, "initialization": orbit["status"], "cycles": orbit["cycles"]}
    if orbit["status"] != "CONVERGED":
        return {**summary, "status": "FAILED_INITIALIZATION", "detail": orbit["failure"] or orbit["final_residual"]}

    step = config["sample_period_s"]
    solver = {
        "scenario_parameters": schedule, "total_volume_rate_ml_s": volume_rate,
        "total_volume_rate_breakpoints_s": (60.0, 70.0), "method": "Radau",
        "rtol": 1e-5, "atol": 1e-7, "max_step_s": 0.025,
    }
    if scenario == "constant_speed":
        result = integrate_coupled(
            plant, parameters, orbit["periodic_state"], (0.0, END_TIME_S), voltage,
            t_eval=np.linspace(0.0, END_TIME_S, round(END_TIME_S / step) + 1), **solver,
        )
        times, states = result.t, result.y.T
        end_time = result.last_valid_time_s
    else:
        supply = config["voltage_supply_v"]
        scale = config["pwm_command_scale"]
        initial_command = voltage / supply * scale
        estimator = make_estimator(config["estimator"], initial_command)

        def reference(time_s):
            return schedule(time_s)["reference_mean_lpm"] + config["reference_amplitude_lpm"] * math.sin(
                math.tau * time_s / period + DEFAULT_REFERENCE_PHASE_RAD
            )

        fis, _ = load_fis_vertex_config(ROOT / "config/figure3_membership_visual_approximation.json")
        controller = FuzzyPIController(
            fis, kp=0.66, ki=2.20, initial_pwm_command=initial_command,
            initial_error_lpm=reference(0.0) - estimator.stage2.y_history[0], clip_fis_inputs=True,
        )
        bound_low, bound_high = (duty * scale for duty in config["duty_bounds"])
        result = simulate_sampled_closed_loop(
            plant, parameters, orbit["periodic_state"], estimator, controller, reference,
            lambda command: supply * command / scale, (0.0, END_TIME_S), step,
            pwm_saturation=lambda command: float(np.clip(command, bound_low, bound_high)), **solver,
        )
        times, states = result.sample_times_s, result.states_at_sample
        end_time = result.final_time_s
        trace = make_trace(plant, schedule, times, states)
        trace["reference_flow_lpm"] = result.reference_flow_lpm
        trace["estimated_flow_lpm"] = result.estimated_flow_lpm
        trace["pwm_duty"] = result.pwm_command / scale
        if not len(times) or end_time > times[-1] + 1e-9:
            final = make_trace(plant, schedule, [end_time], [result.final_state])
            final["reference_flow_lpm"] = reference(end_time)
            trace = pd.concat([trace, final], ignore_index=True)

    if scenario == "constant_speed":
        trace = make_trace(plant, schedule, times, states)

    trace.to_csv(output_dir / f"{scenario}.csv", index=False)
    summary.update(
        status="COMPLETE" if result.success and abs(end_time - END_TIME_S) < 1e-6 else "FAILED_TRANSITION",
        end_time_s=end_time, detail=result.message, mass_error_ml=result.extended_mass_balance_error_ml,
    )
    if trace.empty:
        return summary
    summary["final_volume_ml"] = float(trace["total_volume_ml"].iloc[-1])
    summary["volume_schedule_error_ml"] = summary["final_volume_ml"] - schedule(end_time)["V_total_ml"]
    if summary["status"] == "COMPLETE" and (
        abs(summary["mass_error_ml"]) > 0.05 or abs(summary["volume_schedule_error_ml"]) > 0.05
    ):
        summary.update(status="FAILED_VOLUME_ACCOUNTING", detail="Volume residual exceeds 0.05 mL")
    summary["flow_range_lpm"] = [float(trace["pump_flow_lpm"].min()), float(trace["pump_flow_lpm"].max())]
    summary["aortic_pressure_range_mmHg"] = [float(trace["P_ao_mmHg"].min()), float(trace["P_ao_mmHg"].max())]
    if summary["status"] == "COMPLETE":
        summary.update(compare_trace(trace, scenario, targets, period, end_time))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=(*SCENARIOS, "all"), default="all")
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/paper_simulation"))
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    config = read_config("approximate_paper_simulation.json")
    candidates = read_config("transition_initial_state_candidates_v1_0_21.json")["scenarios"]
    targets = read_config("target_paper_scenarios_v1_0_17.json")
    scenarios = SCENARIOS if args.scenario == "all" else (args.scenario,)
    records = []
    for scenario in scenarios:
        result = run_scenario(scenario, config, candidates, targets, args.output_dir)
        records.append(result)
        print(json.dumps({key: value for key, value in result.items() if key not in (
            "pre_mean", "post_mean", "table4", "figure_text", "comparison_windows_s",
        )}), flush=True)

    report = {"mode": "ENGINEERING_APPROXIMATION", "profile": config, "scenarios": records}
    (args.output_dir / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return int(any(result["status"] != "COMPLETE" for result in records))


if __name__ == "__main__":
    raise SystemExit(main())

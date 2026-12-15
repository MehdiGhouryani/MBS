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

from mbs.bench_head import fit_bench_head
from mbs.closed_loop import MotorLoadObserver, simulate_sampled_closed_loop
from mbs.coupled import CoupledParameters, STORAGE_NODES, integrate_coupled, pack_state
from mbs.estimator import ARXStructure, RecursiveARX, TwoStageARXFlowEstimator
from mbs.fuzzy import FuzzyPIController, load_fis_vertex_config
from mbs.paper_comparison import PRESSURES, compare_raster_windows, compare_trace, raster_window_errors
from mbs.periodic_coupled import solve_periodic_coupled_state
from mbs.pump_motor import MotorElectricalParameters, MotorMechanicalParameters, PumpHeadParameters
from mbs.scenarios import DEFAULT_REFERENCE_PHASE_RAD, scenario_parameter_provider, total_volume_rate_provider
from mbs.speed_replay import endpoint_speed_voltage
from mbs.target_baselines import load_target_table3_baseline
from mbs.vascular_audit import ApproximateVolumePlant, SYSTEMIC_PRESSURE_TERMS, systemic_pressure_terms

SCENARIOS = ("constant_speed", "hf_rest", "hf_exercise")
END_TIME_S = 80.0


def read_config(name):
    return json.loads((ROOT / "config" / name).read_text(encoding="utf-8"))



def hydraulic_load_fit(path):
    """Project hydraulic output torque onto b Q omega². Shaft losses are unknown."""
    data = pd.read_csv(path)
    w = data.rpm.to_numpy() * math.tau / 60
    q = data.flow_lpm.to_numpy()
    torque = data.head_mmHg.to_numpy() * 133.322 * q / 60000 / w
    x = q * w**2
    fit = data.split.eq("fit").to_numpy()
    test = data.split.eq("holdout").to_numpy()
    if not fit.any() or not test.any() or set(w[fit]) & set(w[test]):
        raise ValueError("Separate bench speed groups required")
    b = float(x[fit] @ torque[fit] / (x[fit] @ x[fit]))
    if not math.isfinite(b) or b <= 0:
        raise ValueError("Invalid hydraulic load slope")
    return dict(b=b, units="Nm / ((L/min) (rad/s)^2)", fit_points=int(fit.sum()),
                holdout_points=int(test.sum()), source="Stanfield Fig 2.2 C2, hydraulic power proxy only",
                holdout_mae_Nm=float(np.abs(torque[test] - b*x[test]).mean()))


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
            **systemic_pressure_terms(pressures),
        })
    return pd.DataFrame.from_records(records, columns=[
        "time_s", "speed_rpm", "pump_flow_lpm", "systemic_flow_lpm", "lv_volume_ml",
        "total_volume_ml", "scheduled_total_volume_ml", *[f"{key}_mmHg" for key in PRESSURES],
        *SYSTEMIC_PRESSURE_TERMS,
    ])


def shared_aortic_trial():
    """One effective resistance from the last fitting window, ignoring storage."""
    windows = pd.read_csv(ROOT / "paper/evidence/figure_reference_windows.csv")
    rows = windows[(windows.start_s == 68) & (windows.end_s == 70)]
    data = rows.pivot(index="scenario", columns="signal", values="center_mean")
    # Sample means at 0.1 s including both endpoints, observer run b9b9559.
    pvc = {"hf_rest": 11.741813, "hf_exercise": 12.687741}
    r = load_target_table3_baseline("hf").plant.base_resistances
    xx = xy = 0.0
    implied = {}
    for case, pressure in pvc.items():
        q = float(data.loc[case, "systemic_flow_lpm"]) / 0.06
        rsa = scenario_parameter_provider(case)(69.0)["R_sa"]
        drop = float(data.loc[case, "P_ao_mmHg"]) - pressure - q * (rsa + r["R_sv"] + r["R_vc"])
        implied[case] = drop / q
        xx += q*q
        xy += q*drop
    if not np.isfinite(xy) or xy <= 0 or xx <= 0:
        raise ValueError("Invalid effective aortic resistance")
    return dict(R_ao=xy/xx, units="mmHg s/mL", original=r["R_ao"], implied=implied,
                window_s=[68, 70], simulated_Pvc_mmHg=pvc,
                source="Engineering sensitivity only, Figures 6/7 and observer b9b9559; quasi-steady")


def run_scenario(scenario, config, candidates, targets, output_dir, *, schedule=None, speed_replay=False):
    baseline = load_target_table3_baseline("heart_failure")
    if scenario != "constant_speed" and "shared_aortic_trial" in config:
        baseline.plant.base_resistances["R_ao"] = config["shared_aortic_trial"]["R_ao"]
    plant = ApproximateVolumePlant(
        baseline, config["vascular_unstressed_reduction_fraction"],
        thoracic_mmHg=config.get("thoracic_mmHg", 0.0),
    )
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
    open_loop = scenario == "constant_speed" or speed_replay
    start_rpm = config["baseline_speed_rpm"][scenario]
    if speed_replay and scenario != "constant_speed":
        start_rpm, end_rpm = targets["figure_text_targets"][scenario]["speed_rpm"]
    omega = start_rpm * math.tau / 60
    current = (mechanical.c * omega + mechanical.b * candidate["prescribed_Qp_lpm_proxy"] * omega**2
               ) / parameters.torque_constant_nm_per_a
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
    if open_loop:
        command = endpoint_speed_voltage(parameters, start_rpm, end_rpm) if scenario != "constant_speed" else voltage
        result = integrate_coupled(
            plant, parameters, orbit["periodic_state"], (0.0, END_TIME_S), command,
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
        observer = None
        if config.get("hydraulic_load_fit"):
            observer = MotorLoadObserver(electrical, mechanical, parameters.torque_constant_nm_per_a, step)
        result = simulate_sampled_closed_loop(
            plant, parameters, orbit["periodic_state"], estimator, controller, reference,
            lambda command: supply * command / scale, (0.0, END_TIME_S), step,
            motor_observer=observer,
            pwm_saturation=lambda command: float(np.clip(command, bound_low, bound_high)), **solver,
        )
        times, states = result.sample_times_s, result.states_at_sample
        end_time = result.final_time_s
        trace = make_trace(plant, schedule, times, states)
        trace["motor_current_A"] = states[:, 15]
        trace["reference_flow_lpm"] = result.reference_flow_lpm
        trace["estimated_flow_lpm"] = result.estimated_flow_lpm
        trace["pwm_duty"] = result.pwm_command / scale
        trace["requested_pwm_duty"] = result.requested_pwm_command / scale
        if not len(times) or end_time > times[-1] + 1e-9:
            final = make_trace(plant, schedule, [end_time], [result.final_state])
            final["reference_flow_lpm"] = reference(end_time)
            trace = pd.concat([trace, final], ignore_index=True)

    if open_loop:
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
        references = pd.read_csv(ROOT / "paper/evidence/figure_reference_windows.csv")
        reference = references[references["scenario"] == scenario].to_dict("records")
        comparisons = list(compare_raster_windows(trace, reference))
        if comparisons:
            path = output_dir / f"{scenario}_figure_comparison.csv"
            pd.DataFrame(comparisons).to_csv(path, index=False, float_format="%.5f")
            summary["figure_comparison_csv"] = path.name
            summary["figure_window_mae"] = raster_window_errors(comparisons)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=(*SCENARIOS, "all"), default="all")
    parser.add_argument("--pump-head", choices=("baseline", "ventrassist-bench"), default="baseline")
    parser.add_argument("--shared-aortic-trial", action="store_true", help="HF-only effective aortic resistance sensitivity.")
    parser.add_argument("--motor-observer", action="store_true", help="Bench hydraulic torque proxy and motor residual observer.")
    parser.add_argument("--end-expiration", action="store_true", help="Lim closed-chest sensitivity at -4 mmHg.")
    parser.add_argument("--paper-reference", action="store_true", help="Use the literal section 2.5 sinusoid (4 L/min).")
    parser.add_argument("--speed-replay", action="store_true", help="Open loop at the reported speed endpoints.")
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/paper_simulation"))
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    config = read_config("approximate_paper_simulation.json")
    if args.shared_aortic_trial:
        if not (args.motor_observer and args.paper_reference) or args.end_expiration or args.pump_head != "baseline":
            parser.error("Shared trial requires --motor-observer --paper-reference, baseline head and zero thoracic offset")
        config["shared_aortic_trial"] = shared_aortic_trial()
        print(json.dumps(config["shared_aortic_trial"]), flush=True)
    if args.motor_observer:
        if args.speed_replay:
            parser.error("Motor observer requires closed-loop control")
        load = hydraulic_load_fit(ROOT / "paper/evidence/ventrassist_mock_loop_head.csv")
        config["hydraulic_load_fit"] = load
        config["motor_mechanical"]["b"] = load["b"]
        config["feedback"] = "Motor residual after PWM-based initialization; ideal simulated speed and current"
        print(json.dumps(load), flush=True)
    if args.end_expiration:
        config["thoracic_mmHg"] = -4.0
        config["thoracic_source"] = "Lim 2010 Eq. 2, fixed end-expiration sensitivity, doi:10.1109/TBME.2009.2031629"
    if args.paper_reference:
        if args.speed_replay:
            parser.error("--paper-reference requires closed-loop control")
        config["reference_amplitude_lpm"] = scenario_parameter_provider("hf_rest")(60)["reference_amplitude_lpm"]
        config["reference_source"] = "Bakouri et al. (2022), section 2.5, unclipped Qr"
    if args.pump_head == "ventrassist-bench":
        fit = fit_bench_head(ROOT / "paper/evidence/ventrassist_mock_loop_head.csv", config["pump_head"])
        config["pump_head"] = fit["parameters"]
        config["pump_head_evidence"] = fit
        (args.output_dir / "ventrassist_head_fit.json").write_text(json.dumps(fit, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"pump_head": args.pump_head, **fit["partition_metrics"]}), flush=True)
    candidates = read_config("transition_initial_state_candidates_v1_0_21.json")["scenarios"]
    targets = read_config("target_paper_scenarios_v1_0_17.json")
    scenarios = SCENARIOS if args.scenario == "all" else (args.scenario,)
    records = []
    for scenario in scenarios:
        result = run_scenario(scenario, config, candidates, targets, args.output_dir, speed_replay=args.speed_replay)
        records.append(result)
        print(json.dumps({key: value for key, value in result.items() if key not in (
            "pre_mean", "post_mean", "table4", "figure_text", "comparison_windows_s",
            "control_diagnostics", "post_systemic_pressure_budget", "figure_window_mae",
        )}), flush=True)

    report = {"mode": "SPEED_ENDPOINT_DIAGNOSTIC" if args.speed_replay else "ENGINEERING_APPROXIMATION", "profile": config, "scenarios": records}
    (args.output_dir / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return int(any(result["status"] != "COMPLETE" for result in records))


if __name__ == "__main__":
    raise SystemExit(main())

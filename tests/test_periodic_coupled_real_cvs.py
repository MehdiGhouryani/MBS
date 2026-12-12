"""Real CVS + synthetic actuator full-16-state Poincare smoke test.

This verifies numerical coupling only. Actuator parameters are explicit synthetic
fixtures and must not be interpreted as identified VentrAssist parameters.
"""
import json
import unittest
from pathlib import Path

from mbs.coupled import CoupledParameters, pack_state
from mbs.legacy_plant import load_target_plant
from mbs.periodic_coupled import solve_periodic_coupled_state
from mbs.pump_motor import (
    MotorElectricalParameters,
    MotorMechanicalParameters,
    PumpHeadParameters,
)
from mbs.scenarios import scenario_parameter_provider, scenario_protocol


class RealCVSCoupledPeriodicSmokeTests(unittest.TestCase):
    def test_hf_rest_full_16_state_orbit_with_explicit_synthetic_actuator(self):
        root = Path(__file__).resolve().parents[1]
        candidates = json.loads(
            (root / "config/transition_initial_state_candidates_v1_0_21.json").read_text(
                encoding="utf-8"
            )
        )
        candidate = candidates["scenarios"]["hf_rest_pretransition_proxy"]
        initial_state = pack_state(
            candidate["compartment_volumes_ml"],
            candidate["valve_flows_ml_s"],
            candidate["prescribed_Qp_lpm_proxy"],
            200.0,
            1.0,
        )
        # These values make a numerically well-conditioned integration fixture.
        # They are not target-paper or target-device identified parameters.
        parameters = CoupledParameters(
            MotorElectricalParameters(0.01, 1.0, 0.01),
            MotorMechanicalParameters(0.01, 0.0, 0.0, 0.001, 0.0),
            PumpHeadParameters(60.0, -0.001, 0.001),
            torque_constant_nm_per_a=0.2,
            cannula_resistance_coefficient=0.0005,
            cannula_inertance_mm_hg_s2_per_ml=10000.0,
            suction_resistance_mm_hg_s_per_ml=0.0,
            pump_flow_min_lpm=2.5,
            pump_flow_max_lpm=6.0,
        )
        result = solve_periodic_coupled_state(
            load_target_plant(),
            parameters,
            initial_state,
            period_s=0.8,
            terminal_voltage_v=3.0,
            expected_total_volume_ml=5800.0,
            scenario_parameters=scenario_parameter_provider("hf_rest"),
            max_cycles=55,
            max_step_s=0.005,
        )
        self.assertEqual(result["state_dimension"], 16)
        self.assertEqual(result["status"], "CONVERGED", result["failure"])
        self.assertGreater(result["minimum_compartment_volume_ml"], 0.0)
        self.assertLess(abs(result["pump_flow_lpm"] - 4.5), 0.05)
        self.assertLess(abs(result["rotor_speed_rad_s"] - 200.0), 0.1)
        self.assertLess(abs(result["motor_current_a"] - 1.0), 0.01)
        self.assertLess(abs(result["mass_balance_error_ml"]), 1e-3)

    def test_hf_exercise_full_16_state_orbit_with_explicit_synthetic_actuator(self):
        root = Path(__file__).resolve().parents[1]
        candidates = json.loads(
            (root / "config/transition_initial_state_candidates_v1_0_21.json").read_text(
                encoding="utf-8"
            )
        )
        candidate = candidates["scenarios"]["hf_exercise_pretransition_proxy"]
        initial_state = pack_state(
            candidate["compartment_volumes_ml"],
            candidate["valve_flows_ml_s"],
            candidate["prescribed_Qp_lpm_proxy"],
            200.0,
            1.0,
        )
        # Same synthetic test-only actuator profile as the HF/Rest smoke test.
        parameters = CoupledParameters(
            MotorElectricalParameters(0.01, 1.0, 0.01),
            MotorMechanicalParameters(0.01, 0.0, 0.0, 0.001, 0.0),
            PumpHeadParameters(85.0, -0.001, 0.0005),
            torque_constant_nm_per_a=0.2,
            cannula_resistance_coefficient=0.02,
            cannula_inertance_mm_hg_s2_per_ml=10000.0,
            suction_resistance_mm_hg_s_per_ml=0.0,
            # Keep the target paper's stated 2.5–6.0 L/min operating interval.
            pump_flow_min_lpm=2.5,
            pump_flow_max_lpm=6.0,
        )
        result = solve_periodic_coupled_state(
            load_target_plant(),
            parameters,
            initial_state,
            period_s=0.8,
            terminal_voltage_v=3.0,
            expected_total_volume_ml=5800.0,
            scenario_parameters=scenario_parameter_provider("hf_exercise"),
            max_cycles=120,
            max_step_s=0.005,
        )
        self.assertEqual(result["state_dimension"], 16)
        self.assertEqual(result["status"], "CONVERGED", result["failure"])
        self.assertGreater(result["minimum_compartment_volume_ml"], 0.0)
        self.assertGreater(result["pump_flow_lpm"], 2.5 - 1e-7)
        self.assertLess(result["pump_flow_lpm"], 2.55)
        self.assertLess(abs(result["rotor_speed_rad_s"] - 200.0), 0.1)
        self.assertLess(abs(result["motor_current_a"] - 1.0), 0.01)
        self.assertLess(abs(result["mass_balance_error_ml"]), 1e-3)


    def test_pretransition_candidates_match_hf_baseline_protocol(self):
        root = Path(__file__).resolve().parents[1]
        candidates = json.loads(
            (root / "config/transition_initial_state_candidates_v1_0_21.json").read_text(
                encoding="utf-8"
            )
        )["scenarios"]
        for scenario, candidate_key in (
            ("hf_rest", "hf_rest_pretransition_proxy"),
            ("hf_exercise", "hf_exercise_pretransition_proxy"),
        ):
            with self.subTest(scenario=scenario):
                candidate = candidates[candidate_key]
                baseline = scenario_protocol(0.0, scenario)
                self.assertAlmostEqual(candidate["V_total_ml"], baseline["V_total_ml"])
                self.assertAlmostEqual(
                    candidate["Ees_lv_mmHg_per_ml"], baseline["Ees_lv"]
                )
                self.assertAlmostEqual(
                    candidate["Ees_rv_mmHg_per_ml"], baseline["Ees_rv"]
                )
                self.assertAlmostEqual(
                    candidate["R_sa_mmHg_s_per_ml"], baseline["R_sa"]
                )
                self.assertAlmostEqual(
                    candidate["prescribed_Qp_lpm_proxy"],
                    baseline["reference_mean_lpm"],
                )


if __name__ == "__main__":
    unittest.main()

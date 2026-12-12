import json
import math
import unittest
from pathlib import Path

import numpy as np

from mbs.coupled import CoupledParameters, integrate_coupled, pack_state
from mbs.legacy_plant import (
    ARCHIVED_CVS_KERNEL_ARCHIVE, ARCHIVED_CVS_KERNEL_VERSION,
    PORTABLE_SNAPSHOT_VERSION, load_target_plant,
)
from mbs.scenarios import scenario_parameter_provider, total_volume_rate_provider
from mbs.related_pump_models import DynamicSuctionParameters
from mbs.pump_motor import (
    MotorElectricalParameters, MotorMechanicalParameters, PumpHeadParameters,
)

ROOT = Path(__file__).resolve().parents[1]


def physical_parameters(min_flow=2.5):
    return CoupledParameters(
        motor_electrical=MotorElectricalParameters(0.01, 1.0, 0.1),
        motor_mechanical=MotorMechanicalParameters(0.01, 0.0, 0.0, 0.0, 0.0),
        pump_head=PumpHeadParameters(1.0, -0.001, 0.001),
        torque_constant_nm_per_a=0.01,
        cannula_resistance_coefficient=0.0005,
        cannula_inertance_mm_hg_s2_per_ml=0.1,
        suction_resistance_mm_hg_s_per_ml=0.0,
        pump_flow_min_lpm=min_flow,
        pump_flow_max_lpm=6.0,
    )


def candidate(name):
    data = json.loads((ROOT / "config/poincare_candidates_v1_0_19_smoke.json").read_text())
    return next(s for s in data["scenarios"] if s["scenario"] == name)


def make_state(scenario, speed_rpm, q_lpm):
    item = candidate(scenario)
    return pack_state(
        item["periodic_state_candidate_volumes_ml"],
        item["periodic_state_candidate_valve_flows_ml_s"],
        q_lpm,
        speed_rpm * 2.0 * math.pi / 60.0,
        0.1,
    )


class RealCVSKernelTests(unittest.TestCase):
    def test_selected_kernel_version_is_distinct_from_portable_snapshot(self):
        self.assertEqual(PORTABLE_SNAPSHOT_VERSION, "1.0.21")
        self.assertEqual(ARCHIVED_CVS_KERNEL_VERSION, "1.0.15")
        self.assertEqual(ARCHIVED_CVS_KERNEL_ARCHIVE, "MBS_TARGET_PLANT_V1_0_15.py.gz")
        self.assertTrue((ROOT / "legacy" / ARCHIVED_CVS_KERNEL_ARCHIVE).is_file())


    def test_table3_factory_wires_exact_ees_and_rsa_and_keeps_vtotal_metadata(self):
        from mbs.target_baselines import load_target_table3_baseline

        healthy = load_target_table3_baseline("healthy")
        heart_failure = load_target_table3_baseline("hf")

        self.assertEqual(healthy.v_total_ml, 5300.0)
        self.assertEqual(healthy.ees_lv_mmHg_per_ml, 3.54)
        self.assertEqual(healthy.ees_rv_mmHg_per_ml, 1.75)
        self.assertEqual(healthy.r_sa_mmHg_s_per_ml, 0.74)
        self.assertEqual(healthy.plant.base_cardiac["lv"]["Ees"], 3.54)
        self.assertEqual(healthy.plant.base_cardiac["rv"]["Ees"], 1.75)
        self.assertEqual(healthy.plant.base_resistances["R_sa"], 0.74)

        self.assertEqual(heart_failure.v_total_ml, 5800.0)
        self.assertEqual(heart_failure.ees_lv_mmHg_per_ml, 0.71)
        self.assertEqual(heart_failure.ees_rv_mmHg_per_ml, 0.53)
        self.assertEqual(heart_failure.r_sa_mmHg_s_per_ml, 1.11)
        self.assertEqual(heart_failure.plant.base_cardiac["lv"]["Ees"], 0.71)
        self.assertEqual(heart_failure.plant.base_cardiac["rv"]["Ees"], 0.53)
        self.assertEqual(heart_failure.plant.base_resistances["R_sa"], 1.11)

        self.assertEqual(
            healthy.v_total_runtime_status,
            "METADATA_ONLY_NOT_APPLIED_TO_CVS_RUNTIME",
        )
        self.assertNotIn("V_total_ml", healthy.plant.parameter_snapshot())
        self.assertNotIn("V_total_ml", heart_failure.plant.parameter_snapshot())

    def test_table3_healthy_and_hf_rows_change_runtime_pressures(self):
        from mbs.target_baselines import load_target_table3_baseline

        volumes = candidate("healthy")["periodic_state_candidate_volumes_ml"]
        healthy = load_target_table3_baseline("healthy").plant
        heart_failure = load_target_table3_baseline("heart_failure").plant
        healthy_pressures = healthy.pressure_state(volumes, 0.2)
        hf_pressures = heart_failure.pressure_state(volumes, 0.2)

        self.assertNotAlmostEqual(healthy_pressures["P_lv"], hf_pressures["P_lv"])
        self.assertNotAlmostEqual(healthy_pressures["P_sc"], hf_pressures["P_sc"])

    def test_table3_factory_rejects_unknown_case(self):
        from mbs.target_baselines import load_target_table3_baseline

        with self.assertRaisesRegex(ValueError, "case must be"):
            load_target_table3_baseline("exercise")

    def test_healthy_coupled_integration_conserves_volume_and_respects_limits(self):
        plant = load_target_plant()
        y0 = make_state("healthy", 3000.0, 5.5)
        result = integrate_coupled(
            plant, physical_parameters(2.5), y0,
            (0.0, 0.1), terminal_voltage_v=4.0,
            t_eval=np.linspace(0.0, 0.1, 21),
        )
        self.assertTrue(result.success, result.message)
        self.assertTrue(np.all(np.isfinite(result.y)))
        self.assertAlmostEqual(float(np.sum(result.y[:10, -1])), float(np.sum(y0[:10])), places=7)
        self.assertGreaterEqual(float(np.min(result.y[13])), 2.5 - 1e-8)
        self.assertLessEqual(float(np.max(result.y[13])), 6.0 + 1e-8)
        self.assertGreaterEqual(float(np.min(result.y[10:13])), -1e-12)

    def test_hf_rest_schedule_applies_expected_volume_sink(self):
        plant = load_target_plant()
        y0 = make_state("hf_rest", 2100.0, 2.0)
        result = integrate_coupled(
            plant, physical_parameters(2.0), y0,
            (65.0, 65.1), terminal_voltage_v=4.0,
            t_eval=np.linspace(65.0, 65.1, 6),
            scenario_parameters=scenario_parameter_provider("hf_rest"),
            total_volume_rate_ml_s=total_volume_rate_provider("hf_rest"),
        )
        self.assertTrue(result.success, result.message)
        total_change = float(np.sum(result.y[:10, -1]) - np.sum(result.y[:10, 0]))
        self.assertAlmostEqual(total_change, -29.0, places=6)
        self.assertGreaterEqual(float(np.min(result.y[13])), 2.0 - 1e-8)
        self.assertLessEqual(float(np.max(result.y[13])), 6.0 + 1e-8)

    def test_full_hf_rest_transition_returns_structured_domain_failure(self):
        plant = load_target_plant()
        y0 = make_state("hf_rest", 2100.0, 2.0)
        result = integrate_coupled(
            plant, physical_parameters(2.0), y0,
            (60.0, 70.0), terminal_voltage_v=4.0,
            t_eval=np.linspace(60.0, 70.0, 21),
            scenario_parameters=scenario_parameter_provider("hf_rest"),
            total_volume_rate_ml_s=total_volume_rate_provider("hf_rest"),
            method="Radau", rtol=1e-6, atol=1e-8, max_step_s=0.005,
        )
        self.assertFalse(result.success)
        self.assertEqual(result.failure_type, "CoupledModelError")
        self.assertIn("non-physical state", result.message)
        self.assertIsNotNone(result.failure_time_s)
        self.assertGreater(result.failure_time_s, 69.0)
        self.assertLess(result.failure_time_s, 70.0)
        self.assertIsNotNone(result.failure_state)
        self.assertLess(float(result.failure_state[5]), 0.0)  # P_ra crosses zero
        self.assertGreaterEqual(result.last_valid_time_s, 69.0)
        self.assertGreater(len(result.t), 0)
        self.assertLess(float(result.t[-1]), result.failure_time_s)
        self.assertEqual(result.y.shape[1], len(result.t))

    def test_dynamic_suction_is_an_opt_in_seventeenth_state(self):
        plant = load_target_plant()
        y0 = np.append(make_state("hf_rest", 2100.0, 2.0), 0.0)
        suction = DynamicSuctionParameters(187.0, 0.5, -1.3, 0.05)
        result = integrate_coupled(
            plant, physical_parameters(2.0), y0,
            (65.0, 65.01), terminal_voltage_v=4.0,
            t_eval=np.linspace(65.0, 65.01, 6),
            dynamic_suction_parameters=suction,
            method="Radau", max_step_s=0.001,
        )
        self.assertTrue(result.success, result.message)
        self.assertEqual(result.y.shape[0], 17)
        self.assertGreater(float(result.y[16, -1]), 0.0)
        self.assertTrue(np.all(result.y[16] >= 0.0))

    def test_dynamic_suction_mode_requires_matching_state_dimension(self):
        plant = load_target_plant()
        y0 = make_state("hf_rest", 2100.0, 2.0)
        suction = DynamicSuctionParameters(187.0, 0.5, -1.3, 0.05)
        with self.assertRaisesRegex(ValueError, "requires 17 initial-state values"):
            integrate_coupled(plant, physical_parameters(2.0), y0, (0.0, 0.01),
                              terminal_voltage_v=4.0, dynamic_suction_parameters=suction)
        with self.assertRaisesRegex(ValueError, "requires 16 initial-state values"):
            integrate_coupled(plant, physical_parameters(2.0), np.append(y0, 0.0),
                              (0.0, 0.01), terminal_voltage_v=4.0)

    def test_dynamic_suction_parameters_reject_invalid_values(self):
        for args in ((0.0, 0.5, -1.3, 0.05), (120.0, -0.1, -1.3, 0.05),
                     (120.0, 0.5, -1.3, 0.0), (120.0, 0.5, float("nan"), 0.05)):
            with self.assertRaises(ValueError):
                DynamicSuctionParameters(*args)

    def test_hf_rest_can_use_reported_2_lpm_lower_bound(self):
        plant = load_target_plant()
        y0 = make_state("hf_rest", 2100.0, 2.0)
        result = integrate_coupled(
            plant, physical_parameters(2.0), y0,
            (0.0, 0.1), terminal_voltage_v=4.0,
            t_eval=np.linspace(0.0, 0.1, 21),
        )
        self.assertTrue(result.success, result.message)
        self.assertTrue(np.all(np.isfinite(result.y)))
        self.assertAlmostEqual(float(np.sum(result.y[:10, -1])), float(np.sum(y0[:10])), places=7)
        self.assertGreaterEqual(float(np.min(result.y[13])), 2.0 - 1e-8)
        self.assertLessEqual(float(np.max(result.y[13])), 6.0 + 1e-8)


if __name__ == "__main__":
    unittest.main()

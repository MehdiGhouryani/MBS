"""Short end-to-end software smoke test; all pump/motor/ARX values are synthetic."""
import json
import math
import unittest
from pathlib import Path

import numpy as np

from mbs.closed_loop import simulate_sampled_closed_loop
from mbs.coupled import CoupledParameters, pack_state
from mbs.estimator import ARXStructure, RecursiveARX, TwoStageARXFlowEstimator
from mbs.fuzzy import FuzzyPIController, load_fis_vertex_config
from mbs.legacy_plant import load_target_plant
from mbs.pump_motor import (
    MotorElectricalParameters,
    MotorMechanicalParameters,
    PumpHeadParameters,
)
from mbs.related_pump_models import DynamicSuctionParameters
from mbs.scenarios import (
    reference_flow_lpm,
    scenario_parameter_provider,
    total_volume_rate_provider,
)


class RealCVSSampledLoopSmokeTests(unittest.TestCase):
    def test_dynamic_suction_state_runs_through_sampled_closed_loop(self):
        root = Path(__file__).resolve().parents[1]
        candidate_data = json.loads((root / "config/poincare_candidates_v1_0_19_smoke.json").read_text())
        candidate = next(item for item in candidate_data["scenarios"] if item["scenario"] == "hf_rest")
        initial_state = pack_state(
            candidate["periodic_state_candidate_volumes_ml"],
            candidate["periodic_state_candidate_valve_flows_ml_s"],
            2.0, 2100.0 * 2.0 * math.pi / 60.0, 0.1,
            suction_resistance_mm_hg_s_per_ml=0.0,
        )
        def arx_model(initial_output):
            return RecursiveARX(ARXStructure(1, 1, 1), [1.0, 0.0], [initial_output], [0.0],
                                [[1.0, 0.0], [0.0, 1.0]], 1.0)
        estimator = TwoStageARXFlowEstimator(arx_model(0.0), arx_model(2.0))
        fis, _ = load_fis_vertex_config(root / "config/figure3_membership_visual_approximation.json")
        controller = FuzzyPIController(fis, kp=0.66, ki=2.20, initial_pwm_command=0.4,
                                       initial_error_lpm=0.0, clip_fis_inputs=True)
        parameters = CoupledParameters(
            MotorElectricalParameters(0.01, 1.0, 0.1),
            MotorMechanicalParameters(0.01, 0.0, 0.0, 0.0, 0.0),
            PumpHeadParameters(1.0, -0.001, 0.001),
            0.5, 0.0005, 0.1, 0.0,
            pump_flow_min_lpm=2.0, pump_flow_max_lpm=6.0,
        )
        result = simulate_sampled_closed_loop(
            load_target_plant(), parameters, initial_state, estimator, controller,
            lambda t: 2.0, lambda pwm: 12.0 * pwm, (65.0, 65.02), 0.01,
            scenario_parameters=scenario_parameter_provider("hf_rest"),
            total_volume_rate_ml_s=total_volume_rate_provider("hf_rest"),
            pwm_saturation=lambda command: min(max(command, 0.0), 1.0),
            dynamic_suction_parameters=DynamicSuctionParameters(187.0, 0.5, -1.3, 0.05),
        )
        self.assertTrue(result.success, result.message)
        self.assertEqual(result.states_at_sample.shape[1], 17)
        self.assertEqual(result.final_state.size, 17)
        self.assertGreater(float(result.final_state[16]), 0.0)
        self.assertAlmostEqual(result.external_reservoir_transfer_ml, 5.8, places=4)
        self.assertAlmostEqual(result.extended_mass_balance_error_ml, 0.0, places=3)

    def test_synthetic_full_loop_runs_with_applied_pwm_saturation(self):
        root = Path(__file__).resolve().parents[1]
        candidate_data = json.loads(
            (root / "config/poincare_candidates_v1_0_19_smoke.json").read_text()
        )
        candidate = next(
            item for item in candidate_data["scenarios"]
            if item["scenario"] == "hf_rest"
        )
        initial_state = pack_state(
            candidate["periodic_state_candidate_volumes_ml"],
            candidate["periodic_state_candidate_valve_flows_ml_s"],
            2.0,
            2100.0 * 2.0 * math.pi / 60.0,
            0.1,
        )

        def arx_model(initial_output):
            return RecursiveARX(
                ARXStructure(1, 1, 1),
                [1.0, 0.0],
                [initial_output],
                [0.0],
                [[1.0, 0.0], [0.0, 1.0]],
                1.0,
            )

        estimator = TwoStageARXFlowEstimator(arx_model(0.0), arx_model(2.0))
        fis, _ = load_fis_vertex_config(
            root / "config/figure3_membership_visual_approximation.json"
        )
        controller = FuzzyPIController(
            fis,
            kp=0.66,
            ki=2.20,
            initial_pwm_command=0.4,
            initial_error_lpm=0.0,
            clip_fis_inputs=True,
        )
        parameters = CoupledParameters(
            MotorElectricalParameters(0.01, 1.0, 0.1),
            MotorMechanicalParameters(0.01, 0.0, 0.0, 0.0, 0.0),
            PumpHeadParameters(1.0, -0.001, 0.001),
            0.5,
            0.0005,
            0.1,
            0.0,
            pump_flow_min_lpm=2.0,
            pump_flow_max_lpm=6.0,
        )
        reference = lambda t: reference_flow_lpm(
            t, "hf_rest", phase_rad=-math.pi / 2.0
        )
        result = simulate_sampled_closed_loop(
            load_target_plant(),
            parameters,
            initial_state,
            estimator,
            controller,
            reference,
            lambda pwm: 12.0 * pwm,
            (65.0, 65.1),
            0.05,
            scenario_parameters=scenario_parameter_provider("hf_rest"),
            total_volume_rate_ml_s=total_volume_rate_provider("hf_rest"),
            rtol=1e-6,
            atol=1e-8,
            pwm_saturation=lambda command: min(max(command, 0.0), 1.0),
        )
        self.assertTrue(result.success, result.message)
        self.assertAlmostEqual(result.final_time_s, 65.1)
        self.assertTrue(np.all(result.pwm_command >= 0.0))
        self.assertTrue(np.all(result.pwm_command <= 1.0))
        self.assertTrue(np.all(result.requested_pwm_command >= result.pwm_command))
        np.testing.assert_allclose(result.terminal_voltage_v, 12.0 * result.pwm_command)
        self.assertTrue(np.all(result.true_pump_flow_lpm >= 2.0))
        self.assertTrue(np.all(result.true_pump_flow_lpm <= 6.0))
        self.assertAlmostEqual(result.external_reservoir_transfer_ml, 29.0, places=4)
        self.assertAlmostEqual(result.extended_mass_balance_error_ml, 0.0, places=3)


if __name__ == "__main__":
    unittest.main()

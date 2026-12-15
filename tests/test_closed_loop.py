import unittest
from pathlib import Path
import numpy as np

from mbs.closed_loop import MotorLoadObserver, simulate_sampled_closed_loop
from mbs.coupled import STORAGE_NODES, VALVE_IDS, CoupledParameters, pack_state
from mbs.estimator import ARXStructure, RecursiveARX, TwoStageARXFlowEstimator
from mbs.fuzzy import FuzzyPIController, load_fis_vertex_config
from mbs.pump_motor import (
    MotorElectricalParameters, MotorMechanicalParameters, PumpHeadParameters,
)


class MotorObserverTests(unittest.TestCase):
    def test_recovers_distinct_steady_loads_at_equal_speed(self):
        electrical = MotorElectricalParameters(0.01, 1.0, 0.01)
        m = MotorMechanicalParameters(0.001, 0, 1.456e-8, 0.001, 0)
        for flow in (2, 4):
            w = 250.0
            current = (m.c*w + m.b*flow*w**2) / 0.2
            voltage = electrical.k_emf_v_s*w + current*electrical.resistance_ohm
            observer = MotorLoadObserver(electrical, m, 0.2, 0.1)
            self.assertEqual(observer.update(w, current, 0.0, 3.0), 3.0)
            self.assertAlmostEqual(observer.update(w, current, voltage, 3.0), flow)

    def test_rejects_flow_independent_motor(self):
        with self.assertRaises(ValueError):
            MotorLoadObserver(params().motor_electrical, params().motor_mechanical, 0.5, 0.1)


class FakeCVSPlant:
    storage_nodes = STORAGE_NODES

    def pressure_state(self, volumes_ml, t_s, scenario_parameters=None):
        return {"P_lv": 0.0, "P_ao": 0.0, "P_la": 0.0, "P_ra": 0.0,
                "P_rv": 0.0, "P_pa": 0.0}

    def volume_rhs(self, pressures, valve_flows_ml_s, pump_flow_ml_s, scenario_parameters=None):
        out = {key: 0.0 for key in STORAGE_NODES}
        out["P_lv"] = -pump_flow_ml_s
        out["P_ao"] = pump_flow_ml_s
        return out

    def valve_flow_rhs(self, valve_id, p_upstream, p_downstream, q_ml_s):
        return 0.0


def params():
    return CoupledParameters(
        MotorElectricalParameters(0.1, 1.0, 1.0),
        MotorMechanicalParameters(1.0, 0.0, 0.0, 0.0, 0.0),
        PumpHeadParameters(10.0, 0.0, 0.0),
        torque_constant_nm_per_a=0.5,
        cannula_resistance_coefficient=0.0,
        cannula_inertance_mm_hg_s2_per_ml=1.0,
        suction_resistance_mm_hg_s_per_ml=0.0,
    )


def state0():
    volumes = {key: 1000.0 for key in STORAGE_NODES}
    valves = {key: 0.0 for key in VALVE_IDS}
    return pack_state(volumes, valves, 5.5, 0.0, 0.0)


def make_estimator():
    def model():
        return RecursiveARX(
            ARXStructure(na=0, nb=1, nk=1),
            coefficients=[0.0],
            initial_output_history=[],
            initial_input_history=[0.0],
            initial_covariance=[[1.0]],
            forgetting_factor=1.0,
        )
    return TwoStageARXFlowEstimator(model(), model())


class RecordingEstimator:
    def __init__(self):
        self.inputs = []

    def step(self, applied_pwm):
        self.inputs.append(float(applied_pwm))
        return 0.0, 0.0


class SampledClosedLoopTests(unittest.TestCase):
    def test_sensorless_sampled_loop_runs_without_true_flow_feedback(self):
        config = Path(__file__).resolve().parents[1] / "config/figure3_membership_visual_approximation.json"
        fis, _ = load_fis_vertex_config(config)
        controller = FuzzyPIController(
            fis, kp=0.66, ki=2.20, initial_pwm_command=0.4, initial_error_lpm=4.0
        )
        result = simulate_sampled_closed_loop(
            plant=FakeCVSPlant(),
            physical_parameters=params(),
            initial_state=state0(),
            estimator=make_estimator(),
            controller=controller,
            reference_flow=lambda _t: 4.0,
            pwm_to_terminal_voltage=lambda pwm: 1.0 + 0.1 * pwm,
            t_span=(0.0, 0.1),
            sample_period_s=0.05,
        )
        self.assertTrue(result.success, result.message)
        self.assertEqual(result.sample_times_s.size, 2)
        self.assertEqual(result.states_at_sample.shape, (2, 16))
        self.assertTrue(np.all(result.estimated_flow_lpm == 0.0))
        self.assertTrue(np.all(np.isfinite(result.true_pump_flow_lpm)))
        self.assertGreater(result.pwm_command[-1], 0.4)
        self.assertTrue(np.all(np.isfinite(result.terminal_voltage_v)))

    def test_saturated_applied_pwm_is_fed_back_to_estimator_and_controller(self):
        config = Path(__file__).resolve().parents[1] / "config/figure3_membership_visual_approximation.json"
        fis, _ = load_fis_vertex_config(config)
        controller = FuzzyPIController(
            fis, kp=0.66, ki=2.20, initial_pwm_command=0.4, initial_error_lpm=4.0
        )
        estimator = RecordingEstimator()
        result = simulate_sampled_closed_loop(
            plant=FakeCVSPlant(),
            physical_parameters=params(),
            initial_state=state0(),
            estimator=estimator,
            controller=controller,
            reference_flow=lambda _t: 4.0,
            pwm_to_terminal_voltage=lambda pwm: 1.0 + 0.1 * pwm,
            t_span=(0.0, 0.1),
            sample_period_s=0.05,
            pwm_saturation=lambda command: min(max(command, 0.0), 0.25),
        )
        self.assertTrue(result.success, result.message)
        np.testing.assert_allclose(result.pwm_command, [0.25, 0.25])
        np.testing.assert_allclose(estimator.inputs, [0.25, 0.25])
        self.assertTrue(np.all(result.requested_pwm_command >= result.pwm_command))
        self.assertAlmostEqual(controller.pwm_command, 0.25)
        np.testing.assert_allclose(result.terminal_voltage_v, [1.025, 1.025])

    def test_time_varying_scenario_provider_is_accepted(self):
        config = Path(__file__).resolve().parents[1] / "config/figure3_membership_visual_approximation.json"
        fis, _ = load_fis_vertex_config(config)
        controller = FuzzyPIController(
            fis, kp=0.66, ki=2.20, initial_pwm_command=0.4, initial_error_lpm=4.0
        )
        result = simulate_sampled_closed_loop(
            FakeCVSPlant(), params(), state0(), make_estimator(), controller,
            reference_flow=lambda _t: 4.0,
            pwm_to_terminal_voltage=lambda pwm: 1.0 + 0.1 * pwm,
            t_span=(0.0, 0.05), sample_period_s=0.05,
            scenario_parameters=lambda _t: {},
        )
        self.assertTrue(result.success, result.message)


    def test_failure_preserves_last_valid_event_state_and_volume_ledger(self):
        class ClosingThenFailingPlant(FakeCVSPlant):
            def pressure_state(self, volumes_ml, t_s, scenario_parameters=None):
                if t_s > 0.02:
                    raise ValueError("synthetic failure after the valve event")
                return {
                    "P_lv": 0.0, "P_ao": 0.0, "P_la": 0.0,
                    "P_ra": 0.0, "P_rv": 0.0, "P_pa": 0.0,
                }

            def volume_rhs(self, pressures, valve_flows_ml_s, pump_flow_ml_s, scenario_parameters=None):
                out = {key: 0.0 for key in STORAGE_NODES}
                out["P_lv"] = -pump_flow_ml_s
                out["P_ao"] = pump_flow_ml_s
                return out

            def valve_flow_rhs(self, valve_id, p_upstream, p_downstream, q_ml_s):
                return -1.0 if valve_id == "LA_TO_LV" and q_ml_s > 0.0 else 0.0

        config = Path(__file__).resolve().parents[1] / "config/figure3_membership_visual_approximation.json"
        fis, _ = load_fis_vertex_config(config)
        controller = FuzzyPIController(
            fis, kp=0.66, ki=2.20, initial_pwm_command=0.4,
            initial_error_lpm=0.0, clip_fis_inputs=True,
        )
        y0 = state0()
        y0[10] = 0.01  # close a one-way valve before the deliberate domain failure
        result = simulate_sampled_closed_loop(
            plant=ClosingThenFailingPlant(),
            physical_parameters=params(),
            initial_state=y0,
            estimator=make_estimator(),
            controller=controller,
            reference_flow=lambda _t: 4.0,
            pwm_to_terminal_voltage=lambda _pwm: 1.0,
            t_span=(0.0, 0.1),
            sample_period_s=0.1,
            total_volume_rate_ml_s=-3.0,
            max_step_s=0.005,
        )
        self.assertFalse(result.success)
        self.assertGreater(result.final_time_s, 0.0)
        self.assertLess(result.final_time_s, 0.02)
        self.assertAlmostEqual(
            result.external_reservoir_transfer_ml,
            3.0 * result.final_time_s,
            places=5,
        )
        self.assertAlmostEqual(result.extended_mass_balance_error_ml, 0.0, places=4)


if __name__ == "__main__":
    unittest.main()

import unittest
import numpy as np

from mbs.coupled import (
    STORAGE_NODES, VALVE_IDS, CoupledParameters,
    pack_state, coupled_rhs, hydraulic_flow_rhs_lpm_s, integrate_coupled,
)
from mbs.pump_motor import (
    MotorElectricalParameters, MotorMechanicalParameters, PumpHeadParameters,
)


class FakeCVSPlant:
    storage_nodes = STORAGE_NODES

    def pressure_state(self, volumes_ml, t_s, scenario_parameters=None):
        return {
            "P_lv": 0.0, "P_ao": 0.0, "P_la": 0.0, "P_ra": 0.0,
            "P_rv": 0.0, "P_pa": 0.0,
        }

    def volume_rhs(self, pressures, valve_flows_ml_s, pump_flow_ml_s, scenario_parameters=None):
        out = {key: 0.0 for key in STORAGE_NODES}
        out["P_lv"] = -pump_flow_ml_s
        out["P_ao"] = pump_flow_ml_s
        return out

    def valve_flow_rhs(self, valve_id, p_upstream, p_downstream, q_ml_s):
        return 0.0


def synthetic_parameters():
    return CoupledParameters(
        motor_electrical=MotorElectricalParameters(0.1, 1.0, 1.0),
        motor_mechanical=MotorMechanicalParameters(1.0, 0.0, 0.0, 0.0, 0.0),
        pump_head=PumpHeadParameters(10.0, 0.0, 0.0),
        torque_constant_nm_per_a=0.5,
        cannula_resistance_coefficient=0.0,
        cannula_inertance_mm_hg_s2_per_ml=1.0,
        suction_resistance_mm_hg_s_per_ml=0.0,
    )


def initial_state():
    volumes = {key: 1000.0 for key in STORAGE_NODES}
    valves = {key: 0.0 for key in VALVE_IDS}
    return pack_state(volumes, valves, 3.0, 0.0, 0.0)


class CoupledSystemTests(unittest.TestCase):
    def test_pump_flow_is_injected_into_cvs_in_internal_units(self):
        dy = coupled_rhs(0.0, initial_state(), FakeCVSPlant(), synthetic_parameters(), 10.0)
        q_ml_s = 3.0 * 1000.0 / 60.0
        self.assertAlmostEqual(dy[3], -q_ml_s)
        self.assertAlmostEqual(dy[6], q_ml_s)

    def test_pump_hydraulic_rhs_uses_explicit_head_and_inertance(self):
        dq = hydraulic_flow_rhs_lpm_s(0.0, 0.0, 0.0, 0.0, synthetic_parameters())
        self.assertAlmostEqual(dq, 0.6)

    def test_motor_electrical_state_is_integrated(self):
        dy = coupled_rhs(0.0, initial_state(), FakeCVSPlant(), synthetic_parameters(), 10.0)
        self.assertAlmostEqual(dy[15], 10.0)

    def test_integrator_runs_short_synthetic_case(self):
        result = integrate_coupled(
            FakeCVSPlant(), synthetic_parameters(), initial_state(),
            (0.0, 0.1), terminal_voltage_v=1.0,
            t_eval=np.linspace(0.0, 0.1, 6),
        )
        self.assertTrue(result.success, result.message)
        self.assertEqual(result.y.shape, (16, 6))
        self.assertTrue(np.all(np.isfinite(result.y)))

    def test_pump_flow_upper_limit_is_enforced_by_event(self):
        y0 = initial_state()
        y0[13] = 5.99
        result = integrate_coupled(
            FakeCVSPlant(), synthetic_parameters(), y0,
            (0.0, 0.1), terminal_voltage_v=10.0,
            t_eval=np.linspace(0.0, 0.1, 11),
        )
        self.assertTrue(result.success, result.message)
        self.assertLessEqual(float(np.max(result.y[13])), 6.0 + 1e-8)
        self.assertTrue(any(event[1] == "pump:max" for event in result.events))

    def test_pump_flow_lower_limit_is_enforced_by_event(self):
        class HighAfterloadPlant(FakeCVSPlant):
            def pressure_state(self, volumes_ml, t_s, scenario_parameters=None):
                return {
                    "P_lv": 0.0, "P_ao": 100.0, "P_la": 0.0, "P_ra": 0.0,
                    "P_rv": 0.0, "P_pa": 0.0,
                }

        y0 = initial_state()
        y0[13] = 2.51
        result = integrate_coupled(
            HighAfterloadPlant(), synthetic_parameters(), y0,
            (0.0, 0.1), terminal_voltage_v=1.0,
            t_eval=np.linspace(0.0, 0.1, 11),
        )
        self.assertTrue(result.success, result.message)
        self.assertGreaterEqual(float(np.min(result.y[13])), 2.5 - 1e-8)
        self.assertTrue(any(event[1] == "pump:min" for event in result.events))

    def test_hf_rest_can_override_minimum_flow_to_reported_2_lpm(self):
        class HighAfterloadPlant(FakeCVSPlant):
            def pressure_state(self, volumes_ml, t_s, scenario_parameters=None):
                return {
                    "P_lv": 0.0, "P_ao": 100.0, "P_la": 0.0, "P_ra": 0.0,
                    "P_rv": 0.0, "P_pa": 0.0,
                }

        base = synthetic_parameters()
        scenario_parameters = CoupledParameters(
            motor_electrical=base.motor_electrical,
            motor_mechanical=base.motor_mechanical,
            pump_head=base.pump_head,
            torque_constant_nm_per_a=base.torque_constant_nm_per_a,
            cannula_resistance_coefficient=base.cannula_resistance_coefficient,
            cannula_inertance_mm_hg_s2_per_ml=base.cannula_inertance_mm_hg_s2_per_ml,
            suction_resistance_mm_hg_s_per_ml=base.suction_resistance_mm_hg_s_per_ml,
            pump_flow_min_lpm=2.0,
            pump_flow_max_lpm=6.0,
        )
        y0 = initial_state()
        y0[13] = 2.01
        result = integrate_coupled(
            HighAfterloadPlant(), scenario_parameters, y0,
            (0.0, 0.1), terminal_voltage_v=1.0,
            t_eval=np.linspace(0.0, 0.1, 11),
        )
        self.assertTrue(result.success, result.message)
        self.assertGreaterEqual(float(np.min(result.y[13])), 2.0 - 1e-8)
        self.assertTrue(any(event[1] == "pump:min" for event in result.events))

    def test_one_way_valve_flow_is_projected_to_zero(self):
        class ClosingValvePlant(FakeCVSPlant):
            def valve_flow_rhs(self, valve_id, p_upstream, p_downstream, q_ml_s):
                return -1.0 if valve_id == "LA_TO_LV" and q_ml_s > 0.0 else 0.0

        y0 = initial_state()
        y0[10] = 0.01
        result = integrate_coupled(
            ClosingValvePlant(), synthetic_parameters(), y0,
            (0.0, 0.05), terminal_voltage_v=1.0,
            t_eval=np.linspace(0.0, 0.05, 11),
        )
        self.assertTrue(result.success, result.message)
        self.assertGreaterEqual(float(np.min(result.y[10])), -1e-12)
        self.assertTrue(any(event[1] == "valve:LA_TO_LV" for event in result.events))

    def test_external_volume_sink_is_distributed_proportionally(self):
        y0 = initial_state()
        derivative = coupled_rhs(
            65.0, y0, FakeCVSPlant(), synthetic_parameters(),
            terminal_voltage_v=1.0, total_volume_rate_ml_s=-30.0,
        )
        self.assertAlmostEqual(float(np.sum(derivative[:10])), -30.0, places=8)

    def test_time_varying_external_volume_sink_uses_current_time(self):
        y0 = initial_state()
        derivative = coupled_rhs(
            65.0, y0, FakeCVSPlant(), synthetic_parameters(),
            terminal_voltage_v=1.0,
            total_volume_rate_ml_s=lambda t: -290.0 if 60.0 <= t <= 70.0 else 0.0,
        )
        self.assertAlmostEqual(float(np.sum(derivative[:10])), -290.0, places=8)

    def test_unidentified_physical_parameters_are_required(self):
        with self.assertRaises(TypeError):
            CoupledParameters()  # type: ignore[call-arg]


    def test_integrator_tracks_removed_volume_in_signed_external_ledger(self):
        result = integrate_coupled(
            FakeCVSPlant(), synthetic_parameters(), initial_state(),
            (0.0, 2.0), terminal_voltage_v=0.0,
            total_volume_rate_ml_s=-3.0,
            t_eval=np.asarray([0.0, 1.0, 2.0]),
        )
        self.assertTrue(result.success, result.message)
        self.assertEqual(result.y.shape, (16, 3))
        self.assertAlmostEqual(result.initial_total_volume_ml, 10000.0, places=8)
        self.assertAlmostEqual(result.final_total_volume_ml, 9994.0, places=7)
        self.assertAlmostEqual(result.external_reservoir_transfer_final_ml, 6.0, places=7)
        self.assertAlmostEqual(result.extended_mass_balance_error_ml, 0.0, places=7)
        self.assertAlmostEqual(result.external_reservoir_transfer_ml[-1], 6.0, places=7)

    def test_time_varying_source_and_sink_have_signed_mass_accounting(self):
        rate = lambda t: -3.0 if t < 1.0 else 2.0
        result = integrate_coupled(
            FakeCVSPlant(), synthetic_parameters(), initial_state(),
            (0.0, 2.0), terminal_voltage_v=0.0,
            total_volume_rate_ml_s=rate,
            total_volume_rate_breakpoints_s=[1.0],
            rtol=1e-10, atol=1e-12,
            t_eval=np.asarray([0.0, 1.0, 2.0]),
        )
        self.assertTrue(result.success, result.message)
        self.assertAlmostEqual(result.final_total_volume_ml, 9999.0, places=7)
        self.assertAlmostEqual(result.external_reservoir_transfer_final_ml, 1.0, places=7)
        self.assertAlmostEqual(result.extended_mass_balance_error_ml, 0.0, places=7)


    def test_external_volume_breakpoints_must_be_ordered_inside_span(self):
        with self.assertRaisesRegex(ValueError, "strictly increasing and inside"):
            integrate_coupled(
                FakeCVSPlant(), synthetic_parameters(), initial_state(),
                (0.0, 2.0), terminal_voltage_v=0.0,
                total_volume_rate_ml_s=-1.0,
                total_volume_rate_breakpoints_s=[1.0, 1.0],
            )


if __name__ == "__main__":
    unittest.main()

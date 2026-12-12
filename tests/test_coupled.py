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
    return pack_state(volumes, valves, 0.2, 0.0, 0.0)


class CoupledSystemTests(unittest.TestCase):
    def test_pump_flow_is_injected_into_cvs_in_internal_units(self):
        dy = coupled_rhs(0.0, initial_state(), FakeCVSPlant(), synthetic_parameters(), 10.0)
        q_ml_s = 0.2 * 1000.0 / 60.0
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

    def test_unidentified_physical_parameters_are_required(self):
        with self.assertRaises(TypeError):
            CoupledParameters()  # type: ignore[call-arg]


if __name__ == "__main__":
    unittest.main()

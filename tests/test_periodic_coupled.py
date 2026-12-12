"""Tests for the full 16-state coupled Poincare initializer."""
import unittest

import numpy as np

from mbs.coupled import (
    STORAGE_NODES,
    VALVE_IDS,
    CoupledParameters,
    pack_state,
)
from mbs.periodic_coupled import solve_periodic_coupled_state
from mbs.pump_motor import (
    MotorElectricalParameters,
    MotorMechanicalParameters,
    PumpHeadParameters,
)


class EquilibriumCVSPlant:
    """Synthetic fixed-point plant used only to test the solver contract."""
    storage_nodes = STORAGE_NODES

    def pressure_state(self, volumes_ml, t_s, scenario_parameters=None):
        return {
            "P_lv": 0.0, "P_ao": 4.0, "P_la": 0.0, "P_ra": 0.0,
            "P_rv": 0.0, "P_pa": 0.0,
        }

    def volume_rhs(self, pressures, valve_flows_ml_s, pump_flow_ml_s, scenario_parameters=None):
        return {key: 0.0 for key in STORAGE_NODES}

    def valve_flow_rhs(self, valve_id, p_upstream, p_downstream, q_ml_s):
        return 0.0


def equilibrium_parameters():
    return CoupledParameters(
        motor_electrical=MotorElectricalParameters(0.1, 1.0, 1.0),
        motor_mechanical=MotorMechanicalParameters(1.0, 0.0, 0.0, 0.25, 0.0),
        pump_head=PumpHeadParameters(0.0, 0.0, 1.0),
        torque_constant_nm_per_a=0.5,
        cannula_resistance_coefficient=0.0,
        cannula_inertance_mm_hg_s2_per_ml=1.0,
        suction_resistance_mm_hg_s_per_ml=0.0,
        pump_flow_min_lpm=2.5,
        pump_flow_max_lpm=6.0,
    )


def equilibrium_state():
    volumes = {key: 580.0 for key in STORAGE_NODES}
    valves = {key: 0.0 for key in VALVE_IDS}
    return pack_state(volumes, valves, 3.0, 2.0, 1.0)


class CoupledPeriodicSolverTests(unittest.TestCase):
    def test_returns_converged_full_16_state_fixed_point(self):
        result = solve_periodic_coupled_state(
            EquilibriumCVSPlant(),
            equilibrium_parameters(),
            equilibrium_state(),
            period_s=0.8,
            terminal_voltage_v=1.2,
            expected_total_volume_ml=5800.0,
            max_cycles=5,
            max_step_s=0.05,
        )
        self.assertEqual(result["status"], "CONVERGED", result["failure"])
        self.assertEqual(result["state_dimension"], 16)
        self.assertEqual(result["cycles"], 3)
        self.assertLessEqual(result["final_residual"]["max_volume_delta_ml"], 0.05)
        self.assertLessEqual(result["final_residual"]["pump_flow_delta_lpm"], 0.01)
        self.assertAlmostEqual(result["pump_flow_lpm"], 3.0)
        self.assertAlmostEqual(result["rotor_speed_rad_s"], 2.0)
        self.assertAlmostEqual(result["motor_current_a"], 1.0)

    def test_rejects_incomplete_13_state_cvs_candidate(self):
        with self.assertRaisesRegex(ValueError, "exactly 16 states"):
            solve_periodic_coupled_state(
                EquilibriumCVSPlant(),
                equilibrium_parameters(),
                np.zeros(13),
                period_s=0.8,
                terminal_voltage_v=1.2,
            )

    def test_rejects_wrong_initial_total_volume(self):
        with self.assertRaisesRegex(ValueError, "does not match expected"):
            solve_periodic_coupled_state(
                EquilibriumCVSPlant(), equilibrium_parameters(), equilibrium_state(),
                period_s=0.8, terminal_voltage_v=1.2,
                expected_total_volume_ml=5700.0,
            )

    def test_requires_explicit_motor_pump_parameters(self):
        with self.assertRaises(TypeError):
            CoupledParameters()  # type: ignore[call-arg]


if __name__ == "__main__":
    unittest.main()

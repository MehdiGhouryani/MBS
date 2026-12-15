import math
from types import SimpleNamespace
import unittest

from scipy.integrate import solve_ivp

from mbs.pump_motor import MotorElectricalParameters, MotorMechanicalParameters
from mbs.speed_replay import endpoint_speed_voltage


class SpeedReplayTests(unittest.TestCase):
    def test_feed_forward_tracks_reported_endpoints(self):
        electrical = MotorElectricalParameters(0.01, 1.0, 0.01)
        mechanical = MotorMechanicalParameters(0.001, 0.0, 0.0, 0.001, 0.0)
        kt = 0.2
        parameters = SimpleNamespace(motor_electrical=electrical, motor_mechanical=mechanical,
                                     torque_constant_nm_per_a=kt)
        command = endpoint_speed_voltage(parameters, 2800, 3500)
        start = 2800 * math.tau / 60

        def rhs(t, state):
            omega, current = state
            return ((kt * current - mechanical.c * omega) / mechanical.inertia_kg_m2,
                    (command(t, state) - electrical.k_emf_v_s * omega
                     - electrical.resistance_ohm * current) / electrical.inductance_h)

        solved = solve_ivp(rhs, (59, 71), (start, mechanical.c * start / kt),
                           t_eval=[60, 65, 70, 71], method="Radau", rtol=1e-8, atol=1e-10)
        self.assertTrue(solved.success)
        for omega, expected in zip(solved.y[0], (2800, 3150, 3500, 3500)):
            self.assertAlmostEqual(omega * 60 / math.tau, expected, delta=0.01)

"""Unit tests for the explicit-parameter motor and pump equations."""
import math
import unittest

from mbs.pump_motor import (
    ModelDomainError,
    MotorElectricalParameters,
    MotorMechanicalParameters,
    PumpHeadParameters,
    motor_electrical_rhs,
    motor_mechanical_rhs,
    pump_head_mm_hg,
    related_ventrassist_2014_electrical_reference,
    related_ventrassist_2018_torque_constant_nm_per_a,
)


class PumpMotorEquationTests(unittest.TestCase):
    # Synthetic fixtures only: these are NOT article parameters.
    def test_motor_electrical_equation(self):
        p = MotorElectricalParameters(0.01, 2.0, 0.5)
        self.assertAlmostEqual(motor_electrical_rhs(12.0, 100.0, 1.0, p), 18.0)

    def test_motor_mechanical_equation(self):
        p = MotorMechanicalParameters(0.01, 0.001, 0.0001, 0.002, 1e-7)
        self.assertAlmostEqual(motor_mechanical_rhs(3.0, 100.0, 2.0, p), -220.0)

    def test_pump_head_equation(self):
        p = PumpHeadParameters(1.0, -0.01, 0.001)
        self.assertAlmostEqual(pump_head_mm_hg(5.0, 200.0, p), 39.75)

    def test_related_ventrassist_2014_motor_reference_profile(self):
        p = related_ventrassist_2014_electrical_reference()
        self.assertAlmostEqual(p.k_emf_v_s, 0.01696, places=10)
        self.assertAlmostEqual(p.resistance_ohm, 1.38, places=10)
        self.assertAlmostEqual(p.inductance_h, 0.439e-3, places=12)

    def test_related_motor_back_emf_voltage_lower_bounds(self):
        p = related_ventrassist_2014_electrical_reference()
        for rpm, expected in (
            (2100.0, 3.7296987983),
            (2800.0, 4.9729317311),
            (2950.0, 5.2393387881),
            (3500.0, 6.2161646639),
        ):
            omega = rpm * 2.0 * math.pi / 60.0
            self.assertAlmostEqual(p.k_emf_v_s * omega, expected, places=8)

    def test_related_ventrassist_torque_constant_from_2018_ode(self):
        self.assertAlmostEqual(
            related_ventrassist_2018_torque_constant_nm_per_a(),
            0.02544,
            places=10,
        )

    def test_unidentified_coefficients_are_never_defaulted(self):
        with self.assertRaises(TypeError):
            PumpHeadParameters()  # type: ignore[call-arg]
        with self.assertRaises(TypeError):
            MotorElectricalParameters()  # type: ignore[call-arg]

    def test_invalid_domains_are_rejected(self):
        p_e = MotorElectricalParameters(0.01, 2.0, 0.5)
        p_m = MotorMechanicalParameters(0.01, 0.001, 0.0001, 0.002, 1e-7)
        p_p = PumpHeadParameters(1.0, -0.01, 0.001)
        with self.assertRaises(ModelDomainError):
            motor_electrical_rhs(12.0, -1.0, 1.0, p_e)
        with self.assertRaises(ModelDomainError):
            motor_mechanical_rhs(-0.1, 100.0, 2.0, p_m)
        with self.assertRaises(ModelDomainError):
            pump_head_mm_hg(float("nan"), 100.0, p_p)
        with self.assertRaises(ModelDomainError):
            MotorElectricalParameters(0.01, 2.0, 0.0)

    def test_results_are_finite(self):
        p_e = MotorElectricalParameters(0.01, 2.0, 0.5)
        p_m = MotorMechanicalParameters(0.01, 0.001, 0.0001, 0.002, 1e-7)
        p_p = PumpHeadParameters(1.0, -0.01, 0.001)
        values = (
            motor_electrical_rhs(12.0, 100.0, 1.0, p_e),
            motor_mechanical_rhs(3.0, 100.0, 2.0, p_m),
            pump_head_mm_hg(5.0, 200.0, p_p),
        )
        self.assertTrue(all(math.isfinite(x) for x in values))


if __name__ == "__main__":
    unittest.main()

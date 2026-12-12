import math
import unittest

from mbs.related_pump_models import (
    RelatedPumpModelError,
    cannula_pressure_drop_mm_hg,
    suction_resistance_rhs,
    suction_resistance_steady_state_mm_hg_s_per_ml,
    ventrassist_2008_corrected_power_coefficient,
    ventrassist_2008_flow_coefficient,
    ventrassist_2008_pressure_coefficient,
    ventrassist_2008_speed_offset,
    ventrassist_2008_viscosity_factor,
)


class RelatedVentrAssistPumpModelTests(unittest.TestCase):
    # Lim et al. (2010) pig-model parameters; not target 2022 defaults.
    K_R = 0.006
    K_S1 = 0.5
    K_S2 = -1.3
    TAU = 0.05

    def test_cannula_pressure_drop_uses_published_flow_dependent_resistance(self):
        self.assertAlmostEqual(cannula_pressure_drop_mm_hg(50.0, self.K_R), 15.0)
        self.assertAlmostEqual(cannula_pressure_drop_mm_hg(0.0, self.K_R), 0.0)
        self.assertAlmostEqual(cannula_pressure_drop_mm_hg(-50.0, self.K_R), -15.0)

    def test_suction_resistance_is_zero_at_and_above_threshold(self):
        self.assertEqual(
            suction_resistance_steady_state_mm_hg_s_per_ml(
                100.0, 100.0, self.K_S1, self.K_S2
            ),
            0.0,
        )
        self.assertEqual(
            suction_resistance_steady_state_mm_hg_s_per_ml(
                110.0, 100.0, self.K_S1, self.K_S2
            ),
            0.0,
        )

    def test_suction_resistance_increases_exponentially_below_threshold(self):
        value = suction_resistance_steady_state_mm_hg_s_per_ml(
            99.0, 100.0, self.K_S1, self.K_S2
        )
        self.assertAlmostEqual(value, 0.5 * math.exp(1.3), places=10)

    def test_first_order_suction_resistance_dynamics(self):
        derivative = suction_resistance_rhs(
            0.0, 99.0, 100.0, self.K_S1, self.K_S2, self.TAU
        )
        self.assertAlmostEqual(derivative, 10.0 * math.exp(1.3), places=8)

    def test_2008_viscosity_and_speed_corrections_match_published_fits(self):
        self.assertAlmostEqual(ventrassist_2008_viscosity_factor(1.0), 0.9985)
        self.assertAlmostEqual(ventrassist_2008_speed_offset(1.0), 0.003442)

    def test_2008_corrected_power_flow_and_pressure_coefficients(self):
        corrected = ventrassist_2008_corrected_power_coefficient(0.01, 1.0, 1.0)
        self.assertAlmostEqual(corrected, 0.0065730225338007, places=12)
        phi = ventrassist_2008_flow_coefficient(corrected)
        self.assertAlmostEqual(phi, 0.008053144571007339, places=12)
        psi = ventrassist_2008_pressure_coefficient(0.01)
        self.assertAlmostEqual(psi, 0.066797, places=12)

    def test_2008_correction_rejects_nonpositive_ratios(self):
        with self.assertRaises(RelatedPumpModelError):
            ventrassist_2008_viscosity_factor(0.0)
        with self.assertRaises(RelatedPumpModelError):
            ventrassist_2008_speed_offset(-1.0)

    def test_lim2012_cannula_is_piecewise_and_flow_direction_aware(self):
        from mbs.related_pump_models import (
            lim2012_cannula_pressure_drop_mm_hg,
            lim2012_cannula_resistance,
        )
        krn, krp, kr2, qr = 0.02, 0.007, 0.007, 1.4
        self.assertAlmostEqual(lim2012_cannula_resistance(-10.0, krn, krp, kr2, qr), krn)
        self.assertAlmostEqual(lim2012_cannula_resistance(1.0, krn, krp, kr2, qr), krp)
        self.assertAlmostEqual(lim2012_cannula_resistance(qr, krn, krp, kr2, qr), krp)
        self.assertAlmostEqual(
            lim2012_cannula_resistance(11.4, krn, krp, kr2, qr),
            krp + kr2 * 10.0**0.7,
        )
        self.assertAlmostEqual(lim2012_cannula_pressure_drop_mm_hg(-10.0, krn, krp, kr2, qr), -0.2)
        self.assertAlmostEqual(lim2012_cannula_pressure_drop_mm_hg(0.0, krn, krp, kr2, qr), 0.0)

    def test_lim2012_cannula_rejects_negative_coefficients(self):
        from mbs.related_pump_models import lim2012_cannula_resistance
        with self.assertRaises(RelatedPumpModelError):
            lim2012_cannula_resistance(1.0, -0.1, 0.007, 0.007, 1.4)

    def test_invalid_threshold_and_time_constant_are_rejected(self):
        with self.assertRaises(RelatedPumpModelError):
            suction_resistance_steady_state_mm_hg_s_per_ml(
                99.0, 0.0, self.K_S1, self.K_S2
            )
        with self.assertRaises(RelatedPumpModelError):
            suction_resistance_rhs(
                0.0, 99.0, 100.0, self.K_S1, self.K_S2, 0.0
            )


if __name__ == "__main__":
    unittest.main()

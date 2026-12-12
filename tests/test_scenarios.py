import unittest

from mbs.scenarios import (
    reference_flow_lpm, reference_flow_envelope_lpm, scenario_protocol,
    scenario_total_volume_rate_ml_s,
)


class TargetScenarioScheduleTests(unittest.TestCase):
    def test_rest_protocol_ramps_volume_and_reference(self):
        before = scenario_protocol(59.0, "rest")
        middle = scenario_protocol(65.0, "rest")
        after = scenario_protocol(71.0, "rest")
        self.assertEqual(before["ramp_fraction"], 0.0)
        self.assertAlmostEqual(middle["ramp_fraction"], 0.5)
        self.assertEqual(after["ramp_fraction"], 1.0)
        self.assertAlmostEqual(middle["V_total_ml"], 4350.0)
        self.assertAlmostEqual(middle["reference_mean_lpm"], 3.25)
        self.assertAlmostEqual(scenario_total_volume_rate_ml_s(65.0, "rest"), -290.0)

    def test_constant_speed_scenario_disables_controller_and_removes_30_ml_s(self):
        protocol = scenario_protocol(65.0, "constant_speed")
        self.assertFalse(protocol["control_enabled"])
        self.assertAlmostEqual(protocol["V_total_ml"], 5650.0)
        self.assertIsNone(reference_flow_lpm(65.0, "constant_speed"))
        self.assertAlmostEqual(scenario_total_volume_rate_ml_s(65.0, "constant_speed"), -30.0)

    def test_exercise_contractility_resistance_and_reference_ramp(self):
        protocol = scenario_protocol(65.0, "exercise")
        self.assertAlmostEqual(protocol["Ees_lv"], 0.781)
        self.assertAlmostEqual(protocol["Ees_rv"], 0.583)
        self.assertAlmostEqual(protocol["R_sa"], 0.8325)
        self.assertAlmostEqual(protocol["reference_mean_lpm"], 2.75)
        methods_qr = reference_flow_lpm(65.0, "exercise", "methods")
        results_qr = reference_flow_lpm(65.0, "exercise", "results_text")
        self.assertNotAlmostEqual(methods_qr, results_qr)

    def test_healthy_alias_is_constant_speed_and_disables_controller(self):
        protocol = scenario_protocol(65.0, "healthy")
        self.assertFalse(protocol["control_enabled"])
        self.assertIsNone(reference_flow_lpm(65.0, "healthy"))
        self.assertAlmostEqual(scenario_total_volume_rate_ml_s(65.0, "healthy"), -30.0)

    def test_reference_flow_period_and_phase_are_explicit(self):
        phase_shifted = reference_flow_lpm(0.0, "hf_rest", phase_rad=3.141592653589793 / 2.0)
        period_overridden = reference_flow_lpm(0.4, "hf_rest", period_s=1.6, phase_rad=0.0)
        self.assertAlmostEqual(phase_shifted, 8.5)
        self.assertAlmostEqual(period_overridden, 8.5)

    def test_default_reference_phase_matches_figure4_quarter_cycle_lag(self):
        # Figure 4 shows Qr at its mean when elastance peaks at T/4.
        self.assertAlmostEqual(reference_flow_lpm(0.2, "hf_rest", period_s=0.8), 4.5)
        # At t=0, the same phase places Qr at its minimum.
        self.assertAlmostEqual(reference_flow_lpm(0.0, "hf_rest", period_s=0.8), 0.5)

    def test_literal_reference_envelope_exposes_rest_negative_values(self):
        envelope = reference_flow_envelope_lpm(70.0, "hf_rest")
        self.assertAlmostEqual(envelope[0], -2.0)
        self.assertAlmostEqual(envelope[1], 6.0)

    def test_literal_reference_envelope_exposes_exercise_upper_limit_conflict(self):
        envelope = reference_flow_envelope_lpm(70.0, "hf_exercise")
        self.assertAlmostEqual(envelope[0], -1.0)
        self.assertAlmostEqual(envelope[1], 7.0)

    def test_reference_envelope_is_none_when_controller_is_disabled(self):
        self.assertIsNone(reference_flow_envelope_lpm(70.0, "constant_speed"))

    def test_hf_scenario_aliases_are_supported(self):
        self.assertAlmostEqual(scenario_protocol(65.0, "hf_rest")["reference_mean_lpm"], 3.25)
        self.assertAlmostEqual(scenario_total_volume_rate_ml_s(65.0, "hf_rest"), -290.0)


if __name__ == "__main__":
    unittest.main()

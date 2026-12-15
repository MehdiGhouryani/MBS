import unittest

import pandas as pd

from mbs.control_audit import sampled_control_metrics


class ControlAuditTests(unittest.TestCase):
    def test_pwm_clipping_uses_held_command_intervals_and_ignores_terminal_state(self):
        trace = pd.DataFrame({
            "time_s": [0.0, 0.4, 1.0],
            "pump_flow_lpm": [2.0, 2.0, 2.0],
            "estimated_flow_lpm": [3.0, 2.0, None],
            "reference_flow_lpm": [2.5, 2.5, 2.5],
            "requested_pwm_duty": [0.2, 0.5, None],
            "pwm_duty": [0.4, 0.5, None],
        })
        metrics = sampled_control_metrics(trace, 0.2, 0.7)
        self.assertAlmostEqual(metrics["lower_pwm_clipped_fraction"], 0.4)
        self.assertEqual(metrics["upper_pwm_clipped_fraction"], 0.0)
        self.assertAlmostEqual(metrics["estimate_bias_lpm"], 0.4)
        self.assertAlmostEqual(metrics["actual_tracking_mae_lpm"], 0.5)
        with self.assertRaisesRegex(ValueError, "does not cover"):
            sampled_control_metrics(trace, 0.2, 1.1)

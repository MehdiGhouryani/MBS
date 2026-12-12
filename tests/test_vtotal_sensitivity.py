import json
import unittest
from pathlib import Path

from mbs.scenarios import scenario_protocol
from mbs.target_baselines import load_target_table3_baseline
from mbs.vtotal_sensitivity import static_vtotal_allocation_screen

ROOT = Path(__file__).resolve().parents[1]


class VTotalAllocationSensitivityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        candidates = json.loads(
            (ROOT / "config/transition_initial_state_candidates_v1_0_21.json").read_text()
        )
        cls.volumes = candidates["scenarios"]["hf_rest_pretransition_proxy"]["compartment_volumes_ml"]
        cls.plant = load_target_table3_baseline("heart_failure").plant
        cls.start = scenario_protocol(60.0, "hf_rest")
        cls.end = scenario_protocol(70.0, "hf_rest")
        cls.result = static_vtotal_allocation_screen(
            cls.plant,
            cls.volumes,
            cls.end["V_total_ml"],
            cls.start["period_s"],
        )

    def test_all_hypothetical_profiles_preserve_target_total_and_positive_volumes(self):
        self.assertAlmostEqual(self.result["initial_total_volume_ml"], 5800.0, places=5)
        self.assertAlmostEqual(self.result["target_total_volume_ml"], 2900.0, places=8)
        self.assertEqual(
            set(self.result["profiles"]),
            {"proportional_all_storage", "venous_only_stress_test", "vascular_only_stress_test"},
        )
        for profile in self.result["profiles"].values():
            self.assertGreater(profile["minimum_compartment_volume_ml"], 0.0)
            self.assertAlmostEqual(profile["post_total_volume_ml"], 2900.0, places=7)
            self.assertAlmostEqual(profile["extended_volume_accounting_error_ml"], 0.0, places=7)
            self.assertAlmostEqual(sum(profile["allocation_weights"].values()), 1.0, places=12)

    def test_static_screen_exposes_pressure_sensitivity_not_a_validated_transition(self):
        self.assertFalse(self.result["physiological_validation"])
        self.assertFalse(self.result["target_mapping_claim"])
        for profile in self.result["profiles"].values():
            self.assertEqual(profile["status"], "NEGATIVE_PRESSURE_IN_STATIC_SCREEN")
            self.assertTrue(profile["negative_pressure_nodes"])

    def test_screen_does_not_mutate_the_candidate_volumes(self):
        before = dict(self.volumes)
        static_vtotal_allocation_screen(
            self.plant, self.volumes, self.end["V_total_ml"], self.start["period_s"]
        )
        self.assertEqual(self.volumes, before)

    def test_invalid_storage_mapping_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "exactly the ten storage nodes"):
            static_vtotal_allocation_screen(
                self.plant, {"P_lv": 100.0}, 2900.0, 0.8
            )


if __name__ == "__main__":
    unittest.main()

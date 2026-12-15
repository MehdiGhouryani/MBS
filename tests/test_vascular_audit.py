import unittest

from mbs.scenarios import scenario_parameter_provider
from mbs.target_baselines import load_target_table3_baseline
from mbs.vascular_audit import ApproximateVolumePlant, systemic_pressure_terms


class VascularAuditTests(unittest.TestCase):
    def test_pressure_terms_reconstruct_aortic_pressure(self):
        terms = systemic_pressure_terms({"P_ao": 80, "P_sa": 70, "P_sc": 15, "P_sv": 8, "P_vc": 9})
        self.assertEqual(sum(terms.values()), 80)
        self.assertEqual(terms["venous_to_caval_drop_mmHg"], -1)

    def test_arterial_elastance_scales_pressures_without_changing_stored_volume(self):
        baseline = load_target_table3_baseline("heart_failure")
        plant = ApproximateVolumePlant(baseline, 0.85)
        volumes = dict(zip(plant.storage_nodes, (450, 210, 105, 200, 200, 105, 320, 380, 3450, 380)))
        original = dict(volumes)
        scenario = scenario_parameter_provider("hf_rest")(80.0)
        standard = plant.pressure_state(volumes, 80.0, scenario)
        altered = plant.pressure_state(volumes, 80.0, {
            **scenario, "experimental_arterial_elastance_factor": 1.5,
        })
        for node in ("P_ao", "P_sa"):
            self.assertAlmostEqual(altered[node], standard[node] * 1.5)
        self.assertEqual(altered["P_vc"], standard["P_vc"])
        self.assertEqual(volumes, original)

    def test_end_expiration_shifts_only_thoracic_pressures(self):
        baseline = load_target_table3_baseline("hf")
        plant = ApproximateVolumePlant(baseline, 0.85, thoracic_mmHg=-4.0)
        volumes = dict(zip(plant.storage_nodes, (450, 210, 105, 200, 200, 105, 320, 380, 3450, 380)))
        scenario = scenario_parameter_provider("hf_exercise")(80.0)
        original = baseline.plant.pressure_state(volumes, 80.0, scenario)
        shifted = plant.pressure_state(volumes, 80.0, scenario)
        for node in ("P_sa", "P_sc", "P_sv"):
            self.assertEqual(shifted[node], original[node])
        for node in ("P_ao", "P_vc", "P_la", "P_lv", "P_ra", "P_rv", "P_pa", "P_pc", "P_pu"):
            self.assertAlmostEqual(shifted[node], original[node] - 4.0)
        self.assertAlmostEqual(shifted["P_ao"] - shifted["P_lv"], original["P_ao"] - original["P_lv"])

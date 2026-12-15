from pathlib import Path
import unittest

from mbs.bench_head import fit_bench_head


class BenchHeadTests(unittest.TestCase):
    def test_device_fit_generalizes_to_whole_held_out_speed_curves(self):
        path = Path(__file__).resolve().parents[1] / "paper/evidence/ventrassist_mock_loop_head.csv"
        baseline = {"e_mm_hg": 10.0, "f_mm_hg_per_lpm3": -0.001, "g_mm_hg_per_rad_s2": 0.0008}
        report = fit_bench_head(path, baseline)
        self.assertEqual(report["partition_metrics"]["holdout"]["rpm"], [2200, 2800])
        self.assertEqual(report["partition_metrics"]["fit"]["points"], 27)
        self.assertLess(report["partition_metrics"]["holdout"]["fit_mae_mmHg"], 3.0)
        self.assertGreater(report["partition_metrics"]["holdout"]["baseline_mae_mmHg"], 40.0)

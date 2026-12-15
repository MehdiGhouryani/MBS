import unittest

import pandas as pd

from mbs.paper_comparison import cycle_statistics, raster_window_errors


class PaperSimulationComparisonTests(unittest.TestCase):
    def test_cycle_integrates_interpolated_boundaries_and_uneven_samples(self):
        trace = pd.DataFrame({"time_s": [0.0, 0.25, 0.75, 2.0], "pressure": [0.0, 0.5, 1.5, 4.0]})
        stats = cycle_statistics(trace, "pressure", 0.1, 1.1)
        self.assertAlmostEqual(stats["cycle_mean"], 1.2)
        self.assertAlmostEqual(stats["cycle_min"], 0.2)
        self.assertAlmostEqual(stats["cycle_max"], 2.2)

    def test_cycle_rejects_a_trace_without_the_end_of_the_window(self):
        trace = pd.DataFrame({"time_s": [0.0, 0.5], "pressure": [0.0, 1.0]})
        with self.assertRaisesRegex(ValueError, "missing samples"):
            cycle_statistics(trace, "pressure", 0.0, 1.0)

    def test_fit_and_holdout_scores_do_not_use_the_gap(self):
        rows = [
            {"signal": "speed_rpm", "start_s": start, "end_s": end,
             "model_mean_minus_raster_center": error}
            for start, end, error in [(42, 44, -3), (68, 70, 5), (70, 72, 100), (72, 74, -2)]
        ]
        result = raster_window_errors(rows)
        self.assertEqual(result["fit"]["speed_rpm"], {"mae": 4.0, "windows": 2})
        self.assertEqual(result["holdout"]["speed_rpm"], {"mae": 2.0, "windows": 1})


if __name__ == "__main__":
    unittest.main()

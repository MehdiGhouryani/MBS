import unittest

import pandas as pd

from scripts.run_paper_simulation import cycle_statistics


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


if __name__ == "__main__":
    unittest.main()

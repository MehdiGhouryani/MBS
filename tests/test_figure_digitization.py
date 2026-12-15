import unittest

import numpy as np

from mbs.figure_digitization import (
    AxisCalibration, DigitizationError, digitize_trace,
)


class FigureDigitizationTests(unittest.TestCase):
    def test_linear_axis_uses_multi_tick_least_squares_calibration(self):
        axis = AxisCalibration.from_ticks([10, 110, 210], [0, 5, 10])
        self.assertAlmostEqual(axis.pixel_to_value(60), 2.5)
        self.assertAlmostEqual(axis.pixel_uncertainty_to_value(60, 0.5), 0.025)
        self.assertEqual(axis.tick_count, 3)

    def test_inverted_vertical_pixel_axis_maps_correctly(self):
        axis = AxisCalibration.from_ticks([20, 120, 220], [100, 50, 0])
        self.assertAlmostEqual(axis.pixel_to_value(70), 75.0)
        self.assertLess(axis.slope, 0.0)

    def test_log_axis_maps_and_propagates_uncertainty(self):
        axis = AxisCalibration.from_ticks([0, 100, 200], [1, 10, 100], scale="log")
        value = axis.pixel_to_value(50)
        sigma = axis.pixel_uncertainty_to_value(50, 1.0)
        self.assertAlmostEqual(value, np.sqrt(10.0), places=8)
        self.assertAlmostEqual(sigma, value * np.log(10.0) / 100.0, places=8)

    def test_digitize_trace_returns_coordinates_and_pixel_uncertainty(self):
        x_axis = AxisCalibration.from_ticks([0, 100], [0, 10])
        y_axis = AxisCalibration.from_ticks([100, 0], [0, 20])
        trace = digitize_trace([(0, 100), (50, 50), (100, 0)], x_axis, y_axis, (1.0, 2.0))
        np.testing.assert_allclose(trace.x, [0, 5, 10], atol=1e-12)
        np.testing.assert_allclose(trace.y, [0, 10, 20], atol=1e-12)
        self.assertEqual(trace.sigma_x.shape, trace.x.shape)
        self.assertEqual(trace.sigma_y.shape, trace.y.shape)
        np.testing.assert_allclose(trace.sigma_x, [0.1, 0.1, 0.1], atol=1e-12)
        np.testing.assert_allclose(trace.sigma_y, [0.4, 0.4, 0.4], atol=1e-12)

    def test_invalid_log_ticks_and_negative_uncertainty_are_rejected(self):
        with self.assertRaises(DigitizationError):
            AxisCalibration.from_ticks([0, 100], [0, 10], scale="log")
        axis = AxisCalibration.from_ticks([0, 100], [0, 10])
        with self.assertRaises(DigitizationError):
            axis.pixel_uncertainty_to_value(50, -0.1)


if __name__ == "__main__":
    unittest.main()

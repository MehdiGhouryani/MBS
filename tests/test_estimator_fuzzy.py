"""Algorithmic tests; synthetic parameters are not paper-identification data."""
import unittest
from pathlib import Path
import numpy as np

from mbs.estimator import (
    ARXStructure, RecursiveARX, TwoStageARXFlowEstimator, BlockAverager,
    FixedGainStateEstimator, DiscreteKalmanFilter, steady_state_kalman_gain,
    TimeVaryingFixedGainStateEstimator, two_stage_arx_state_space_matrices,
    EstimatorDomainError,
)
from mbs.fuzzy import (
    LINGUISTIC_LABELS, TARGET_RULE_TABLE, TriangleMembership,
    MamdaniFIS, FuzzyDomainError, incremental_pi_output,
    TrapezoidMembership, load_fis_vertex_config, FuzzyPIController,
)


class ARXTests(unittest.TestCase):
    def test_arx_prediction_uses_delayed_input_and_output_history(self):
        model = RecursiveARX(
            ARXStructure(na=1, nb=1, nk=1),
            coefficients=[0.5, 0.2],
            initial_output_history=[4.0],
            initial_input_history=[3.0],
            initial_covariance=[[1.0, 0.0], [0.0, 1.0]],
            forgetting_factor=1.0,
        )
        self.assertAlmostEqual(model.step(9.0), 2.6)

    def test_rls_identifies_synthetic_arx(self):
        rng = np.random.default_rng(41)
        u = rng.normal(size=1200)
        y = np.zeros_like(u)
        for k in range(1, len(u)):
            y[k] = 0.55 * y[k - 1] + 0.25 * u[k - 1]
        model = RecursiveARX(
            ARXStructure(na=1, nb=1, nk=1),
            coefficients=[0.0, 0.0],
            initial_output_history=[0.0],
            initial_input_history=[0.0],
            initial_covariance=np.eye(2) * 1000.0,
            forgetting_factor=1.0,
        )
        for k in range(len(u)):
            model.step(float(u[k]), float(y[k]))
        self.assertAlmostEqual(model.theta[0], 0.55, places=3)
        self.assertAlmostEqual(model.theta[1], 0.25, places=3)

    def test_two_stage_cascade(self):
        def arx(coef, input_history):
            return RecursiveARX(
                ARXStructure(na=0, nb=1, nk=1),
                coefficients=[coef],
                initial_output_history=[],
                initial_input_history=input_history,
                initial_covariance=[[1.0]],
                forgetting_factor=1.0,
            )
        estimator = TwoStageARXFlowEstimator(arx(0.5, [0.0]), arx(2.0, [0.0]))
        first = estimator.step(2.0)
        second = estimator.step(4.0)
        third = estimator.step(6.0)
        self.assertEqual(first, (0.0, 0.0))
        self.assertEqual(second, (1.0, 0.0))
        self.assertEqual(third, (2.0, 2.0))

    def test_two_stage_training_uses_observed_intermediate_signal(self):
        stage1 = RecursiveARX(
            ARXStructure(na=0, nb=1, nk=1), [0.0], [], [0.0], [[1.0]], 1.0
        )
        stage2 = RecursiveARX(
            ARXStructure(na=0, nb=1, nk=1), [2.0], [], [0.0], [[1.0]], 1.0
        )
        estimator = TwoStageARXFlowEstimator(stage1, stage2)
        _, flow_hat = estimator.step(5.0, observed_speed_pulsatility=3.0)
        self.assertAlmostEqual(flow_hat, 0.0)
        _, flow_hat = estimator.step(6.0)
        self.assertAlmostEqual(flow_hat, 6.0)

    def test_fixed_gain_observer_equation(self):
        observer = FixedGainStateEstimator(
            A=[[1.0]], B=[[1.0]], C=[[1.0]], Kf=[[0.5]], initial_state=[0.0]
        )
        x, yhat = observer.step([2.0], [4.0])
        self.assertAlmostEqual(x[0], 4.0)
        self.assertAlmostEqual(yhat[0], 4.0)

    def test_2009_pulsatile_flow_arx_stable_and_unity_dc_gain(self):
        # Published 2009 predecessor coefficients; not the target 2022 estimator.
        theta = [1.98, -1.24, 0.24, 0.27, -0.25]
        model = RecursiveARX(
            ARXStructure(na=3, nb=2, nk=1),
            coefficients=theta,
            initial_output_history=[0.0, 0.0, 0.0],
            initial_input_history=[0.0, 0.0],
            initial_covariance=np.eye(5),
            forgetting_factor=1.0,
        )
        for _ in range(500):
            estimate = model.step(1.0)
        poles = np.roots([1.0, -theta[0], -theta[1], -theta[2]])
        self.assertTrue(np.all(np.abs(poles) < 1.0))
        self.assertAlmostEqual(estimate, 1.0, places=8)

    def test_discrete_kalman_filter_scalar_update(self):
        estimator = DiscreteKalmanFilter(
            A=[[1.0]], B=[[1.0]], C=[[1.0]],
            Q=[[0.1]], R=[[0.2]],
            initial_state=[0.0], initial_covariance=[[1.0]],
        )
        x, yhat = estimator.step([1.0], [1.2])
        self.assertAlmostEqual(x[0], 1.1692307692, places=8)
        self.assertAlmostEqual(yhat[0], x[0], places=10)
        self.assertAlmostEqual(estimator.P[0, 0], 0.1692307692, places=8)
        self.assertGreater(estimator.last_gain[0, 0], 0.0)

    def test_block_averager_reproduces_ten_second_windows_at_50_hz(self):
        averager = BlockAverager(sample_period_s=0.02, window_duration_s=10.0)
        self.assertEqual(averager.window_samples, 500)
        for value in range(499):
            self.assertIsNone(averager.push(float(value)))
        self.assertEqual(averager.pending_samples, 499)
        self.assertAlmostEqual(averager.push(499.0), 249.5)
        self.assertEqual(averager.pending_samples, 0)

    def test_block_averager_emits_consecutive_nonoverlapping_means(self):
        averager = BlockAverager(sample_period_s=0.5, window_duration_s=1.0)
        self.assertIsNone(averager.push(2.0))
        self.assertAlmostEqual(averager.push(4.0), 3.0)
        self.assertIsNone(averager.push(6.0))
        self.assertAlmostEqual(averager.push(8.0), 7.0)

    def test_block_averager_rejects_incommensurate_timing_and_nonfinite_samples(self):
        with self.assertRaises(EstimatorDomainError):
            BlockAverager(sample_period_s=0.03, window_duration_s=0.1)
        averager = BlockAverager(sample_period_s=1.0, window_duration_s=1.0)
        with self.assertRaises(EstimatorDomainError):
            averager.push(float("nan"))

    def test_two_stage_arx_live_coefficients_map_to_state_space(self):
        first = RecursiveARX(
            ARXStructure(1, 1, 1), [-0.2, 0.5], [0.0], [0.0],
            np.eye(2), 0.99,
        )
        second = RecursiveARX(
            ARXStructure(1, 1, 1), [-0.3, 0.4], [0.0], [0.0],
            np.eye(2), 0.99,
        )
        estimator = TwoStageARXFlowEstimator(first, second)
        A, B, C = estimator.state_space_matrices()
        np.testing.assert_allclose(A, [[-0.2, 0.0], [0.4, -0.3]])
        np.testing.assert_allclose(B, [[0.5], [0.0]])
        np.testing.assert_allclose(C, [[0.0, 1.0]])

    def test_two_stage_state_space_mapping_rejects_non_source_orders(self):
        first = RecursiveARX(
            ARXStructure(2, 1, 1), [0.1, 0.2, 0.3], [0.0, 0.0], [0.0],
            np.eye(3), 0.99,
        )
        second = RecursiveARX(
            ARXStructure(1, 1, 1), [-0.3, 0.4], [0.0], [0.0],
            np.eye(2), 0.99,
        )
        estimator = TwoStageARXFlowEstimator(first, second)
        with self.assertRaises(EstimatorDomainError):
            estimator.state_space_matrices()

    def test_2014_two_stage_arx_state_space_structure(self):
        A, B, C = two_stage_arx_state_space_matrices(0.2, 0.5, 0.3, 0.4)
        np.testing.assert_allclose(A, [[-0.2, 0.0], [0.4, -0.3]])
        np.testing.assert_allclose(B, [[0.5], [0.0]])
        np.testing.assert_allclose(C, [[0.0, 1.0]])

    def test_time_varying_fixed_gain_observer_updates_state(self):
        observer = TimeVaryingFixedGainStateEstimator([0.0, 0.0])
        A = [[1.0, 0.0], [0.0, 1.0]]
        B = [[1.0], [0.0]]
        C = [[0.0, 1.0]]
        Kf = [[0.5], [0.25]]
        state, output = observer.step(A, B, C, Kf, [2.0], [1.0])
        np.testing.assert_allclose(state, [2.5, 0.25])
        np.testing.assert_allclose(output, [0.25])
        np.testing.assert_allclose(observer.last_innovation, [1.0])

    def test_time_varying_observer_accepts_new_matrices_and_rejects_bad_shapes(self):
        observer = TimeVaryingFixedGainStateEstimator([1.0])
        observer.step([[1.0]], [[0.0]], [[1.0]], [[0.0]], [0.0], [1.0])
        state, _ = observer.step([[0.5]], [[1.0]], [[1.0]], [[0.0]], [2.0], [0.0])
        self.assertAlmostEqual(state[0], 2.5)
        with self.assertRaises(EstimatorDomainError):
            observer.step([[1.0, 0.0]], [[1.0]], [[1.0]], [[0.0]], [0.0], [0.0])

    def test_steady_state_kalman_gain_for_scalar_model(self):
        gain, p_pred, p_post = steady_state_kalman_gain(
            A=[[1.0]], C=[[1.0]], Q=[[0.1]], R=[[0.2]],
        )
        self.assertAlmostEqual(gain[0, 0], 0.5, places=8)
        self.assertAlmostEqual(p_pred[0, 0], 0.2, places=8)
        self.assertAlmostEqual(p_post[0, 0], 0.1, places=8)

    def test_discrete_kalman_filter_rejects_non_positive_measurement_noise(self):
        with self.assertRaises(EstimatorDomainError):
            DiscreteKalmanFilter(
                A=[[1.0]], B=[[1.0]], C=[[1.0]],
                Q=[[0.0]], R=[[0.0]],
                initial_state=[0.0], initial_covariance=[[1.0]],
            )

    def test_bad_arx_dimensions_rejected(self):
        with self.assertRaises(EstimatorDomainError):
            RecursiveARX(
                ARXStructure(na=1, nb=1, nk=1), [0.0], [0.0], [0.0],
                [[1.0]], 1.0
            )


class FuzzyTests(unittest.TestCase):
    @staticmethod
    def make_sets(low, high):
        step = (high - low) / 6.0
        centers = [low + i * step for i in range(7)]
        sets = {}
        for i, label in enumerate(LINGUISTIC_LABELS):
            left = centers[max(0, i - 1)]
            peak = centers[i]
            right = centers[min(6, i + 1)]
            sets[label] = TriangleMembership(left, peak, right)
        return sets

    def test_target_rule_table_is_seven_by_seven(self):
        self.assertEqual(len(TARGET_RULE_TABLE), 7)
        self.assertTrue(all(len(row) == 7 for row in TARGET_RULE_TABLE))
        self.assertEqual(TARGET_RULE_TABLE[3][3], "Z")

    def test_mamdani_inference_returns_finite_value(self):
        fis = MamdaniFIS(
            self.make_sets(-10.0, 10.0),
            self.make_sets(-0.05, 0.05),
            self.make_sets(-1.0, 1.0),
            np.linspace(-1.0, 1.0, 1001),
        )
        out = fis.infer(0.0, 0.0)
        self.assertTrue(np.isfinite(out))
        self.assertGreaterEqual(out, -1.0)
        self.assertLessEqual(out, 1.0)

    def test_figure3_visual_approximation_loads_and_is_symmetric_at_zero(self):
        cfg = Path(__file__).resolve().parents[1] / "config/figure3_membership_visual_approximation.json"
        fis, metadata = load_fis_vertex_config(cfg)
        self.assertEqual(metadata["source"]["status"], "PROVISIONAL_VISUAL_DIGITIZATION_WITH_ESTIMATED_UNCERTAINTY")
        self.assertAlmostEqual(fis.infer(0.0, 0.0), 0.0, places=3)
        self.assertAlmostEqual(fis.error_sets["Z"].value(0.0), 1.0)
        self.assertAlmostEqual(fis.error_sets["Z"].value(0.75), 0.0)
        self.assertAlmostEqual(fis.output_sets["Z"].value(0.35), 0.0)
        self.assertEqual(metadata["digitization_uncertainty"]["input_error_abs"], 0.1)

    def test_trapezoid_membership_plateau_and_slopes(self):
        mf = TrapezoidMembership(-2.0, -1.0, 1.0, 2.0)
        self.assertAlmostEqual(mf.value(-1.0), 1.0)
        self.assertAlmostEqual(mf.value(0.0), 1.0)
        self.assertAlmostEqual(mf.value(1.5), 0.5)
        self.assertAlmostEqual(mf.value(3.0), 0.0)

    def test_fuzzy_pi_uses_figure2_gain_scaling_and_pwm_accumulation(self):
        cfg = Path(__file__).resolve().parents[1] / "config/figure3_membership_visual_approximation.json"
        fis, _ = load_fis_vertex_config(cfg)
        controller = FuzzyPIController(
            fis, kp=0.66, ki=2.20, initial_pwm_command=0.4, initial_error_lpm=0.0
        )
        zero = controller.step(4.0, 4.0)
        self.assertAlmostEqual(zero.scaled_error, 0.0)
        self.assertAlmostEqual(zero.scaled_delta_error, 0.0)
        self.assertAlmostEqual(zero.delta_pwm, 0.0, places=3)
        positive = controller.step(4.02, 4.0)
        self.assertAlmostEqual(positive.scaled_error, 0.044)
        self.assertAlmostEqual(positive.scaled_delta_error, 0.0132)
        self.assertGreater(positive.delta_pwm, 0.0)
        self.assertAlmostEqual(positive.pwm_command, 0.4 + positive.delta_pwm)

    def test_fuzzy_pi_can_clip_scaled_inputs_to_membership_universe(self):
        cfg = Path(__file__).resolve().parents[1] / "config/figure3_membership_visual_approximation.json"
        fis, _ = load_fis_vertex_config(cfg)
        controller = FuzzyPIController(
            fis, kp=0.66, ki=2.20, initial_pwm_command=0.4,
            initial_error_lpm=0.0, clip_fis_inputs=True,
        )
        output = controller.step(reference_flow_lpm=0.0, estimated_flow_lpm=10.0)
        self.assertAlmostEqual(output.scaled_error, -8.3)
        self.assertAlmostEqual(output.scaled_delta_error, -0.035)

    def test_incremental_pi_equation(self):
        self.assertAlmostEqual(incremental_pi_output(0.5, 0.1, 0.66, 2.20), 1.166)

    def test_no_membership_coverage_is_reported(self):
        sets = {label: TriangleMembership(10.0, 11.0, 12.0) for label in LINGUISTIC_LABELS}
        fis = MamdaniFIS(sets, sets, sets, np.linspace(10.0, 12.0, 11))
        with self.assertRaises(FuzzyDomainError):
            fis.infer(-100.0, -100.0)


if __name__ == "__main__":
    unittest.main()

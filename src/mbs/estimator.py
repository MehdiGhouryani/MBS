"""Generic ARX/RLS, Kalman and fixed-gain state-estimator components.

The target paper specifies the estimator structure but does not publish its
ARX coefficients or A/B/C/Kf matrices. This module therefore requires all
model coefficients and initialization data explicitly. Synthetic values in
tests are for algorithm verification only, not article reproduction.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence

import numpy as np
from scipy.linalg import solve_discrete_are


class BlockAverager:
    """Non-overlapping block mean with explicit sample/window timing.

    The 2014 estimator thesis describes 10-second signal averages. This helper
    is for identification/preprocessing; it is not automatically inserted into
    the real-time controller because the thesis does not fully resolve the
    online sample interval.
    """

    def __init__(self, sample_period_s: float, window_duration_s: float) -> None:
        sample_period = float(sample_period_s)
        window_duration = float(window_duration_s)
        if not math.isfinite(sample_period) or sample_period <= 0.0:
            raise EstimatorDomainError("sample_period_s must be finite and positive")
        if not math.isfinite(window_duration) or window_duration <= 0.0:
            raise EstimatorDomainError("window_duration_s must be finite and positive")
        samples_float = window_duration / sample_period
        samples = int(round(samples_float))
        if samples < 1 or not math.isclose(
            samples * sample_period, window_duration, rel_tol=1e-9, abs_tol=1e-9
        ):
            raise EstimatorDomainError(
                "window_duration_s must be an integer multiple of sample_period_s"
            )
        self.sample_period_s = sample_period
        self.window_duration_s = window_duration
        self.window_samples = samples
        self._sum = 0.0
        self._count = 0

    @property
    def pending_samples(self) -> int:
        return self._count

    def reset(self) -> None:
        self._sum = 0.0
        self._count = 0

    def push(self, value: float) -> float | None:
        sample = float(value)
        if not math.isfinite(sample):
            raise EstimatorDomainError("block average samples must be finite")
        self._sum += sample
        self._count += 1
        if self._count < self.window_samples:
            return None
        average = self._sum / self.window_samples
        self.reset()
        return average


class EstimatorDomainError(ValueError):
    """Raised for inconsistent estimator dimensions or non-finite data."""


def _vector(name: str, values: Sequence[float], size: int | None = None) -> np.ndarray:
    out = np.asarray(values, dtype=float).reshape(-1)
    if size is not None and out.size != size:
        raise EstimatorDomainError(f"{name} must have length {size}, got {out.size}")
    if not np.all(np.isfinite(out)):
        raise EstimatorDomainError(f"{name} must contain only finite values")
    return out


@dataclass(frozen=True)
class ARXStructure:
    """ARX orders and delay: y[k] = a*y-history + b*u-history.

    Regressor order is [y[k-1] ... y[k-na], u[k-nk] ...].
    """
    na: int
    nb: int
    nk: int

    def __post_init__(self) -> None:
        if self.na < 0 or self.nb < 1 or self.nk < 1:
            raise EstimatorDomainError("require na>=0, nb>=1, nk>=1")

    @property
    def parameter_count(self) -> int:
        return self.na + self.nb

    @property
    def input_history_length(self) -> int:
        return self.nk + self.nb - 1


class RecursiveARX:
    """Single-input/single-output ARX predictor with optional RLS updates."""

    def __init__(
        self,
        structure: ARXStructure,
        coefficients: Sequence[float],
        initial_output_history: Sequence[float],
        initial_input_history: Sequence[float],
        initial_covariance: Sequence[Sequence[float]],
        forgetting_factor: float,
    ) -> None:
        self.structure = structure
        n = structure.parameter_count
        self.theta = _vector("coefficients", coefficients, n)
        self.y_history = list(_vector("initial_output_history", initial_output_history, structure.na))
        self.u_history = list(_vector("initial_input_history", initial_input_history, structure.input_history_length))
        self.P = np.asarray(initial_covariance, dtype=float)
        if self.P.shape != (n, n) or not np.all(np.isfinite(self.P)):
            raise EstimatorDomainError(f"initial_covariance must be finite with shape {(n, n)}")
        if not np.allclose(self.P, self.P.T, atol=1e-12):
            raise EstimatorDomainError("initial_covariance must be symmetric")
        if np.min(np.linalg.eigvalsh(self.P)) <= 0:
            raise EstimatorDomainError("initial_covariance must be positive definite")
        lam = float(forgetting_factor)
        if not np.isfinite(lam) or not 0.0 < lam <= 1.0:
            raise EstimatorDomainError("forgetting_factor must be in (0, 1]")
        self.forgetting_factor = lam

    def regressor(self) -> np.ndarray:
        """Build phi[k] using the explicitly maintained past samples."""
        y_part = self.y_history[: self.structure.na]
        u_start = self.structure.nk - 1
        u_part = self.u_history[u_start : u_start + self.structure.nb]
        return np.asarray(y_part + u_part, dtype=float)

    def step(self, current_input: float, observed_output: float | None = None) -> float:
        """Predict one output and optionally update RLS from an observed target.

        observed_output is intended for identified training/adaptation runs.
        Leave it unset during sensorless inference.
        """
        u_now = float(current_input)
        if not np.isfinite(u_now):
            raise EstimatorDomainError("current_input must be finite")
        phi = self.regressor()
        prediction = float(self.theta @ phi)
        if observed_output is None:
            y_for_history = prediction
        else:
            y_obs = float(observed_output)
            if not np.isfinite(y_obs):
                raise EstimatorDomainError("observed_output must be finite")
            lam = self.forgetting_factor
            p_phi = self.P @ phi
            denom = lam + float(phi @ p_phi)
            if not np.isfinite(denom) or denom <= 0.0:
                raise EstimatorDomainError("invalid RLS normalization")
            gain = p_phi / denom
            self.theta = self.theta + gain * (y_obs - prediction)
            self.P = (self.P - np.outer(gain, phi) @ self.P) / lam
            self.P = 0.5 * (self.P + self.P.T)
            y_for_history = y_obs
        if self.structure.na:
            self.y_history = [y_for_history] + self.y_history[:-1]
        self.u_history = [u_now] + self.u_history[:-1]
        return prediction


class TwoStageARXFlowEstimator:
    """Cascade PWM -> rotor-speed pulsatility -> pump-flow estimate.

    This is an architectural realization of the two-ARX description and
    related-paper cross-reference. Target-paper numerical coefficients are
    not published, so both stage models must be supplied by the caller.
    """

    def __init__(self, pwm_to_speed_pulsatility: RecursiveARX, pulsatility_to_flow: RecursiveARX) -> None:
        self.stage1 = pwm_to_speed_pulsatility
        self.stage2 = pulsatility_to_flow

    def state_space_matrices(self):
        """Map current first-order ARX coefficients to the source A/B/C form.

        RecursiveARX stores output coefficients with the direct regression
        sign. The source equations use q1(k+1)+a*q1(k)=b*u(k) and
        q2(k+1)+c*q2(k)=d*q1(k), hence a=-theta1[0], c=-theta2[0].
        """
        for name, model in (("stage1", self.stage1), ("stage2", self.stage2)):
            structure = model.structure
            if (structure.na, structure.nb, structure.nk) != (1, 1, 1):
                raise EstimatorDomainError(
                    f"{name} must use the source first-order ARX structure na=nb=nk=1"
                )
            if model.theta.size != 2:
                raise EstimatorDomainError(f"{name} must have exactly two ARX coefficients")
        theta1 = self.stage1.theta
        theta2 = self.stage2.theta
        return two_stage_arx_state_space_matrices(
            a=-float(theta1[0]),
            b=float(theta1[1]),
            c=-float(theta2[0]),
            d=float(theta2[1]),
        )

    def step(
        self,
        pwm: float,
        observed_speed_pulsatility: float | None = None,
        observed_pump_flow_lpm: float | None = None,
    ) -> tuple[float, float]:
        speed_pulsatility_hat = self.stage1.step(pwm, observed_speed_pulsatility)
        # During offline identification, fit stage 2 using measured intermediate
        # data. During sensorless inference, cascade the stage-1 prediction.
        stage2_input = (
            speed_pulsatility_hat
            if observed_speed_pulsatility is None
            else float(observed_speed_pulsatility)
        )
        flow_hat = self.stage2.step(stage2_input, observed_pump_flow_lpm)
        return speed_pulsatility_hat, flow_hat


def steady_state_kalman_gain(A, C, Q, R):
    """Return (Kf, predicted covariance, posterior covariance) for a fixed-gain observer.

    All matrices are explicit inputs. The target paper does not publish Q/R.
    """
    A_m = np.asarray(A, dtype=float)
    C_m = np.asarray(C, dtype=float)
    Q_m = np.asarray(Q, dtype=float)
    R_m = np.asarray(R, dtype=float)
    if A_m.ndim != 2 or A_m.shape[0] != A_m.shape[1]:
        raise EstimatorDomainError("A must be square")
    n = A_m.shape[0]
    if C_m.ndim != 2 or C_m.shape[1] != n:
        raise EstimatorDomainError("C must have shape (n_output, n_state)")
    if Q_m.shape != (n, n):
        raise EstimatorDomainError("Q must have shape (n_state, n_state)")
    if R_m.shape != (C_m.shape[0], C_m.shape[0]):
        raise EstimatorDomainError("R must have shape (n_output, n_output)")
    if not all(np.all(np.isfinite(m)) for m in (A_m, C_m, Q_m, R_m)):
        raise EstimatorDomainError("Kalman matrices must be finite")
    if not np.allclose(Q_m, Q_m.T, atol=1e-12) or np.min(np.linalg.eigvalsh(Q_m)) < -1e-10:
        raise EstimatorDomainError("Q must be symmetric positive semidefinite")
    if not np.allclose(R_m, R_m.T, atol=1e-12) or np.min(np.linalg.eigvalsh(R_m)) <= 0.0:
        raise EstimatorDomainError("R must be symmetric positive definite")
    try:
        p_pred = solve_discrete_are(A_m.T, C_m.T, Q_m, R_m)
        innovation_cov = C_m @ p_pred @ C_m.T + R_m
        gain = np.linalg.solve(innovation_cov, C_m @ p_pred).T
    except Exception as exc:
        raise EstimatorDomainError(f"steady-state Kalman solution failed: {exc}") from exc
    identity_minus_kc = np.eye(n) - gain @ C_m
    p_post = identity_minus_kc @ p_pred
    p_post = 0.5 * (p_post + p_post.T)
    return gain, p_pred, p_post


class DiscreteKalmanFilter:
    """Linear discrete Kalman filter with explicit model/noise covariances.

    Q, R, A, B, C and P0 are required inputs; the target paper does not publish
    enough numerical data to infer them.
    """

    def __init__(
        self, A, B, C, Q, R, initial_state, initial_covariance
    ) -> None:
        self.A = np.asarray(A, dtype=float)
        self.B = np.asarray(B, dtype=float)
        self.C = np.asarray(C, dtype=float)
        self.Q = np.asarray(Q, dtype=float)
        self.R = np.asarray(R, dtype=float)
        self.x = _vector("initial_state", initial_state)
        n = self.x.size
        if self.A.shape != (n, n):
            raise EstimatorDomainError("A must have shape (n_state, n_state)")
        if self.B.ndim != 2 or self.B.shape[0] != n:
            raise EstimatorDomainError("B must have shape (n_state, n_input)")
        if self.C.ndim != 2 or self.C.shape[1] != n:
            raise EstimatorDomainError("C must have shape (n_output, n_state)")
        if self.Q.shape != (n, n):
            raise EstimatorDomainError("Q must have shape (n_state, n_state)")
        if self.R.shape != (self.C.shape[0], self.C.shape[0]):
            raise EstimatorDomainError("R must have shape (n_output, n_output)")
        self.P = np.asarray(initial_covariance, dtype=float)
        if self.P.shape != (n, n):
            raise EstimatorDomainError("initial_covariance must have shape (n_state, n_state)")
        matrices = (self.A, self.B, self.C, self.Q, self.R, self.P)
        if not all(np.all(np.isfinite(m)) for m in matrices):
            raise EstimatorDomainError("all Kalman matrices must be finite")
        for name, matrix in (("Q", self.Q), ("R", self.R), ("P0", self.P)):
            if not np.allclose(matrix, matrix.T, atol=1e-12):
                raise EstimatorDomainError(f"{name} must be symmetric")
            eigenvalues = np.linalg.eigvalsh(matrix)
            if name == "R":
                if np.min(eigenvalues) <= 0.0:
                    raise EstimatorDomainError("R must be positive definite")
            elif np.min(eigenvalues) < -1e-10:
                raise EstimatorDomainError(f"{name} must be positive semidefinite")
        self.last_gain = np.zeros((n, self.C.shape[0]), dtype=float)

    def step(self, control_input, measured_output):
        """Predict and update state/covariance for one discrete sample."""
        u = _vector("control_input", control_input, self.B.shape[1])
        y = _vector("measured_output", measured_output, self.C.shape[0])
        x_pred = self.A @ self.x + self.B @ u
        p_pred = self.A @ self.P @ self.A.T + self.Q
        innovation_cov = self.C @ p_pred @ self.C.T + self.R
        try:
            gain = np.linalg.solve(innovation_cov, self.C @ p_pred).T
        except np.linalg.LinAlgError as exc:
            raise EstimatorDomainError("innovation covariance is singular") from exc
        innovation = y - self.C @ x_pred
        self.x = x_pred + gain @ innovation
        identity_minus_kc = np.eye(self.x.size) - gain @ self.C
        self.P = (
            identity_minus_kc @ p_pred @ identity_minus_kc.T
            + gain @ self.R @ gain.T
        )
        self.P = 0.5 * (self.P + self.P.T)
        self.last_gain = gain
        return self.x.copy(), self.C @ self.x


def two_stage_arx_state_space_matrices(a, b, c, d):
    """Build A(k), B(k), C from the 2014 PWM -> PI_omega -> Qp ARX model.

    The source's ARX coefficients are time-varying. This helper receives the
    current a(k), b(k), c(k), d(k); it does not estimate or invent them.
    """
    coefficients = np.asarray([a, b, c, d], dtype=float)
    if not np.all(np.isfinite(coefficients)):
        raise EstimatorDomainError("ARX state-space coefficients must be finite")
    a_k, b_k, c_k, d_k = map(float, coefficients)
    A = np.array([[-a_k, 0.0], [d_k, -c_k]], dtype=float)
    B = np.array([[b_k], [0.0]], dtype=float)
    C = np.array([[0.0, 1.0]], dtype=float)
    return A, B, C


class TimeVaryingFixedGainStateEstimator:
    """Fixed-gain observer that accepts time-varying A/B/C/Kf each sample."""

    def __init__(self, initial_state) -> None:
        self.x = _vector("initial_state", initial_state)
        self.last_innovation = None
        self.last_prediction = None

    def step(self, A, B, C, Kf, control_input, measured_output):
        A_m = np.asarray(A, dtype=float)
        B_m = np.asarray(B, dtype=float)
        C_m = np.asarray(C, dtype=float)
        K_m = np.asarray(Kf, dtype=float)
        n = self.x.size
        if A_m.shape != (n, n):
            raise EstimatorDomainError("A must have shape (n_state, n_state)")
        if B_m.ndim != 2 or B_m.shape[0] != n:
            raise EstimatorDomainError("B must have shape (n_state, n_input)")
        if C_m.ndim != 2 or C_m.shape[1] != n:
            raise EstimatorDomainError("C must have shape (n_output, n_state)")
        if K_m.shape != (n, C_m.shape[0]):
            raise EstimatorDomainError("Kf must have shape (n_state, n_output)")
        if not all(np.all(np.isfinite(m)) for m in (A_m, B_m, C_m, K_m)):
            raise EstimatorDomainError("A, B, C and Kf must be finite")
        u = _vector("control_input", control_input, B_m.shape[1])
        y = _vector("measured_output", measured_output, C_m.shape[0])
        x_pred = A_m @ self.x + B_m @ u
        innovation = y - C_m @ x_pred
        self.x = x_pred + K_m @ innovation
        self.last_prediction = x_pred.copy()
        self.last_innovation = innovation.copy()
        return self.x.copy(), (C_m @ self.x).copy()


class FixedGainStateEstimator:
    """Discrete observer implementing the target paper's Eq. (5) form."""

    def __init__(
        self,
        A: Sequence[Sequence[float]],
        B: Sequence[Sequence[float]],
        C: Sequence[Sequence[float]],
        Kf: Sequence[Sequence[float]],
        initial_state: Sequence[float],
    ) -> None:
        self.A = np.asarray(A, dtype=float)
        self.B = np.asarray(B, dtype=float)
        self.C = np.asarray(C, dtype=float)
        self.Kf = np.asarray(Kf, dtype=float)
        self.x = _vector("initial_state", initial_state)
        n = self.x.size
        if self.A.shape != (n, n):
            raise EstimatorDomainError("A must have shape (n_state, n_state)")
        if self.B.ndim != 2 or self.B.shape[0] != n:
            raise EstimatorDomainError("B must have shape (n_state, n_input)")
        if self.C.ndim != 2 or self.C.shape[1] != n:
            raise EstimatorDomainError("C must have shape (n_output, n_state)")
        if self.Kf.shape != (n, self.C.shape[0]):
            raise EstimatorDomainError("Kf must have shape (n_state, n_output)")
        if not all(np.all(np.isfinite(m)) for m in (self.A, self.B, self.C, self.Kf)):
            raise EstimatorDomainError("A, B, C and Kf must be finite")

    def step(self, control_input: Sequence[float], measured_output: Sequence[float]) -> tuple[np.ndarray, np.ndarray]:
        u = _vector("control_input", control_input, self.B.shape[1])
        y = _vector("measured_output", measured_output, self.C.shape[0])
        innovation = y - self.C @ self.x
        self.x = self.A @ self.x + self.B @ u + self.Kf @ innovation
        return self.x.copy(), self.C @ self.x

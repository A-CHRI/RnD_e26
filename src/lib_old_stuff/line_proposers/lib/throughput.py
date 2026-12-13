from __future__ import annotations

from typing import TYPE_CHECKING, List, Tuple

import numpy as np
import scipy.integrate as integrate
import scipy.stats as stats

if TYPE_CHECKING:
    from ...graph import System


def throughput_cdf(
    gamma_parameters: List[Tuple[float, float]],
    x: np.ndarray,
    z: np.ndarray,
) -> np.ndarray:
    """Compute the survival function P(T(x) > z) = prod_{i in V} P(t_i < x_i / z)

    derived in Section 5.3.3 & Appendix 10.1 (Equation 17).
    """
    res = np.ones_like(z, dtype=float)
    non_zero = z > 0
    z_nz = z[non_zero]

    cdfs = [
        stats.gamma.cdf(x_i / z_nz, a=alpha, scale=1.0 / beta)
        for (alpha, beta), x_i in zip(gamma_parameters, x)
    ]
    res[non_zero] = np.prod(cdfs, axis=0)
    return res


def expected_throughput(
    gamma_parameters: List[Tuple[float, float]],
    x: np.ndarray,
    num_intervals: int = 1000,
    b: float | None = None,
) -> float:
    """Compute E[T(x)] = E[min_i (x_i / t_i)] via Composite Simpson's rule

    over the survival function (Equation 18/19 in report).

    If b is None, an adaptive upper bound is determined to cover the probability mass.
    """
    if b is None:
        mean_durations = [alpha / beta for alpha, beta in gamma_parameters]
        max_rate = max(x_i / max(1.0, mu) for x_i, mu in zip(x, mean_durations))
        upper_b = max(0.01, float(max_rate * 2.5))
    else:
        upper_b = b

    z = np.linspace(0.0, upper_b, num_intervals)
    cdf_samples = throughput_cdf(gamma_parameters, x, z)
    return float(integrate.simpson(cdf_samples, dx=upper_b / num_intervals))


def expected_throughput_of_system(
    system: System,
    x: np.ndarray,
    num_intervals: int = 1000,
    b: float | None = None,
) -> float:
    """Convenience helper to compute E[T(x)] directly from a System instance."""
    gamma_parameters = [m.get_duration for m in system.machines]
    return expected_throughput(gamma_parameters, x, num_intervals=num_intervals, b=b)


def jensen_lower_bound(
    system: System,
    target_throughput_ticks: float,
) -> np.ndarray:
    """Compute the initial guess vector x^(0) using Jensen's inequality (Eq. 12/14):

        x_i >= ceil(T_target / E[1 / t_i])
    """
    gamma_parameters = [m.get_duration for m in system.machines]
    e_inv_t = [
        beta / (alpha - 1.0) if alpha > 1.0 else beta / alpha
        for alpha, beta in gamma_parameters
    ]
    return np.array([
        max(1, int(np.ceil(target_throughput_ticks / eit)))
        for eit in e_inv_t
    ], dtype=float)


def basis_vector(dimension: int, index: int) -> np.ndarray:
    """Return standard basis vector e_i in R^d."""
    v = np.zeros(dimension, dtype=float)
    v[index] = 1.0
    return v

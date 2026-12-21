"""Stationary metrics for a finite FIFO queue. Times are in seconds."""

from math import exp, isfinite, log
from typing import NamedTuple

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

MU = 1250.0


class Metrics(NamedTuple):
    loss: float
    N: float
    Nq: float
    lam_eff: float
    T: float
    Tq: float


def mmpp_rates(rho: float, b: float, tau: float, mu: float = MU) -> tuple[float, float, float]:
    if not all(isfinite(value) and value > 0 for value in (rho, tau, mu)) or not 1 <= b <= 2:
        raise ValueError("Require rho, tau, mu > 0 and 1 <= b <= 2")
    mean_rate = rho * mu
    return (2 - b) * mean_rate, b * mean_rate, mu / tau


def solve_mmpp_mm1k(lam0: float, lam1: float, r: float, mu: float, K: int) -> Metrics:
    mean_rate = (lam0 + lam1) / 2
    if K < 1 or not isinstance(K, (int, np.integer)):
        raise ValueError("K must be a positive integer")
    if (not all(isfinite(rate) and rate >= 0 for rate in (lam0, lam1))
            or not all(isfinite(rate) and rate > 0 for rate in (mean_rate, r, mu))):
        raise ValueError("Invalid arrival, phase or service rates")

    size = 2 * (K + 1)
    # Build Q transposed so each column lists departures from one state.
    rows, columns, values = [], [], []
    for n in range(K + 1):
        for phase, arrival in enumerate((lam0, lam1)):
            source = 2 * n + phase
            transitions = [(2 * n + (1 - phase), r)]
            if n < K:
                transitions.append((source + 2, arrival))
            if n > 0:
                transitions.append((source - 2, mu))
            transitions.append((source, -sum(rate for _, rate in transitions)))
            for destination, rate in transitions:
                if destination != 0 and rate:
                    rows.append(destination)
                    columns.append(source)
                    values.append(rate / mu)

    # Replace one redundant balance equation with sum(pi) = 1.
    rows.extend([0] * size)
    columns.extend(range(size))
    values.extend([1.0] * size)
    balance = coo_matrix((values, (rows, columns)), shape=(size, size)).tocsc()
    rhs = np.zeros(size)
    rhs[0] = 1.0
    stationary = spsolve(balance, rhs).reshape(K + 1, 2)
    if not np.all(np.isfinite(stationary)) or np.min(stationary) < -1e-10:
        raise ArithmeticError("Invalid stationary probabilities")
    # Eliminate small negative roundoff in states with very low probability.
    stationary = np.maximum(stationary, 0)
    stationary /= stationary.sum()
    loss = float(stationary[K] @ np.array([lam0, lam1]) / mean_rate)
    return _metrics(stationary.sum(axis=1), loss, mean_rate)


def _metrics(occupancy: np.ndarray, loss: float, arrival: float) -> Metrics:
    levels = np.arange(len(occupancy))
    mean_system = float(levels @ occupancy)
    mean_queue = float(np.maximum(levels - 1, 0) @ occupancy)
    effective = arrival * (1 - loss)
    return Metrics(loss, mean_system, mean_queue, effective,
                   mean_system / effective, mean_queue / effective)


def mm1k(rho: float, K: int, mu: float = MU) -> Metrics:
    """Normalize the closed-form geometric stationary weights."""
    if K < 1 or not isinstance(K, (int, np.integer)):
        raise ValueError("K must be a positive integer")
    if not all(isfinite(value) and value > 0 for value in (rho, mu)):
        raise ValueError("Require rho, mu > 0")
    # For rho > 1, divide all weights by rho**K before normalizing.
    offset = K if rho > 1 else 0
    weights = np.fromiter((exp((n - offset) * log(rho)) for n in range(K + 1)), float)
    occupancy = weights / weights.sum()
    return _metrics(occupancy, float(occupancy[K]), rho * mu)


def mmpp_metrics(rho: float, b: float, tau: float, K: int, mu: float = MU) -> Metrics:
    return solve_mmpp_mm1k(*mmpp_rates(rho, b, tau, mu), mu, K)


def min_buffer(rho: float, b: float, tau: float, target: float = 0.01,
               kmax: int = 2000, mu: float = MU) -> int | None:
    """Find the first capacity meeting the target over the model's K >= 2."""
    if not 0 <= target <= 1 or kmax < 2:
        raise ValueError("Require 0 <= target <= 1 and kmax >= 2")
    rates = mmpp_rates(rho, b, tau, mu)
    # Every finite capacity can be reached while arrivals have a positive rate.
    if target == 0:
        return None
    # Under a coupling with the same arrivals and potential service events,
    # increasing capacity never increases the total rejected arrivals.
    low, high = 2, kmax + 1
    while low < high:
        middle = (low + high) // 2
        if solve_mmpp_mm1k(*rates, mu, middle).loss <= target:
            high = middle
        else:
            low = middle + 1
    return low if low <= kmax else None

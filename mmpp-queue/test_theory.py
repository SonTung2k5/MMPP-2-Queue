from math import isfinite

import pytest

from theory import min_buffer, mm1k, mmpp_metrics, mmpp_rates


@pytest.mark.parametrize("rho", [0.3, 0.8, 1.1])
@pytest.mark.parametrize("K", [2, 20])
def test_b1_matches_closed_form(rho, K):
    assert mmpp_metrics(rho, 1, 100, K) == pytest.approx(mm1k(rho, K), abs=1e-9, rel=0)


def test_rho_exactly_one():
    assert mm1k(1, 20).loss == pytest.approx(1 / 21)
    assert mmpp_metrics(1, 1, 100, 20).loss == pytest.approx(1 / 21)


def test_littles_law():
    metrics = mmpp_metrics(0.8, 1.5, 100, 20)
    assert metrics.T == pytest.approx(metrics.N / metrics.lam_eff)
    assert metrics.Tq == pytest.approx(metrics.Nq / metrics.lam_eff)


def test_b2_zero_low_rate():
    assert mmpp_rates(0.8, 2, 100)[0] == 0
    metrics = mmpp_metrics(0.8, 2, 100, 20)
    assert all(isfinite(value) for value in metrics)
    assert 0 < metrics.loss < 1


def test_burstiness_increases_loss():
    poisson, bursty, interrupted = [mmpp_metrics(0.8, b, 100, 20).loss for b in (1, 1.5, 2)]
    assert poisson < bursty < interrupted


def test_fast_switching_limit():
    assert mmpp_metrics(0.8, 2, 1e-3, 20).loss == pytest.approx(mm1k(0.8, 20).loss, rel=0.01)


def test_min_buffer():
    for b in (1, 1.5, 2):
        K = min_buffer(0.8, b, 100)
        assert mmpp_metrics(0.8, b, 100, K).loss <= 0.01
        assert mmpp_metrics(0.8, b, 100, K - 1).loss > 0.01
    assert min_buffer(0.8, 2, 100) > min_buffer(0.8, 1, 100)
    assert min_buffer(0.8, 2, 100, kmax=20) is None


def test_exact_zero_loss_is_unattainable():
    assert min_buffer(0.3, 1, 100, target=0) is None

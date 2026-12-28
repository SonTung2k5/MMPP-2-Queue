from math import sqrt

import pandas as pd
import pytest
from scipy.stats import t

from analyze import aggregate, compare
from theory import mmpp_metrics


def test_aggregate_ci():
    losses = pd.Series([i / 100 for i in range(10)])
    raw = pd.DataFrame({
        "name": "E0", "rho": 0.8, "b": 1, "tau": 100, "K": 20, "loss": losses,
        "mean_delay_s": 0.003, "mean_nq": 1.0, "goodput_mbps": 7.0,
    })
    row = aggregate(raw).iloc[0]
    assert row.n == 10
    assert row.loss_mean == pytest.approx(losses.mean())
    assert row.loss_ci == pytest.approx(t.ppf(0.975, 9) * losses.std() / sqrt(10))
    assert pd.isna(aggregate(raw.iloc[:1]).iloc[0].loss_ci)


def make_row(rho=0.8, delay_factor=1.0):
    theory = mmpp_metrics(rho, 1, 100, 20)
    return {
        "rho": rho, "b": 1, "tau": 100, "K": 20,
        "loss_mean": theory.loss, "delay_mean": delay_factor * theory.T,
        "nq_mean": theory.Nq,
    }


def test_compare_ok_and_fail():
    rows = compare(pd.DataFrame([make_row(), make_row(delay_factor=1.2)]))
    assert rows.loc[0, "ok_T"] is True
    assert rows.loc[0, "ok_loss"] is True
    assert rows.loc[1, "ok_T"] is False


def test_compare_skips_rare_loss():
    rows = compare(pd.DataFrame([make_row(rho=0.3)]))
    assert rows.loc[0, "ok_loss"] is None


def test_compare_fails_missing_loss():
    zero = make_row()
    zero["loss_mean"] = 0.0
    rows = compare(pd.DataFrame([zero]))
    assert rows.loc[0, "ok_loss"] is False

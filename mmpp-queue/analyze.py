"""Summarize ns-3 replications and compare with stationary theory."""

from functools import cache
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t

from run import NAMES, RAW_DIR, RESULTS
from theory import mmpp_metrics

GROUPS = ["name", "rho", "b", "tau", "K"]
MEASURES = {
    "loss": "loss",
    "delay": "mean_delay_s",
    "nq": "mean_nq",
    "goodput": "goodput_mbps",
}
LOSS_CUTOFF = 0.001
RELATIVE_TOLERANCE = 0.05


def aggregate(raw: pd.DataFrame) -> pd.DataFrame:
    grouped = raw.groupby(GROUPS, sort=True)
    count = grouped.size()
    # For n=1 (E4) sample variance and CI are undefined.
    critical = t.ppf(0.975, count - 1)
    summary = pd.DataFrame({"n": count})
    for metric, column in MEASURES.items():
        summary[f"{metric}_mean"] = grouped[column].mean()
        summary[f"{metric}_ci"] = critical * grouped[column].std() / np.sqrt(count)
    return summary.reset_index()


def compare(agg: pd.DataFrame) -> pd.DataFrame:
    @cache
    def theory(rho, b, tau, K):
        return mmpp_metrics(rho, b, tau, K)

    calculations = []
    for row in agg.itertuples(index=False):
        expected = theory(row.rho, row.b, row.tau, int(row.K))
        err_loss = (abs(row.loss_mean - expected.loss) / expected.loss
                    if expected.loss > 0 else np.nan)
        err_T = abs(row.delay_mean - expected.T) / expected.T
        err_nq = abs(row.nq_mean - expected.Nq) / expected.Nq if expected.Nq > 0 else np.nan
        ok_loss = None
        if expected.loss >= LOSS_CUTOFF and row.loss_mean > 0:
            ok_loss = bool(err_loss <= RELATIVE_TOLERANCE)
        calculations.append({
            "theory_loss": expected.loss, "theory_T": expected.T, "theory_Nq": expected.Nq,
            "err_loss": err_loss, "err_T": err_T, "err_nq": err_nq,
            "ok_loss": ok_loss, "ok_T": bool(err_T <= RELATIVE_TOLERANCE),
        })

    result = agg.copy()
    columns = ["theory_loss", "theory_T", "theory_Nq", "err_loss", "err_T", "err_nq",
               "ok_loss", "ok_T"]
    for column in columns:
        dtype = object if column.startswith("ok_") else float
        result[column] = pd.Series([values[column] for values in calculations],
                                   index=result.index, dtype=dtype)
    return result


def summarize(paths: list[Path]) -> pd.DataFrame:
    frames = [pd.read_csv(path, float_precision="round_trip") for path in paths]
    if not frames:
        raise ValueError(f"No experiment CSVs found in {RAW_DIR}. Run run.py E0 first.")
    return compare(aggregate(pd.concat(frames, ignore_index=True)))


def analyze_results() -> pd.DataFrame:
    files = [RAW_DIR / f"{name}.csv" for name in NAMES]
    summary = summarize([path for path in files if path.exists()])
    output = RESULTS / "summary.csv"
    summary.to_csv(output, index=False, lineterminator="\n")
    print(f"Wrote {len(summary)} configurations to {output}")
    return summary


if __name__ == "__main__":
    analyze_results()

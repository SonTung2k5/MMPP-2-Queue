"""Generate the experiment figures from raw CSVs and the summary."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analyze import summarize
from run import RAW_DIR, RESULTS

COLORS = {1: "#1c63a5", 1.5: "#8b4ca1", 2: "#ba5520"}
METRICS = {
    "loss": ("theory_loss", 100, "Mất gói (%)"),
    "delay": ("theory_T", 1000, "Trễ một chiều (ms)"),
    "nq": ("theory_Nq", 1, "Số gói chờ trung bình"),
}


def _save(fig, directory: Path, filename: str) -> None:
    fig.savefig(directory / filename, dpi=170, facecolor="white")
    plt.close(fig)


def _decorate(ax, xlabel, ylabel):
    ax.set(xlabel=xlabel, ylabel=ylabel)
    ax.grid(alpha=0.23, linewidth=0.8)
    ax.set_axisbelow(True)


def _plot_metric(ax, frame, x, metric, show_theory_label=True):
    key, scale, _ = METRICS[metric]
    for b, rows in frame.groupby("b"):
        rows = rows.sort_values(x)
        color = COLORS[b]
        mean = rows[f"{metric}_mean"].to_numpy() * scale
        ci = rows[f"{metric}_ci"].fillna(0).to_numpy() * scale
        x_values = rows[x]
        # Mark a zero measured loss at zero. Clip the lower bar at the physical limit.
        ax.plot(x_values, rows[key] * scale, color=color, linewidth=1.7, alpha=0.75,
                label=f"Lý thuyết · b={b:g}" if show_theory_label else None)
        ax.errorbar(x_values, mean, yerr=np.vstack((np.minimum(mean, ci), ci)),
                    fmt="o", color=color, mec="white", mew=0.6, ms=5.8, capsize=3,
                    label=f"ns-3 · b={b:g}" if show_theory_label else None)


def _sweep_figure(frame, out_dir, filename, title, x, xlabel,
                  metrics=("loss", "delay"), xscale="linear", loss_symlog=False):
    fig, axes = plt.subplots(1, len(metrics), figsize=(4.7 * len(metrics), 4.3),
                             layout="constrained")
    for i, (ax, metric) in enumerate(zip(axes, metrics)):
        _plot_metric(ax, frame, x, metric, show_theory_label=(i == 0))
        _decorate(ax, xlabel, METRICS[metric][2])
        ax.set_xscale(xscale)
        ticks = sorted(frame[x].unique())
        # Large capacities sit close together on the log axis.
        ax.set_xticks(ticks, [f"{v:g}" for v in ticks], rotation=45 if len(ticks) > 7 else 0)
        if metric == "loss" and loss_symlog:
            ax.set_yscale("symlog", linthresh=0.001)
        ax.set_ylim(bottom=0)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncols=min(3, len(handles)),
               frameon=False)
    fig.suptitle(title, fontsize=14, fontweight="semibold")
    _save(fig, out_dir, filename)


def _plot_trace(raw_dir: Path, out_dir: Path, K: int):
    files = [raw_dir / f"E4_b{b}.trace.csv" for b in (1, 2)]
    if not all(path.exists() for path in files):
        raise FileNotFoundError("E4 requires both queue trace CSVs. Run run.py E4.")
    fig, axes = plt.subplots(2, 1, figsize=(10.2, 5.9), sharex=True, sharey=True,
                             layout="constrained")
    for ax, b, path in zip(axes, (1, 2), files):
        # An enqueue and immediate dequeue can happen at exactly the same timestamp.
        trace = pd.read_csv(path).drop_duplicates("time_s", keep="last")
        ax.step(trace["time_s"], trace["nq"], where="post", color=COLORS[b], linewidth=1)
        ax.axhline(K - 1, color="#697586", linewidth=0.8, linestyle="--")
        ax.set_title(f"b = {b}", loc="left")
        _decorate(ax, "", "Số gói chờ")
        ax.set(ylim=(-0.5, K), xlim=(0, trace["time_s"].iloc[-1]))
    axes[-1].set_xlabel("Thời gian kể từ hết warm-up (s)")
    fig.suptitle("E4 · Diễn biến hàng đợi tại ρ = 0.8, K = 20, τ = 100",
                 fontsize=14, fontweight="semibold")
    _save(fig, out_dir, "e4_queue_trace.png")


def _plot_min_buffer(frame, out_dir):
    rows = frame.sort_values("b")
    colors = [COLORS[b] for b in rows["b"]]
    positions = np.arange(len(rows))
    fig, (capacity, loss) = plt.subplots(1, 2, figsize=(9.4, 4.4), layout="constrained")
    bars = capacity.bar(positions, rows["K"], width=0.56, color=colors)
    capacity.bar_label(bars, padding=3)
    capacity.set_ylim(0, rows["K"].max() * 1.16)
    _decorate(capacity, "Độ bùng nổ b", "Dung lượng tối thiểu K (gói)")
    loss.axhline(1, color="#344054", linestyle="--", linewidth=1, label="Ngưỡng 1%")
    loss.scatter(positions, rows["theory_loss"] * 100, marker="D", color="#344054",
                 label="Lý thuyết", zorder=3)
    loss.errorbar(positions + 0.08, rows["loss_mean"] * 100, yerr=rows["loss_ci"] * 100,
                  fmt="o", capsize=4, color="#1c63a5", label="ns-3 · CI 95%")
    loss.legend(frameon=False, loc="lower right")
    _decorate(loss, "Độ bùng nổ b", "Mất gói tại K tối thiểu (%)")
    for ax in (capacity, loss):
        ax.set_xticks(positions, [f"{b:g}" for b in rows["b"]])
    loss.set_xlim(capacity.get_xlim())
    fig.suptitle("E5 · Dung lượng để giữ mất gói ≤ 1% tại ρ = 0.8, τ = 100",
                 fontsize=14, fontweight="semibold")
    _save(fig, out_dir, "e5_min_buffer.png")


def _plot_min_buffer_diagnostic(paths, out_dir):
    """Show every E5 run next to the independent runs added for b > 1."""
    raw = pd.concat([pd.read_csv(path) for path in paths], ignore_index=True)
    summary = summarize(paths)
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.6), sharey=True, layout="constrained")
    for ax, b in zip(axes, (1.5, 2)):
        rows = summary[summary["b"] == b].set_index("name")
        labels = []
        for x, name in enumerate(("E5", "E5_diagnostic")):
            runs = raw[(raw["name"] == name) & (raw["b"] == b)].sort_values("run")
            row = rows.loc[name]
            # Spread runs in run order so that equal losses do not overlap.
            ax.scatter(x + np.linspace(-0.25, 0.1, len(runs)), runs["loss"] * 100, s=18,
                       color="#1c63a5", alpha=0.45, linewidths=0,
                       label="Từng lượt ns-3" if x == 0 else None)
            ax.errorbar(x + 0.25, row["loss_mean"] * 100, yerr=row["loss_ci"] * 100, fmt="o",
                        color="#101828", capsize=4, label="Trung bình · CI 95%" if x == 0 else None)
            labels.append(f"{len(runs)} lượt {'chính' if x == 0 else 'bổ sung'}\n"
                          f"run {runs['run'].min()}–{runs['run'].max()}")
        ax.axhline(rows["theory_loss"].iloc[0] * 100, color="#ba5520", linewidth=1.5,
                   label="Lý thuyết")
        ax.axhline(1, color="#344054", linestyle="--", linewidth=1, label="Ngưỡng 1%")
        ax.set_title(f"b = {b:g}, K = {rows['K'].iloc[0]}", loc="left")
        _decorate(ax, "", "Mất gói (%)" if b == 1.5 else "")
        ax.set_xticks((0, 1), labels)
        ax.set_xlim(-0.5, 1.5)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncols=4, frameon=False)
    fig.suptitle("E5 · Kiểm tra bổ sung bằng các lượt độc lập tại ρ = 0.8, τ = 100",
                 fontsize=14, fontweight="semibold")
    _save(fig, out_dir, "e5_diagnostic.png")


def plot_all(agg: pd.DataFrame, raw_dir: str | Path, out_dir: str | Path) -> None:
    raw_dir, out_dir = Path(raw_dir), Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    groups = {name: rows for name, rows in agg.groupby("name")}
    e0 = groups.get("E0")
    if e0 is not None:
        _sweep_figure(e0, out_dir, "e0_poisson.png", "E0 · Đối chiếu M/M/1/K tại K = 20",
                      "rho", "Tải trung bình ρ", metrics=("loss", "delay", "nq"))
    if "E1" in groups:
        if e0 is None:
            raise ValueError("E1 needs Poisson reference rows from E0")
        frame = pd.concat([e0, groups["E1"]], ignore_index=True)
        _sweep_figure(frame, out_dir, "e1_load.png", "E1 · Ảnh hưởng của tải tại K = 20",
                      "rho", "Tải trung bình ρ")
    if "E2" in groups:
        _sweep_figure(groups["E2"], out_dir, "e2_buffer.png",
                      "E2 · Ảnh hưởng của dung lượng tại ρ = 0.8",
                      "K", "Dung lượng hệ thống K (gói)", xscale="log", loss_symlog=True)
    if "E3" in groups:
        _sweep_figure(groups["E3"], out_dir, "e3_timescale.png",
                      "E3 · Ảnh hưởng của thời gian pha tại ρ = 0.8, b = 2",
                      "tau", "Thời gian pha τ (lần thời gian phục vụ)", xscale="log")
    if "E4" in groups:
        _plot_trace(raw_dir, out_dir, int(groups["E4"]["K"].iloc[0]))
    if "E5" in groups:
        _plot_min_buffer(groups["E5"], out_dir)
        paths = [raw_dir / "E5.csv", raw_dir / "E5_diagnostic.csv"]
        if all(path.exists() for path in paths):
            _plot_min_buffer_diagnostic(paths, out_dir)


if __name__ == "__main__":
    from analyze import analyze_results

    plot_all(analyze_results(), RAW_DIR, RESULTS / "figures")

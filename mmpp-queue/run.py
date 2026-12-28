"""Build and run the ns-3 experiment matrix."""

import argparse
import csv
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from itertools import product
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

from theory import min_buffer

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
RAW_DIR = RESULTS / "raw"
NAMES = ("E0", "E1", "E2", "E3", "E4", "E5")
LOADS = (0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7)
BURSTINESS = (1, 1.5, 2)
E2_CAPACITIES = (5, 10, 20, 50, 100, 200, 500, 700, 1000)
FIELDS = ("rho", "b", "tau", "K", "run", "sent", "dropped", "received",
          "loss", "mean_delay_s", "mean_nq", "goodput_mbps")
INTEGER_FIELDS = {"K", "run", "sent", "dropped", "received"}
DEFAULT_JOBS = os.cpu_count() or 1


def sweep_points(name: str) -> list[dict]:
    if name == "E0":
        settings = product(LOADS, (1,), (100,), (20,))
    elif name == "E1":
        settings = product(LOADS, BURSTINESS[1:], (100,), (20,))
    elif name == "E2":
        settings = product((0.8,), BURSTINESS, (100,), E2_CAPACITIES)
    elif name == "E3":
        settings = product((0.8,), (2,), (1, 10, 100, 1000), (20,))
    elif name == "E4":
        settings = product((0.8,), (1, 2), (100,), (20,))
    elif name == "E5":
        settings = [(0.8, b, 100, min_buffer(0.8, b, 100)) for b in BURSTINESS]
        if any(K is None for _, _, _, K in settings):
            raise ValueError("E5: no capacity up to K=2000 meets the loss target")
    else:
        raise ValueError(f"Unknown experiment: {name}")
    return [dict(rho=rho, b=b, tau=tau, K=K) for rho, b, tau, K in settings]


def parse_output(line: str) -> dict:
    values = line.strip().split(",")
    if len(values) != len(FIELDS):
        raise ValueError(f"Expected one ns-3 CSV row with {len(FIELDS)} fields: {line!r}")
    return {
        field: int(value) if field in INTEGER_FIELDS else float(value)
        for field, value in zip(FIELDS, values)
    }


def _ns3_directory() -> Path:
    configured = os.environ.get("NS3_DIR")
    if not configured:
        raise ValueError("Set NS3_DIR to the configured ns-3 source directory")
    directory = Path(configured).expanduser().resolve()
    if not (directory / "ns3").is_file() or not (directory / "scratch").is_dir():
        raise ValueError(f"NS3_DIR must contain the ns3 launcher and scratch/: {directory}")
    return directory


@cache
def _prepare_ns3(directory: Path) -> None:
    source = ROOT / "ns3" / "mmpp-queue.cc"
    target = directory / "scratch" / source.name
    if not target.exists() or target.read_bytes() != source.read_bytes():
        shutil.copyfile(source, target)
    subprocess.run(["./ns3", "build", "mmpp-queue"], cwd=directory, check=True)


def _simulate(directory: Path, point: dict, run: int, n_packets: int = 1_000_000,
              trace: str | None = None) -> dict:
    command = ["./ns3", "run", "--no-build", "mmpp-queue", "--"]
    command.extend(f"--{key}={point[key]}" for key in ("rho", "b", "tau", "K"))
    command.extend((f"--run={run}", f"--nPackets={n_packets}"))
    if trace is not None:
        command.append(f"--trace={Path(trace).resolve()}")
    result = subprocess.run(command, cwd=directory, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(f"ns-3 exited with {result.returncode} at {point}, run={run}\n"
                           f"{result.stderr.strip()}\n{result.stdout.strip()}")
    row = parse_output(result.stdout)
    expected_sent = n_packets - n_packets // 10
    # ns-3 prints parameter echoes with 15 significant digits.
    matches = all(math.isclose(row[key], point[key], rel_tol=5e-15) for key in ("rho", "b", "tau"))
    if (not matches or row["K"] != point["K"] or row["run"] != run
            or row["sent"] != expected_sent or row["dropped"] + row["received"] != row["sent"]
            or not all(math.isfinite(value) for value in row.values())):
        raise ValueError(f"Invalid ns-3 output for {point}, run={run}: {row}")
    return row


def run_point(point: dict, run: int, n_packets: int = 1_000_000, trace: str | None = None) -> dict:
    directory = _ns3_directory()
    _prepare_ns3(directory)
    return _simulate(directory, point, run, n_packets, trace)


def run_sweep(name: str, jobs: int = DEFAULT_JOBS) -> None:
    if jobs < 1:
        raise ValueError("jobs must be >= 1")
    points = sweep_points(name)
    directory = _ns3_directory()
    _prepare_ns3(directory)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    started = perf_counter()
    with TemporaryDirectory(prefix=f".{name}-", dir=RAW_DIR) as scratch:
        staging = Path(scratch)
        replicates = range(1 if name == "E4" else 10)
        tasks = list(product(points, replicates))
        print(f"{name}: {len(tasks)} runs, {min(jobs, len(tasks))} workers", flush=True)

        def execute(task):
            point, run = task
            trace = staging / f"E4_b{point['b']:g}.trace.csv" if name == "E4" else None
            return {"name": name, **_simulate(directory, point, run, trace=trace)}

        # map preserves the experiment order even if workers finish out of order.
        with ThreadPoolExecutor(max_workers=min(jobs, len(tasks))) as pool:
            rows = list(pool.map(execute, tasks))

        csv_path = staging / f"{name}.csv"
        with csv_path.open("w", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=("name", *FIELDS), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        for trace in sorted(staging.glob("*.trace.csv")):
            trace.replace(RAW_DIR / trace.name)
        csv_path.replace(RAW_DIR / csv_path.name)
    print(f"{name}: wrote {len(rows)} rows in {perf_counter() - started:.1f} s", flush=True)


def run_all(jobs: int) -> None:
    from analyze import analyze_results, summarize
    from plot import plot_all

    run_sweep("E0", jobs)
    e0 = summarize([RAW_DIR / "E0.csv"])
    failures = e0[e0["ok_T"].eq(False) | e0["ok_loss"].eq(False)]
    if not failures.empty:
        raise RuntimeError("E0 failed the 5% error gate\n" + failures.to_string(index=False))
    for name in NAMES[1:]:
        run_sweep(name, jobs)
    plot_all(analyze_results(), RAW_DIR, RESULTS / "figures")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("experiment", choices=(*NAMES, "all"))
    parser.add_argument("--jobs", type=int, default=DEFAULT_JOBS)
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be >= 1")
    try:
        if args.experiment == "all":
            run_all(args.jobs)
        else:
            run_sweep(args.experiment, args.jobs)
    except (ValueError, RuntimeError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()

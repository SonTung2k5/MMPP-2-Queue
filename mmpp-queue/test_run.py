from run import parse_output, sweep_points
from theory import min_buffer


def test_sweep_sizes():
    sizes = [len(sweep_points(f"E{i}")) for i in range(6)]
    assert sizes == [13, 26, 27, 4, 2, 3]


def test_e0_all_poisson():
    assert all(point["b"] == 1 for point in sweep_points("E0"))


def test_e5_uses_theory():
    for point in sweep_points("E5"):
        assert point["K"] == min_buffer(0.8, point["b"], 100)


def test_parse_output():
    row = parse_output("0.8,1.5,100,20,3,900000,2100,897900,0.002333,0.0041,1.7,6.9")
    assert row["loss"] == 0.002333
    assert row["K"] == 20
    assert row["sent"] == row["dropped"] + row["received"]


def test_run_point_accepts_rounded_parameter_echo(tmp_path, monkeypatch):
    from subprocess import CompletedProcess

    from run import _simulate

    def run_simulator(*args, **kwargs):
        return CompletedProcess(args, 0, "0.812345678912346,1,100,20,0,90,0,90,0,0.002,1,7\n")

    monkeypatch.setattr("run.subprocess.run", run_simulator)
    point = {"rho": 0.8123456789123456, "b": 1, "tau": 100, "K": 20}
    assert _simulate(tmp_path, point, 0, n_packets=100)["sent"] == 90

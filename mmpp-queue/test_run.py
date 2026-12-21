from run import parse_output, sweep_points
from theory import min_buffer


def test_sweep_sizes():
    sizes = [len(sweep_points(f"E{i}")) for i in range(6)]
    assert sizes == [7, 14, 15, 4, 2, 3]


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

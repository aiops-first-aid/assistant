import pandas as pd
import pytest
from aiops_ml.data import load_case, parse_case_name, parse_column_name


def test_parse_case_name():
    assert parse_case_name("re1ob_adservice_cpu_1") == ("adservice", "cpu")


@pytest.mark.parametrize(
    "name", ["test1", "", "folder folder", "re1ob_adservice_cpu", "abc_adservice_cpu_1"]
)
def test_parse_case_name_wrong_name(name):
    with pytest.raises(ValueError):
        parse_case_name(name)


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("adservice_cpu", ("adservice", "cpu")),
        ("adservice_latency-90", ("adservice", "latency")),
        ("cartservice_workload", ("cartservice", "load")),
        ("adservice_latency-50", None),
        ("main_cpu", None),
        ("time", None),
    ],
)
def test_parse_column_name(name, expected):
    assert parse_column_name(name) == expected


@pytest.mark.parametrize("name", ["newservice_cpu", "adservice_memory", "test_test_cpu"])
def test_parse_column_wrong_name(name):
    with pytest.warns(UserWarning):
        assert parse_column_name(name) is None


def test_load_case(tmp_path):
    case_path = tmp_path / "re1ob_adservice_cpu_1"
    case_path.mkdir()
    (case_path / "inject_time.txt").write_text("102")
    table = pd.DataFrame(
        {
            "time": [101, 102],
            "adservice_cpu": [1.0, 9.0],
            "adservice_latency-90": [0.1, 0.2],
            "main_cpu": [5.0, 5.0],
        }
    )
    table.to_parquet(case_path / "metrics.parquet")

    case = load_case(case_path)

    assert case.service == "adservice"
    assert case.accident == "cpu"
    assert case.accident_time == 102
    assert list(case.metrics.columns) == ["time", "adservice_cpu", "adservice_latency"]

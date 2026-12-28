import warnings
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

SUPPORTED_DATASETS = ("re1ob",)
METRIC_NAMES = {
    "cpu": "cpu",
    "latency-90": "latency",
    "latency": "latency",
    "mem": "mem",
    "load": "load",
    "workload": "load",
}
SERVICES = {
    "adservice",
    "cartservice",
    "checkoutservice",
    "currencyservice",
    "emailservice",
    "frontend",
    "paymentservice",
    "productcatalogservice",
    "recommendationservice",
    "shippingservice",
    "redis",
}

IGNORED_SERVICES = {
    "main",
    "frontend-external",
    "frontend-check",
    "PassthroughCluster",
    "InboundPassthroughClusterIpv4",
    "carts",
    "catalogue",
    "orders",
    "front-end",
}

IGNORED_METRICS = {"latency-50", "error"}


@dataclass(frozen=True)
class Case:
    service: str
    accident: str
    accident_time: int
    metrics: pd.DataFrame


def parse_case_name(name: str) -> tuple[str, str]:
    parts = name.split("_")
    if len(parts) != 4 or parts[0] not in SUPPORTED_DATASETS:
        raise ValueError(f"Wrong name: {name}")
    service = parts[1]
    accident = parts[2]
    return service, accident


def read_accident_time(case_path: Path) -> int:
    file = case_path / "inject_time.txt"
    text = file.read_text()
    return int(text)


def parse_column_name(column: str) -> tuple[str, str] | None:
    parts = column.split("_")
    if len(parts) != 2:
        if column != "time":
            warnings.warn(f"Unexpected column format: {column} (parts={parts})", stacklevel=2)
        return None
    service = parts[0]
    if service not in SERVICES:
        if service not in IGNORED_SERVICES:
            warnings.warn(f"Unknown service {service} in column {column}", stacklevel=2)
        return None
    raw_metric = parts[1]
    if raw_metric not in METRIC_NAMES:
        if raw_metric not in IGNORED_METRICS:
            warnings.warn(f"Unknown metric {raw_metric} in column {column}", stacklevel=2)
        return None
    metric = METRIC_NAMES[raw_metric]
    return service, metric


def load_metrics(case_path: Path) -> pd.DataFrame:
    file = case_path / "metrics.parquet"
    df = pd.read_parquet(file)

    new_names = {"time": "time"}
    for column in df.columns:
        new_column = parse_column_name(column)
        if new_column is not None:
            new_names[column] = f"{new_column[0]}_{new_column[1]}"

    df = df[list(new_names)]
    df = df.rename(columns=new_names)
    return df


def load_case(case_path: Path) -> Case:
    service, accident = parse_case_name(case_path.name)
    accident_time = read_accident_time(case_path)
    metrics = load_metrics(case_path)

    return Case(service, accident, accident_time, metrics)

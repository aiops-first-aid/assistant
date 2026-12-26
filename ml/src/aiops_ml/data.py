from dataclasses import dataclass

import pandas as pd

SUPPORTED_DATASETS = ("re1ob",)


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

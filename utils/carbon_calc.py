from datetime import datetime
from uuid import uuid4

import pandas as pd

from utils.hash_utils import sha256_hash


REQUIRED_COLUMNS = [
    "timestamp",
    "device_id",
    "device_type",
    "baseline_kwh",
    "actual_kwh",
    "temperature",
    "humidity",
    "pressure_diff",
]


def validate_energy_data(df: pd.DataFrame) -> list[str]:
    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    return missing


def prepare_energy_data(df: pd.DataFrame, emission_factor: float) -> pd.DataFrame:
    prepared = df.copy()
    prepared["timestamp"] = pd.to_datetime(prepared["timestamp"])

    numeric_columns = [
        "baseline_kwh",
        "actual_kwh",
        "temperature",
        "humidity",
        "pressure_diff",
    ]
    for column in numeric_columns:
        prepared[column] = pd.to_numeric(prepared[column], errors="coerce")

    prepared = prepared.dropna(subset=["timestamp", *numeric_columns])
    prepared = prepared.sort_values("timestamp")
    prepared["energy_saved_kwh"] = prepared["baseline_kwh"] - prepared["actual_kwh"]
    prepared["carbon_reduction_kg"] = prepared["energy_saved_kwh"] * emission_factor
    return prepared


def build_carbon_record(df: pd.DataFrame, project_name: str, emission_factor: float) -> dict:
    device_ids = sorted(df["device_id"].astype(str).unique().tolist())
    device_types = sorted(df["device_type"].astype(str).unique().tolist())

    core_data = {
        "project_name": project_name,
        "device_id": ",".join(device_ids),
        "device_type": ",".join(device_types),
        "period_start": df["timestamp"].min().isoformat(),
        "period_end": df["timestamp"].max().isoformat(),
        "total_baseline_kwh": round(float(df["baseline_kwh"].sum()), 4),
        "total_actual_kwh": round(float(df["actual_kwh"].sum()), 4),
        "total_energy_saved_kwh": round(float(df["energy_saved_kwh"].sum()), 4),
        "total_carbon_reduction_kg": round(float(df["carbon_reduction_kg"].sum()), 4),
        "emission_factor": round(float(emission_factor), 6),
    }

    return {
        "record_id": f"CARBON-{datetime.now().strftime('%Y%m%d')}-{uuid4().hex[:8].upper()}",
        **core_data,
        "data_hash": sha256_hash(core_data),
        "timestamp_created": datetime.now().isoformat(timespec="seconds"),
    }


def rebuild_record_hash(record: dict) -> str:
    core_fields = [
        "project_name",
        "device_id",
        "device_type",
        "period_start",
        "period_end",
        "total_baseline_kwh",
        "total_actual_kwh",
        "total_energy_saved_kwh",
        "total_carbon_reduction_kg",
        "emission_factor",
    ]
    core_data = {field: record[field] for field in core_fields}
    return sha256_hash(core_data)

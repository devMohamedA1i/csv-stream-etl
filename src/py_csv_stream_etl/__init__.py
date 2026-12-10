"""Constant-memory CSV/NDJSON ETL pipeline."""

from .core import (
    cast_value,
    read_csv_records,
    read_jsonl_records,
    run_etl,
    transform_records,
    write_csv_records,
    write_jsonl_records,
)

__version__ = "0.1.0"
__all__ = [
    "cast_value",
    "read_csv_records",
    "read_jsonl_records",
    "run_etl",
    "transform_records",
    "write_csv_records",
    "write_jsonl_records",
]

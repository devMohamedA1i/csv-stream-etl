"""Constant-memory CSV/NDJSON validation and transformation pipeline."""

from __future__ import annotations

import csv
import json
from pathlib import Path


def read_csv_records(path, delimiter=",", encoding="utf-8"):
    with Path(path).open(newline="", encoding=encoding) as handle:
        reader = csv.DictReader(handle, delimiter=delimiter)
        for row in reader:
            yield dict(row)


def read_jsonl_records(path, encoding="utf-8"):
    with Path(path).open(encoding=encoding) as handle:
        for line in handle:
            line = line.strip()
            if line:
                yield json.loads(line)


def cast_value(value, type_name):
    if value is None or value == "":
        return None
    if type_name == "int":
        return int(float(value)) if isinstance(value, str) and "." in value else int(value)
    if type_name == "float":
        return float(value)
    if type_name == "bool":
        if isinstance(value, bool):
            return value
        return str(value).lower() in {"true", "1", "yes", "y"}
    if type_name == "str":
        return str(value)
    raise ValueError(f"unknown cast type: {type_name}")


def transform_records(records, select=None, rename=None, where=None, casts=None):
    rename = rename or {}
    casts = casts or {}
    for record in records:
        item = {}
        for key, value in record.items():
            new_key = rename.get(key, key)
            item[new_key] = value
        if where:
            matched = True
            for key, expected in where.items():
                actual = item.get(key)
                if str(actual) != str(expected):
                    matched = False
                    break
            if not matched:
                continue
        for key, type_name in casts.items():
            if key in item:
                item[key] = cast_value(item[key], type_name)
        if select is not None:
            item = {key: item.get(key) for key in select}
        yield item


def write_csv_records(records, path, fieldnames=None, delimiter=","):
    count = 0
    with Path(path).open("w", newline="", encoding="utf-8") as handle:
        writer = None
        for record in records:
            if writer is None:
                fields = list(fieldnames or record.keys())
                writer = csv.DictWriter(handle, fieldnames=fields, delimiter=delimiter)
                writer.writeheader()
            writer.writerow(record)
            count += 1
    return count


def write_jsonl_records(records, path):
    count = 0
    with Path(path).open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            count += 1
    return count


def run_etl(
    input_path,
    output_path,
    input_format="csv",
    output_format="csv",
    select=None,
    rename=None,
    where=None,
    casts=None,
    delimiter=",",
):
    source = (
        read_csv_records(input_path, delimiter)
        if input_format == "csv"
        else read_jsonl_records(input_path)
    )
    transformed = transform_records(source, select=select, rename=rename, where=where, casts=casts)
    if output_format == "jsonl":
        return write_jsonl_records(transformed, output_path)
    return write_csv_records(transformed, output_path, fieldnames=select, delimiter=delimiter)

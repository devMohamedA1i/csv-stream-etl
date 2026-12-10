# py-csv-stream-etl

Constant-memory generator pipeline for validating, transforming, and writing huge CSV and NDJSON files.

Built in Python for FastAPI and modern backend engineering—production-ready, async-friendly, and tested offline without external services.

## Problem

Loading a large export into memory to rename a column or filter rows wastes RAM and can OOM. This ETL reads one record at a time and writes output incrementally.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Filter and cast a CSV:

```bash
py-csv-stream-etl users.csv users.jsonl --output-format jsonl --where active=true --cast id=int
```

3. Select and rename Papertrail-style fields:

```bash
py-csv-stream-etl users.csv clean.csv --select id,full_name --rename name=full_name
```

## Architecture

Readers are generators. `transform_records` applies rename, equality filters, type casts, and field selection per row. Writers stream CSV or NDJSON and return the row count without materializing the dataset.

## Usage

```python
from py_csv_stream_etl import read_csv_records, transform_records

rows = transform_records(read_csv_records("users.csv"), casts={"id": "int"})
for row in rows:
    print(row)
```

CLI flags: `--input-format {csv,jsonl}`, `--output-format {csv,jsonl}`, `--delimiter`, `--select`, repeated `--rename`, `--where`, and `--cast` assignments.

## License

Apache-2.0. See [LICENSE](LICENSE).

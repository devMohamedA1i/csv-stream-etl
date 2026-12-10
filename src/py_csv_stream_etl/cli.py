"""CLI for py-csv-stream-etl."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import run_etl


def _pairs(items):
    out = {}
    for item in items or []:
        if "=" not in item:
            raise ValueError(f"expected key=value, got {item}")
        key, value = item.split("=", 1)
        out[key] = value
    return out


def build_parser():
    p = argparse.ArgumentParser(
        prog="py-csv-stream-etl",
        description="Stream CSV/NDJSON through select, rename, filter, and cast stages.",
    )
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--input-format", choices=["csv", "jsonl"], default="csv")
    p.add_argument("--output-format", choices=["csv", "jsonl"], default="csv")
    p.add_argument("--delimiter", default=",")
    p.add_argument("--select", help="comma-separated fields to keep and order")
    p.add_argument("--rename", action="append", default=[], help="rename assignment old=new")
    p.add_argument("--where", action="append", default=[], help="filter assignment field=value")
    p.add_argument(
        "--cast", action="append", default=[], help="cast assignment field=int|float|bool|str"
    )
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        select = [x.strip() for x in args.select.split(",") if x.strip()] if args.select else None
        count = run_etl(
            args.input,
            args.output,
            input_format=args.input_format,
            output_format=args.output_format,
            select=select,
            rename=_pairs(args.rename),
            where=_pairs(args.where),
            casts=_pairs(args.cast),
            delimiter=args.delimiter,
        )
        print(json.dumps({"rows": count, "output": str(args.output)}))
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

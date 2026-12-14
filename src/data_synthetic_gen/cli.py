"""CLI for data-synthetic-gen."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import generate_records


def build_parser():
    p = argparse.ArgumentParser(
        prog="data-synthetic-gen",
        description="Generate deterministic synthetic records from JSON Schema.",
    )
    p.add_argument("--schema", type=Path, required=True)
    p.add_argument("--count", type=int, default=10)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--output", "-o", type=Path)
    p.add_argument("--format", choices=["jsonl", "json"], default="jsonl")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        schema = json.loads(args.schema.read_text(encoding="utf-8"))
        records = generate_records(schema, count=args.count, seed=args.seed)
        if args.format == "json":
            text = json.dumps(records, indent=2)
        else:
            text = "".join(json.dumps(r, sort_keys=True) + "\n" for r in records)
        if args.output:
            args.output.write_text(text, encoding="utf-8")
            print(f"wrote {len(records)} records to {args.output}")
        else:
            sys.stdout.write(text if text.endswith("\n") else text + "\n")
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

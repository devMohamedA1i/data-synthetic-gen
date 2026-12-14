# data-synthetic-gen

Deterministic seeded synthetic dataset generator driven by JSON Schema, with ranges, weighted enums, formats, and normal distributions. Built with Python for data pipelines, data quality, and analytics, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Tests and demos need realistic data that is safe to share. This generator builds records from a JSON Schema subset and always reproduces the same dataset for a given seed.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Generate 100 seeded rows:

```bash
data-synthetic-gen --schema schema.json --count 100 --seed 42 --output data.jsonl
```

3. Or emit a JSON array:

```bash
data-synthetic-gen --schema schema.json --count 10 --format json
```

## Architecture

Supported: string formats (email/date/uuid/digits), integer/number ranges and clamped normal distributions, weighted enums, booleans with probability, arrays, and nested objects with required/optional fields. A single `random.Random(seed)` drives everything.

## Usage

```python
from data_synthetic_gen import generate_records

rows = generate_records(schema, count=100, seed=42)
print(rows[0])
```

CLI flags: `--schema PATH` (required), `--count`, `--seed`, `--output/-o`, and `--format {jsonl,json}`.

## License

Apache-2.0. See [LICENSE](LICENSE).

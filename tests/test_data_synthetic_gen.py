import json

from data_synthetic_gen import generate_records
from data_synthetic_gen.cli import main

SCHEMA = {
    "type": "object",
    "required": ["id", "email", "score", "plan"],
    "properties": {
        "id": {"type": "integer", "minimum": 1, "maximum": 100000},
        "email": {"type": "string", "format": "email"},
        "score": {"type": "number", "minimum": 0, "maximum": 1},
        "plan": {"type": "string", "enum": ["free", "pro", "team"], "weights": [6, 3, 1]},
        "active": {"type": "boolean", "probability": 0.9},
    },
}


def test_deterministic_and_valid():
    first = generate_records(SCHEMA, count=20, seed=7)
    second = generate_records(SCHEMA, count=20, seed=7)
    assert first == second
    for row in first:
        assert "@example.com" in row["email"]
        assert 0 <= row["score"] <= 1
        assert row["plan"] in {"free", "pro", "team"}


def test_cli(tmp_path, capsys):
    schema = tmp_path / "schema.json"
    schema.write_text(json.dumps(SCHEMA))
    assert main(["--schema", str(schema), "--count", "3", "--seed", "1"]) == 0
    assert len(capsys.readouterr().out.strip().splitlines()) == 3

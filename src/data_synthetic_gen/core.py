"""Deterministic synthetic data generation from JSON Schema subsets."""

from __future__ import annotations

import random
import string

WORDS = [
    "alpha",
    "bravo",
    "cedar",
    "delta",
    "ember",
    "fjord",
    "garnet",
    "harbor",
    "indigo",
    "juniper",
    "kepler",
    "lumen",
    "mesa",
    "north",
    "onyx",
    "pepper",
    "quartz",
    "rowan",
    "sierra",
    "tundra",
]


def _string(schema, rng):
    fmt = schema.get("format")
    if fmt == "email":
        return f"{rng.choice(WORDS)}{rng.randint(1, 99)}@example.com"
    if fmt == "date":
        return f"{rng.randint(2020, 2025)}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}"
    if fmt == "uuid":
        hexpart = "".join(rng.choices("0123456789abcdef", k=32))
        return f"{hexpart[:8]}-{hexpart[8:12]}-{hexpart[12:16]}-{hexpart[16:20]}-{hexpart[20:]}"
    length = int(schema.get("minLength", 4))
    if schema.get("pattern") == "digits":
        return "".join(rng.choices(string.digits, k=length))
    size = rng.randint(length, max(length, int(schema.get("maxLength", length + 8))))
    return "".join(rng.choices(string.ascii_lowercase + " ", k=size)).strip() or "x"


def _number(schema, rng, integer):
    low = schema.get("minimum")
    high = schema.get("maximum")
    if schema.get("distribution") == "normal":
        mean = float(schema.get("mean", 0))
        std = float(schema.get("stddev", 1))
        value = rng.gauss(mean, std)
        if low is not None:
            value = max(float(low), value)
        if high is not None:
            value = min(float(high), value)
    else:
        lo = float(low) if low is not None else (0 if integer else 0.0)
        hi = float(high) if high is not None else (100 if integer else 100.0)
        value = rng.uniform(lo, hi)
    return int(round(value)) if integer else round(value, 4)


def generate_value(schema, rng):
    if "enum" in schema:
        weights = schema.get("weights")
        if weights and len(weights) == len(schema["enum"]):
            return rng.choices(schema["enum"], weights=weights)[0]
        return rng.choice(schema["enum"])
    kind = schema.get("type", "string")
    if kind == "string":
        return _string(schema, rng)
    if kind == "integer":
        return _number(schema, rng, True)
    if kind == "number":
        return _number(schema, rng, False)
    if kind == "boolean":
        return rng.random() < float(schema.get("probability", 0.5))
    if kind == "array":
        count = rng.randint(int(schema.get("minItems", 1)), max(1, int(schema.get("maxItems", 3))))
        return [generate_value(schema.get("items", {}), rng) for _ in range(count)]
    if kind == "object":
        props = schema.get("properties") or {}
        required = set(schema.get("required") or [])
        out = {}
        for name, sub in props.items():
            if name in required or rng.random() < 0.85:
                out[name] = generate_value(sub, rng)
        return out
    return None


def generate_records(schema, count=10, seed=42):
    rng = random.Random(seed)
    return [generate_value(schema, rng) for _ in range(int(count))]

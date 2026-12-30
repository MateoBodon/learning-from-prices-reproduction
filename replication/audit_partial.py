#!/usr/bin/env python3
"""Independent exact audit of the published partial-map grid and sweep.

No production imports, parity shortcut or floating-point classifications.
The direct map's zero-state substitution is followed by one update at K=1.
See docs/PARTIAL_ORBIT.md for derivation and the scope of this check.
"""

from __future__ import annotations

import json
from collections import Counter
from fractions import Fraction as F
from math import lcm
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HORIZONS = (1, 2, 3, 5, 10, 20, 50, 99, 100, 200, 500, 1000)
BANDS = {"0.05": 20, "0.01": 100, "0.001": 1000, "0.0001": 10000}
REPORTED = (1, 2, 3, 10, 99, 100)
NEVER = "NOT_ATTAINED_BY_1000"


def scan(a: F, b: F, c: F, h: F) -> dict:
    """Iterate reciprocal loading and q/loading, retaining integer coordinates."""
    beta = a / (a + b)
    ratio = -2 * b / h
    gain = a / (a + b + c * ratio**2)
    scale = h * (1 - gain) * beta
    intercept = (h * (1 - gain) + (1 - h) * (1 - beta)) / scale
    slope = (1 - h) * (1 - beta) * gain / scale
    n, d = slope.as_integer_ratio()
    initial = (1 - (1 - h) * beta) / (h * beta)
    # The price vector is (r-p, p, u, z)/r.  A common multiplier avoids
    # fraction reductions even at K=1000. The initial vector is the proxy.
    p = lcm(initial.denominator, ratio.denominator, intercept.denominator)
    r, u, z = int(initial * p), 0, int(ratio * p)
    offset = int(intercept * p) * d
    # Fixed point from the stationary affine system in r/p and u/p.
    R, P, U, Z = offset, (d + n) * p, -n * z, (d + n) * z
    norm = max(abs(R - P), P, abs(U), abs(Z))
    boundary_den = (d + n) * r - R
    stable = n < d
    regime = "STABLE" if stable else ("BOUNDARY" if n == d else "UNSTABLE")
    last_outside = [0, 0, 0, 0]
    agreements = {}
    for k in range(1, 1001):
        r, u = offset - n * r, -n * (u + z)
        p, z, offset = d * p, d * z, d * offset
        if r == 0:
            return {"pole_k": k}
        # p0 and ps have equal absolute errors.  Compare by cross products.
        error = max(abs(p * R - P * r), abs(u * R - U * r), abs(z * R - Z * r))
        reference = abs(r) * norm
        for j, inv_band in enumerate(BANDS.values()):
            if error * inv_band > reference:
                last_outside[j] = k
        if k in REPORTED:
            agreements[str(k)] = {
                label: (error * inv_band <= reference) == stable
                for label, inv_band in BANDS.items()
            }
    limiting = "NO_LIMITING_OBJECT_RESOLVED_BY_1000"
    if stable and error * 20 <= reference:
        limiting = "NONZERO_FIXED_POINT"
    elif n > d:
        # Boundary vector (1, 0, -U/boundary_den, 0).
        distance = max(
            abs(p * boundary_den), abs(z * boundary_den), abs(u * boundary_den + U * r)
        )
        if 20 * distance * R <= reference * abs(boundary_den):
            limiting = "SINGULAR_BOUNDARY_LIMIT"
    return {
        "epsilon": f"{n}/{d}",
        "asymptotic": regime,
        "finite_horizon_limiting_object_at_k1000": limiting,
        "persistent_entry": {
            label: next((k for k in HORIZONS if k > last), NEVER)
            for label, last in zip(BANDS, last_outside, strict=True)
        },
        "agreement": agreements,
    }


def design(grid: bool):
    """Enumerate independently of the result files, including every identifier."""
    a = F(4, 25)
    if not grid:
        for m in range(1, 101):
            yield (m,), (a, F(3, 25), F(1, 10), F(m, 100))
        return
    for i in range(-4, 5):
        for j in range(-4, 5):
            for m in range(1, 101):
                yield (i, j, m), (a, a * F(2) ** i, a * F(2) ** j, F(m, 100))


def read_table(path: Path) -> dict:
    """Reject ambiguous input before json.loads can keep only the last value."""
    def unique(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError(f"Duplicate JSON key in {path.name}")
        return obj

    def reject(token):
        raise ValueError(f"Invalid JSON number {token} in {path.name}")

    return json.loads(path.read_bytes(), object_pairs_hook=unique, parse_constant=reject)


def same_decision(expected, reported) -> bool:
    """Update 1 is an integer. A flag of true must never stand in for it."""
    if type(expected) is not type(reported):
        return False
    if isinstance(expected, dict):
        return expected.keys() == reported.keys() and all(
            same_decision(value, reported[name]) for name, value in expected.items()
        )
    return expected == reported


def fraction_record(value: F) -> dict:
    n, d = value.as_integer_ratio()
    return {"numerator": n, "denominator": d, "rational": f"{n}/{d}", "decimal": float(value)}


def check_summary(stability: dict) -> None:
    """Preserve the reported totals for both designs, including zero counts."""
    sweep = stability.get("source_sweep")
    if not isinstance(sweep, dict):
        raise ValueError("Missing source sweep")
    for name, data, stable, unstable in (
        ("grid", stability, 6267, 1833), ("sweep", sweep, 61, 39)
    ):
        counts = {"STABLE": stable, "UNSTABLE": unstable, "BOUNDARY": 0}
        limits = {"NONZERO_FIXED_POINT": stable, "SINGULAR_BOUNDARY_LIMIT": unstable}
        if not same_decision(counts, data.get("counts")):
            raise ValueError(f"Incorrect stability counts in {name}")
        if not same_decision(limits, data.get("finite_horizon_limiting_objects_at_k1000")):
            raise ValueError(f"Incorrect limiting objects in {name}")
    params = {"a": F(4, 25), "b": F(3, 25), "c": F(1, 10)}
    expected = {key: fraction_record(value) for key, value in params.items()}
    if not same_decision(expected, sweep.get("parameters")):
        raise ValueError("Incorrect source sweep parameters")


def audit_surface(cells: list[dict], grid: bool) -> dict:
    fields = ("i", "j", "phi_index") if grid else ("phi_index",)
    index = {}
    for row in cells:
        if not isinstance(row, dict):
            raise ValueError("Expected one object per parameter setting")
        key = tuple(row.get(field) for field in fields)
        if any(type(v) is not int for v in key):
            raise ValueError(f"Expected integer parameter identifiers: {key}")
        if key in index:
            raise ValueError(f"Duplicate parameter identifier: {key}")
        index[key] = row
    counts = Counter()
    for key, params in design(grid):
        if key not in index:
            raise ValueError(f"Missing parameter identifier: {key}")
        observed = index.pop(key)
        checked = scan(*params)
        if "pole_k" in checked:
            raise ValueError((key, "unexpected pole", checked["pole_k"]))
        for field, expected in checked.items():
            value = observed.get(field)
            if field == "epsilon":
                expected = fraction_record(F(expected))
            if not same_decision(expected, value):
                raise ValueError(
                    (key, field, "independent", expected, "reported", value)
                )
        counts[checked["asymptotic"]] += 1
    if index:
        raise ValueError("unexpected parameter identifier")
    return {
        "cells": len(cells),
        "integer_updates": len(cells) * 1000,
        "band_decisions": len(cells) * len(BANDS),
        "horizon_agreements": len(cells) * len(BANDS) * len(REPORTED),
        "counts": dict(counts),
    }


def audit(stability: dict) -> dict:
    if not isinstance(stability, dict):
        raise ValueError("Expected a grid object")
    check_summary(stability)
    return {
        "grid": audit_surface(stability["cells"], True),
        "sweep": audit_surface(stability["source_sweep"]["cells"], False),
        "status": "PASS",
    }


if __name__ == "__main__":
    grid = ROOT / "results" / "stability_grid.json"
    try:
        result = audit(read_table(grid))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(f"Cannot verify {grid.name}: {exc}") from exc
    print(json.dumps(result, indent=2, sort_keys=True))

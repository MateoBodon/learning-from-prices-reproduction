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


def audit_surface(cells: list[dict], grid: bool) -> dict:
    fields = ("i", "j", "phi_index") if grid else ("phi_index",)
    index = {tuple(row[f] for f in fields): row for row in cells}
    if len(index) != len(cells):
        raise ValueError("duplicate parameter identifier")
    counts = Counter()
    for key, params in design(grid):
        observed = index.pop(key)
        checked = scan(*params)
        if "pole_k" in checked:
            raise ValueError((key, "unexpected pole", checked["pole_k"]))
        for field, expected in checked.items():
            value = (
                observed[field]["rational"] if field == "epsilon" else observed[field]
            )
            if expected != value:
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
    return {
        "grid": audit_surface(stability["cells"], True),
        "sweep": audit_surface(stability["source_sweep"]["cells"], False),
        "status": "PASS",
    }


if __name__ == "__main__":
    data = json.loads((ROOT / "results" / "stability_grid.json").read_text())
    print(json.dumps(audit(data), indent=2, sort_keys=True))

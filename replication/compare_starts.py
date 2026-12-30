#!/usr/bin/env python3
"""Compare the first qualifying update with the twelve published starts.

Run from the repository root with Python 3.12 and its standard library.
The calculation reconstructs both paths on the stable settings. The JSON
tables record only the first listed start. Supply --original to check
those starts against v1.0.2 as well as the current release. After a
rebuild, --corrected can point to a separate copy of the published grid.

See docs/PARTIAL_ORBIT.md for the zero start, the parity argument and
the error ratio after shifting the original path by one update.
Codex wrote this comparison for the numerical reproduction.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import lcm
from pathlib import Path
from typing import NamedTuple

ORIGINAL = "9e9612c7c3fb0918271c556b0a20216bd621d52632d69c9f4b713c69c2e9d0de"
CORRECTED = "54410e233b3dba951667b5e7ba864e95b34344ee9beb9147fcedb54e959cf680"
STARTS = (1, 2, 3, 5, 10, 20, 50, 99, 100, 200, 500, 1000)
BANDS = {"0.05": 20, "0.01": 100, "0.001": 1000, "0.0001": 10000}
NEVER = "NOT_ATTAINED_BY_1000"


class Comparison(NamedTuple):
    starts: dict[str, tuple[int | None, int | None]]
    factor: F | None
    first_pass: dict[str, tuple[int | None, int | None]]


def integers(*values):
    """Clear one common denominator without changing any ratios."""
    scale = lcm(*(v.denominator for v in values))
    return tuple(int(scale * v) for v in values)


def update(rule, state):
    """The vector of four weights is (r-s, s, q, p)/r."""
    J, T, L = rule
    r, s, q, p = state
    return J * s - L * r, T * s, -L * (q + p), T * p


def first_starts(rule, state, fixed, stop):
    """Record each first pass and the update after the last strict violation."""
    R, S, Q, P = fixed
    norm = max(abs(R - S), S, abs(Q), abs(P))
    last = dict.fromkeys(BANDS, 0)
    first_pass = {}
    previous_pass = False
    for k in range(1, stop + 1):
        r, s, q, p = state
        if r <= 0:
            raise ValueError(f"Nonpositive denominator on a stable path at {k}")
        # The first two coordinates have equal absolute errors.
        error = max(abs(s * R - r * S), abs(q * R - r * Q), abs(p * R - r * P))
        reference = r * norm
        passed = True
        for band, reciprocal in BANDS.items():
            if error * reciprocal > reference:
                last[band] = k
                passed = False
            else:
                first_pass.setdefault(band, k)
        # On stable paths each parity's errors decrease separately.
        # Two consecutive passes cover both parities for every limit.
        if passed and previous_pass:
            break
        previous_pass = passed
        state = update(rule, state)
    starts = {band: k + 1 if k < stop else None for band, k in last.items()}
    return starts, first_pass


def shift_factor(signal, supply, first_supply, z, e):
    """Compare the old error one update later with the corrected error.

    All errors vanish at e = 0. In that case there is no ratio to report.
    """
    if not e:
        return None
    delta = e * (1 - signal)
    other = delta * signal * max(1, abs(z))
    old = (first_supply - supply) * (1 + delta)
    new = supply * (1 + delta)
    return max(other, old) / max(other, new)


def compare(b: F, c: F, h: F, stop: int = 1000):
    """Reconstruct v1.0.2 and the corrected path. Skip unstable settings."""
    if stop < 1:
        raise ValueError("The cutoff must include at least one update")
    a = F(4, 25)
    beta = a / (a + b)
    z = -2 * b / h  # Last coefficient divided by the signal weight.
    gain = a / (a + b + c * z**2)

    # In the direct update, the signal weight s becomes T*s/(J*s-L).
    # The reciprocal signal and the supply-to-signal ratio both have
    # slope -L/T. In the derivation in PARTIAL_ORBIT.md, J/T = B and L/T = e.
    J = h * (1 - gain) + (1 - h) * (1 - beta)
    T = h * (1 - gain) * beta
    L = (1 - h) * (1 - beta) * gain
    if L >= T:
        return None
    rule = integers(J, T, L)
    signal = (T + L) / J
    supply = -z * L / J
    fixed = integers(1, signal, supply, z * signal)

    # The update from zero first substitutes a proxy. The earlier formula
    # kept the proxy signal but took expected supply from the first output.
    # Using this mixed row as the first output reproduces v1.0.2 because
    # both affine deviations are multiplied by -L/T on each later update.
    s0 = h * beta / (1 - (1 - h) * beta)
    proxy = integers(1, s0, 0, z * s0)
    corrected = update(rule, proxy)
    q1 = F(corrected[2], corrected[0])
    original = integers(1, s0, q1, z * s0)
    old, old_pass = first_starts(rule, original, fixed, stop)
    new, new_pass = first_starts(rule, corrected, fixed, stop)
    pairs = {band: (old[band], new[band]) for band in BANDS}
    factor = shift_factor(signal, supply, q1, z, L / T)
    for band, (before, after) in pairs.items():
        where = f"b={b}, c={c}, h={h}, limit={band}, cutoff={stop}"
        # Only an isolated pass on the last, odd update can be lost.
        if before is not None and after is None:
            if before != stop or stop % 2 == 0:
                raise ValueError(f"A qualifying start disappeared at {where}")
        if before is None or after is None:
            continue
        if after > before:
            raise ValueError(f"A stable start moved later at {where}")
        if factor is None:
            if (before, after) != (1, 1):
                raise ValueError(f"Expected the fixed point at {where}")
        elif factor <= 1 and before - after > 1:
            raise ValueError(f"The shift predicts a gain of at most one at {where}")
        elif factor >= 1 and before > 1 and before == after:
            raise ValueError(f"The shift predicts an earlier start at {where}")
    passes = {band: (old_pass.get(band), new_pass.get(band)) for band in BANDS}
    return Comparison(pairs, factor, passes)


def calculate():
    cells = {}
    for i, j in product(range(-4, 5), repeat=2):
        b, c = F(4, 25) * F(2) ** i, F(4, 25) * F(2) ** j
        for m in range(1, 101):
            cells[i, j, m] = compare(b, c, F(m, 100))
    for m in range(1, 101):
        cells[None, None, m] = compare(F(3, 25), F(1, 10), F(m, 100))
    return cells


def listed(k):
    return NEVER if k is None else next(start for start in STARTS if start >= k)


def reference(path: Path, digest: str, option: str) -> bytes:
    """Read once. Verify the exact input before starting either calculation."""
    label = f"{option} {path}"
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise ValueError(f"Cannot read {label} ({exc.strerror}).") from exc
    if hashlib.sha256(raw).hexdigest() != digest:
        hint = (
            "Use --corrected with a clean copy of the published grid. "
            "To check your rebuild instead, run make audit-partial."
            if option == "--corrected"
            else "Use --original with the unmodified v1.0.2 grid."
        )
        raise ValueError(f"Published file mismatch for {label}. {hint} See ENVIRONMENT.md.")
    return raw


def verify(cells, raw, path, column):
    table = json.loads(raw)
    seen = set()
    for group in (table["cells"], table["source_sweep"]["cells"]):
        for row in group:
            key = row.get("i"), row.get("j"), row["phi_index"]
            if key not in cells or key in seen:
                raise ValueError(f"Unexpected or repeated setting {key} in {path}")
            seen.add(key)
            cell = cells[key]
            expected = "UNSTABLE" if cell is None else "STABLE"
            if row["asymptotic"] != expected:
                raise ValueError(f"Stability disagrees at {key} in {path}")
            if cell is not None:
                for band, pair in cell.starts.items():
                    if listed(pair[column]) != row["persistent_entry"][band]:
                        raise ValueError(f"Listed start disagrees at {key}, limit {band} in {path}")
    if len(seen) != len(cells):
        raise ValueError(f"Missing settings in {path}")


def report(name, group):
    stable = [cell for cell in group if cell is not None]
    print(f"\n{name}    {len(stable):,} stable settings out of {len(group):,}")
    print("Limit       Pairs    Changed    On list    Hidden     New    Both miss")
    counts = {band: Counter() for band in BANDS}
    changed_settings = listed_settings = large_gains = hidden_one = 0
    for cell in stable:
        changed = visible = False
        for band, (old, new) in cell.starts.items():
            moved = old != new
            shown = listed(old) != listed(new)
            changed |= moved
            visible |= shown
            if old is not None and new is not None:
                large_gains += old - new > 1
                hidden_one += old - new == 1 and not shown
            counts[band].update(
                pairs=1,
                changed=moved,
                listed=shown,
                hidden=moved and not shown,
                new=old is None and new is not None,
                neither=old is None and new is None,
            )
        changed_settings += changed
        listed_settings += visible
    counts["Total"] = sum(counts.values(), Counter())
    for band, n in counts.items():
        label = "Total" if band == "Total" else f"{100 / BANDS[band]:g}%"
        print(
            f"{label:<7}{n['pairs']:>10,}{n['changed']:>11,}{n['listed']:>11,}"
            f"{n['hidden']:>10,}{n['new']:>8,}{n['neither']:>13,}"
        )
    total = counts["Total"]
    matches = total["pairs"] - total["listed"] - total["neither"]
    print(f"Of {matches:,} matching listed starts, {total['hidden']:,} hide a change.")
    print(f"Of those hidden changes, {hidden_one:,} move the start forward by one update.")
    print(f"In {large_gains:,} comparisons both paths qualify and the gain exceeds one update.")
    print(
        f"At least one start changed in {changed_settings:,} settings. "
        f"The list shows a change in {listed_settings:,}."
    )


def export(cells, path):
    with path.open("x", encoding="utf-8", newline="") as file:
        out = csv.writer(file, lineterminator="\n")
        out.writerow(
            ("design", "h_percent", "i", "j", "band", "old", "new",
             "old_listed", "new_listed", "shift_factor", "old_first_pass", "new_first_pass")
        )
        for (i, j, m), cell in cells.items():
            if cell is None:
                continue
            design = "sweep" if i is None else "grid"
            for band, (old, new) in cell.starts.items():
                out.writerow(
                    (design, m, i, j, band, old or NEVER, new or NEVER,
                     listed(old), listed(new), cell.factor,
                     *(k or NEVER for k in cell.first_pass[band]))
                )


def main():
    parser = argparse.ArgumentParser(
        description="Compare exact and listed starts through update 1,000."
    )
    parser.add_argument(
        "--corrected", type=Path, default=Path("results/stability_grid.json"),
        help="published corrected grid (default: %(default)s)",
    )
    parser.add_argument(
        "--original", type=Path, help="also verify the v1.0.2 stability_grid.json"
    )
    parser.add_argument("--csv", type=Path, help="create a new CSV with every stable comparison")
    args = parser.parse_args()
    corrected = reference(args.corrected, CORRECTED, "--corrected")
    original = reference(args.original, ORIGINAL, "--original") if args.original else None
    cells = calculate()
    verify(cells, corrected, args.corrected, 1)
    if original is not None:
        verify(cells, original, args.original, 0)
    if args.csv:
        export(cells, args.csv)
    print(f"Published corrected grid: {args.corrected}")
    if args.original:
        print(f"Published v1.0.2 grid: {args.original}")
    print("First listed starts agree for every stable setting in the reference files above.")
    print("Changes include both earlier starts and cases where only the corrected rule qualifies (New).")
    print("A change is hidden if both paths give the same answer on the published list.")
    report("Grid", [v for (i, j, m), v in cells.items() if i is not None])
    report("Separate sweep", [v for (i, j, m), v in cells.items() if i is None])
    example = cells[2, -2, 36]
    old, new = example.starts["0.01"]
    old_hit, new_hit = example.first_pass["0.01"]
    if listed(old) != listed(new):
        raise ValueError("The two listed starts in the worked example disagree")
    print("\nWith 36% informed, i = 2 and j = -2, the first pass at 1% moved")
    print(f"from {old_hit} to {new_hit}. The unbroken run starts at {old} and {new}, respectively.")
    print(f"Both versions list {listed(new):,}. At update k+1 the original error is")
    print(f"{float(example.factor):.2f} times the corrected error at k.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        raise SystemExit(str(exc)) from exc

#!/usr/bin/env python3
"""Render the four reported figures and four supporting tables.

Tables 2 and 3 are assembled from exact formulas and generated result files.
Table 1 is assembled from the separately labeled source-custody record; those
recorded source checks are not rerun by this repository.
"""

from __future__ import annotations

import csv
import json
import sys
from fractions import Fraction as F
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_analysis as ra

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
TAB = ROOT / "tables"
FIG.mkdir(exist_ok=True)
TAB.mkdir(exist_ok=True)
mpl.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 12,
        "axes.labelsize": 12,
        "legend.fontsize": 11,
        "figure.dpi": 160,
        "savefig.dpi": 300,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "pdf.fonttype": 42,
    }
)
BLUE = "#1d4ed8"
RED = "#b91c1c"
GOLD = "#b45309"
GREEN = "#047857"
GRAY = "#64748b"
FIGURE_TITLES = {
    "Fig1_stability_regions": "Local instability by signal and noise variance",
    "Fig2_finite_iteration_error": "Relative coefficient error at six updates",
    "Fig3_pole_geometry": "Pole geometry",
    "Fig4_private_map_paths": "Private information and the weight on expected supply",
}


def save(fig, name, *, png_level=6):
    fig.tight_layout()
    fig.savefig(
        FIG / f"{name}.pdf",
        bbox_inches="tight",
        metadata={
            "Title": FIGURE_TITLES[name],
            "Subject": "Figure generated for the learning-from-prices analysis",
        },
    )
    fig.savefig(
        FIG / f"{name}.png",
        bbox_inches="tight",
        pil_kwargs={"compress_level": png_level},
    )
    plt.close(fig)


def figure1():
    sys.set_int_max_str_digits(0)
    d = json.load(open(ROOT / "results/stability_grid.json"))
    z = np.zeros((9, 9), int)
    for r in d["cells"]:
        if r["asymptotic"] == "UNSTABLE":
            z[r["j"] + 4, r["i"] + 4] += 1
    fig, ax = plt.subplots(figsize=(5.4, 5.2))
    im = ax.imshow(z, origin="lower", cmap="Blues", vmin=0, vmax=50)
    for y in range(9):
        for x in range(9):
            red, green, blue, _ = im.cmap(im.norm(z[y, x]))
            luminance = 0.2126 * red + 0.7152 * green + 0.0722 * blue
            ax.text(
                x,
                y,
                str(z[y, x]),
                ha="center",
                va="center",
                fontsize=12,
                color="white" if luminance < 0.49 else "#101b30",
            )
    ax.set_xticks(range(9), range(-4, 5))
    ax.set_yticks(range(9), range(-4, 5))
    ax.set_xlabel(r"Signal variance exponent $i$")
    ax.set_ylabel(r"Noise variance exponent $j$")
    ax.set_title("Unstable settings out of 100", fontsize=13, pad=11)
    save(fig, "Fig1_stability_regions")


def figure2():
    d = json.load(open(ROOT / "results/stability_grid.json"))
    sweep = d["source_sweep"]
    cells = sweep["cells"]
    phis = np.array([row["phi_index"] for row in cells]) / 100
    # The multiplier has magnitude greater than one precisely when
    # (h - 1/4)^2 < 1/16 - A^2 b c / 2. The curves use whole percentages.
    b, c = (F(sweep["parameters"][key]["rational"]) for key in ("b", "c"))
    radius_squared = F(1, 16) - ra.A**2 * b * c / 2
    for row in cells:
        unstable = (F(row["phi_index"], 100) - F(1, 4)) ** 2 < radius_squared
        if unstable != (row["asymptotic"] == "UNSTABLE"):
            raise ValueError("Figure 2 shading disagrees with the source sweep")
    radius = np.sqrt(float(radius_squared))
    ks = [1, 2, 3, 10, 99, 100]
    colors = [RED, "#7c3aed", GOLD, GREEN, BLUE, GRAY]
    styles = ["-", "--", "-.", ":", (0, (5, 1)), (0, (3, 1, 1, 1))]
    markers = ["o", "s", "^", "D", "v", "P"]
    fig, ax = plt.subplots(figsize=(5.95, 5.25))
    for k, col, style, marker in zip(ks, colors, styles, markers):
        vals = [
            10 ** row["errors"][str(k)]["log10_absolute"]
            if row["errors"][str(k)]["log10_absolute"] is not None
            else 1e-18
            for row in cells
        ]
        ax.plot(
            phis,
            np.maximum(vals, 1e-18),
            label=f"K = {k}",
            color=col,
            ls=style,
            lw=1.55,
            marker=marker,
            markevery=10,
            ms=3.2,
        )
    ax.axvspan(0.25 - radius, 0.25 + radius, color=RED, alpha=0.09)
    ax.text(
        0.25,
        5e2,
        "Locally unstable",
        color=RED,
        fontsize=11,
        ha="center",
    )
    ax.axvline(0.60, color=GREEN, ls="--", lw=1.2)
    ax.text(0.62, 5e2, r"Benchmark $h=0.60$", color=GREEN, fontsize=11)
    ax.set_yscale("log")
    ax.set_ylim(1e-18, 1e4)
    ax.set_xlabel(r"Share of informed traders $h$")
    ax.set_ylabel(r"Relative coefficient error (floor $10^{-18}$)")
    ax.set_axisbelow(True)
    ax.yaxis.grid(True, linewidth=0.5, color="#dfe5ed")
    ax.legend(ncol=3, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.01))
    save(fig, "Fig2_finite_iteration_error")


def figure3():
    t = F(152, 125)
    fig, axs = plt.subplots(
        2, 1, figsize=(5.6, 7.7), gridspec_kw={"height_ratios": [1.2, 1]}
    )
    ax = axs[0]
    ax.set_title(r"$w'=-w/t,\quad t=1.216$", loc="left", fontsize=12)
    xs = np.array([-5.4, 2.65])
    ax.plot(xs, -xs / float(t), color=BLUE, lw=1.9)
    ax.axhline(0, color="#cbd5e1", lw=0.8, zorder=0)
    ax.axvline(0, color="#cbd5e1", lw=0.8, zorder=0)

    # At -t the next y is undefined. At 1 the current y is not finite.
    for x, label, color, style in [
        (-t, "Pole\n" + r"$w=-t$", RED, "--"),
        (1, "No finite " + r"$y$" + "\n" + r"$w=1$", "#475569", ":"),
    ]:
        ax.axvline(float(x), ymax=0.78, color=color, ls=style, lw=1.3)
        ax.text(
            float(x), 3.32, label, ha="center", va="bottom", color=color, fontsize=11
        )
        ax.scatter(
            [float(x)],
            [float(-x / t)],
            s=52,
            facecolors="white",
            edgecolors=color,
            lw=1.5,
            zorder=4,
        )

    for j in range(1, 5):
        x = (-t) ** (j + 1)
        point = float(x), float(-x / t)
        ax.scatter(*point, s=250, color=GOLD, lw=0, zorder=4)
        ax.text(
            *point,
            str(j),
            ha="center",
            va="center",
            color="white",
            fontweight="bold",
            fontsize=11,
            zorder=5,
        )
    ax.text(
        -5.1,
        -1.75,
        "Numbers count\nupdates to the pole.",
        color="#92400e",
        fontsize=11,
    )
    ax.set_xlim(*xs)
    ax.set_ylim(-2.35, 4.6)
    ax.set_xlabel(r"Current coordinate $w$")
    ax.set_ylabel(r"Next coordinate $w'$")

    ax = axs[1]
    start = F(-250, 581)
    ax.set_title(r"Starting value  $w_0=-250/581$", loc="left", fontsize=12)
    steps = range(21)
    for factor, col, style, marker in [
        (F(41, 50), RED, "-.", "^"),
        (F(1), GOLD, "--", "s"),
        (t, BLUE, "-", "o"),
    ]:
        path = [start * (-1 / factor) ** k for k in steps]
        if any(w in (1, -factor) for w in path):
            raise ValueError("The scalar path reaches an excluded point.")
        ax.plot(
            steps,
            [float(abs(w)) for w in path],
            marker=marker,
            ms=3,
            lw=1.5,
            ls=style,
            color=col,
        )
    ax.set_yscale("log")
    ax.set_xlabel(r"Update $K$")
    ax.set_xticks([0, 5, 10, 15, 20])
    ax.set_ylabel(r"Magnitude $|w_K|$")
    for x, y, name, color in [
        (1, 7, r"$t=0.82$   Expansion", RED),
        (10, 0.74, r"$t=1$   Two-cycle", "#92400e"),
        (1, 0.026, r"$t=1.216$   Contraction", BLUE),
    ]:
        ax.text(x, y, name, fontsize=11, color=color, va="center")
    # Pin the lossless encoding. Default compression gave a text match in IDAT.
    save(fig, "Fig3_pole_geometry", png_level=9)


def figure4():
    pp = ra.private_float_path(True)[:20]
    lp = ra.private_float_path(False)[:20]
    start = tuple(map(float, ra.private_ce_start()))
    pp = [start] + pp
    lp = [start] + lp
    k = np.arange(21)
    fig, axs = plt.subplots(2, 1, figsize=(6.0, 6.9), height_ratios=[1.34, 1])
    axs[0].plot(k, [v[2] for v in pp], color=BLUE, lw=1.8, label="Article rule (H)")
    axs[0].plot(k, [v[2] for v in lp], color=RED, lw=1.8, ls="--", label="Alternative rule (D)")
    axs[0].axhline(float(ra.private_root(True)[2]), color=BLUE, alpha=0.35)
    axs[0].axhline(float(ra.private_root(False)[2]), color=RED, alpha=0.35)
    axs[0].set_xticks([0, 5, 10, 15, 20])
    axs[0].set_yticks([0, 0.1, 0.2, 0.3, 0.4])
    axs[0].set_xlabel(r"Update $K$")
    axs[0].set_ylabel(r"Weight on expected supply $q_K$")
    axs[0].legend(frameon=False, loc="upper right")
    xs = np.linspace(0.5, 1.5, 101)
    gaps = []
    for idx in (1, 10, 20):
        gap = [
            abs(
                (lp[idx][0] + lp[idx][1] * x + lp[idx][2] + lp[idx][3])
                - (pp[idx][0] + pp[idx][1] * x + pp[idx][2] + pp[idx][3])
            )
            for x in xs
        ]
        # The two slopes agree. All 101 realizations have the same gap.
        if max(gap) - min(gap) > 1e-12:
            raise ValueError("The two price functions no longer have parallel slopes.")
        gaps.append(max(gap))
    gaps.append(float(ra.F(5000, 116781)))
    labels = ["Update 1", "Update 10", "Update 20", "Fixed points"]
    bars = axs[1].barh(
        labels, gaps, height=0.57, color=[GREEN, GREEN, GREEN, "#37415d"]
    )
    axs[1].invert_yaxis()
    axs[1].set_xlim(0, 0.34)
    axs[1].set_xticks([0, 0.10, 0.20, 0.30])
    axs[1].set_axisbelow(True)
    axs[1].xaxis.grid(True, linewidth=0.6, color="#dfe5ed")
    axs[1].bar_label(bars, fmt="%.4f", padding=4, color="#101b30")
    axs[1].set_xlabel("Absolute price difference")
    save(fig, "Fig4_private_map_paths")


def write_table(name, header, rows, align=None):
    align = align or ("l" * len(header))
    with (TAB / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([header, *rows])
    lines = [
        r"\begin{tabular}{" + align + "}",
        r"\toprule",
        " & ".join(header) + r" \\",
        r"\midrule",
    ]
    lines += [" & ".join(map(str, row)) + r" \\" for row in rows]
    lines += [r"\bottomrule", r"\end{tabular}"]
    (TAB / f"{name}.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def original_price_gap(article, deposited):
    """Return the raw and relative gaps on the paper's 161-point grid.

    Both prices use unit prior mean, mean supply and realized supply.
    Use the article price from this horizon, including at the first update.
    The separate 101-point grid in run_analysis uses a fixed denominator.
    """
    if article[:2] + article[3:] != deposited[:2] + deposited[3:]:
        raise ValueError("Only the mean-supply loadings should differ.")
    raw = abs(article[2] - deposited[2])
    scale = max(abs(ra.price(article, F(i, 100))) for i in range(20, 181))
    return raw, raw / scale


def tables():
    custody = json.load(open(ROOT / "provenance/recorded_source_checks.json"))
    write_table(
        "table1_source_custody",
        ["Check", "Result", "Bound"],
        custody["table_rows"],
        r"@{}p{.32\textwidth}p{.36\textwidth}p{.21\textwidth}@{}",
    )

    article_root = ra.private_root(True)
    deposited_root = ra.private_root(False)
    mean_supply_residual = article_root[2] - deposited_root[2]
    start = ra.private_ce_start()
    h_status, article_first = ra.private_map(start, True)
    d_status, deposited_first = ra.private_map(start, False)
    if h_status != "DEFINED" or d_status != "DEFINED":
        raise ValueError("The first private update is undefined.")
    fixed_raw, fixed_gap = original_price_gap(article_root, deposited_root)
    first_raw, first_gap = original_price_gap(article_first, deposited_first)
    normalized_amplification = first_gap / fixed_gap
    raw_amplification = first_raw / fixed_raw
    root_text = "$(" + ",".join(str(value) for value in article_root) + ")$"
    write_table(
        "table2_private_identities",
        ["Object", "Exact value", "Decimal"],
        [
            ["Article/updater-$H$ root", root_text, "--"],
            [
                "Deposited-$D$ mean-supply loading",
                f"${deposited_root[2]}$",
                f"{float(deposited_root[2]):.6f}",
            ],
            [
                "Mean-supply residual",
                f"${mean_supply_residual}$",
                f"{float(mean_supply_residual):.6f}",
            ],
            [
                "Fixed gap (fixed-$H$ norm)",
                f"${fixed_gap}$",
                f"{100 * float(fixed_gap):.6f}\\%",
            ],
            [
                "First-update gap (time-1 $H$ norm)",
                f"${first_gap}$",
                f"{100 * float(first_gap):.6f}\\%",
            ],
            [
                "Normalized amplification",
                f"${normalized_amplification}$",
                f"{float(normalized_amplification):.6f}",
            ],
            [
                "Raw coefficient-gap amplification",
                f"${raw_amplification}$",
                f"{float(raw_amplification):.6f}",
            ],
        ],
        r"@{}p{.31\textwidth}p{.46\textwidth}p{.13\textwidth}@{}",
    )

    stability = json.load(open(ROOT / "results/stability_grid.json"))
    horizon = json.load(open(ROOT / "results/finite_horizon_sensitivity.json"))
    pole_guard = json.load(open(ROOT / "results/finite_pole_certificate.json"))
    stable_cells = [row for row in stability["cells"] if row["asymptotic"] == "STABLE"]
    closest = max(stable_cells, key=lambda row: row["epsilon"]["decimal"])
    displayed = next(
        row for row in stability["source_sweep"]["cells"] if row["phi_index"] == 60
    )
    source_counts = stability["source_sweep"]["counts"]
    counts = stability["counts"]
    partial_horizon = horizon["branches"]["partial_revelation_benchmark"][
        "persistent_entry"
    ]["0.01"]["coefficient"]
    private_horizons = {
        horizon["branches"][branch]["persistent_entry"]["0.01"]["coefficient"]
        for branch in ("article_updater_H", "deposited_D")
    }
    if len(private_horizons) != 1:
        raise AssertionError("private-branch horizon mismatch")
    private_horizon = private_horizons.pop()
    checked = (
        pole_guard["deposited_sweep_cells_checked"]
        + pole_guard["prespecified_grid_cells_checked"]
    )
    write_table(
        "table3_stability_horizon",
        ["Diagnostic", "Exact/result", "Interpretation"],
        [
            [
                "Deposited sweep",
                f"{source_counts['UNSTABLE']}/100 unstable",
                r"$h=0.06,\ldots,0.44$",
            ],
            [
                "Prespecified variance grid",
                f"{counts['UNSTABLE']:,}/8,100 unstable",
                f"{counts['STABLE']:,} stable",
            ],
            [
                "Closest grid cell",
                f"$\\epsilon={closest['epsilon']['rational']}$",
                f"margin $1/{closest['epsilon']['denominator']}$",
            ],
            [
                r"Displayed $h=0.60$",
                f"$\\epsilon={displayed['epsilon']['rational']}$",
                "stable",
            ],
            [
                r"Benchmark 1\% persistent horizon",
                f"K={partial_horizon}",
                "partial coefficient error",
            ],
            [
                r"Private 1\% persistent horizon",
                f"K={private_horizon}",
                "both coefficient systems",
            ],
            [
                "Exact all-horizon partial-orbit check",
                f"{pole_guard['exact_finite_poles']} finite poles",
                f"{checked:,} prespecified cells",
            ],
            [
                "Exact boundary cells",
                str(counts["BOUNDARY"]),
                "no boundary value assigned to a class",
            ],
        ],
        r"@{}p{.32\textwidth}p{.31\textwidth}p{.27\textwidth}@{}",
    )
    rows = [
        [
            "Previously established results",
            "equilibrium equations; recurrence; authors' convergence boundary",
            "no novelty claim",
        ],
        [
            "Implementation consistency",
            "deposited-$D$ denominator; exact roots; market-clearing discrepancy",
            "not a general correction of the paper",
        ],
        [
            "Finite iteration",
            "prespecified counts, horizons, and pole margins",
            "no tuned thresholds or starts",
        ],
        [
            "Bounded source agreement",
            "MATLAB objects 10--11 and coefficients",
            "no independent objects 1--9 reproduction",
        ],
        [
            "Source distribution",
            "public citation and custody hashes; independent code",
            "no third-party source files redistributed",
        ],
    ]
    write_table(
        "table4_claim_boundary", ["Category", "Included", "Excluded"], rows, "lll"
    )
    lines = (
        [
            r"\begin{tabularx}{\textwidth}{@{}>{\raggedright\arraybackslash}p{.19\textwidth}XX@{}}",
            r"\toprule",
            r"Category & Included & Excluded \\",
            r"\midrule",
        ]
        + [" & ".join(row) + r" \\" for row in rows]
        + [r"\bottomrule", r"\end{tabularx}"]
    )
    (TAB / "table4_claim_boundary.tex").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main():
    figure1()
    figure2()
    figure3()
    figure4()
    tables()
    files = sorted(
        [
            p.relative_to(ROOT).as_posix()
            for p in list(FIG.glob("*")) + list(TAB.glob("*"))
        ]
    )
    print(
        json.dumps(
            {"status": "PASS", "figure_files": 8, "table_files": 8, "files": files},
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

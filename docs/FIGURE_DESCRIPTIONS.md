# Reading the four figures

[Stability](#figure-1-stability-regions) · [Timing](#figure-2-finite-iteration-error) · [Poles](#figure-3-pole-geometry) · [Price differences](#figure-4-private-map-paths)

## Figure 1. Stability regions

**You can recover all 1,833 unstable settings by counting diagonals.**
Each cell shows how many of 100 weights are unstable at one pair
of variance exponents. Moving one cell right and one down doubles
one variance and halves the other. Their product stays fixed.

![A nine-by-nine grid. Counts fall from 49 in the lower left to 21 along the central diagonal and zero beyond it.](../figures/Fig1_stability_regions.png)

[Figure 1 PDF](../figures/Fig1_stability_regions.pdf) · [Grid values](../results/stability_grid_cells.csv)

The signal and noise variances are `b = (4/25) × 2^i` and
`c = (4/25) × 2^j`. Both exponents run from −4 through 4. Write the
weight as `h = m/100` for integers 1 through 100.
The [update multiplier](PARTIAL_ORBIT.md#derivation) has magnitude
`h(1 − h) / (h² + 4bc)`. It exceeds one when
`m(50 − m) > 20,000bc`. Substituting the two variances gives the test
for this grid.

**m(50 − m) > 512 × 2<sup>i + j</sup>**

On the central diagonal, `i + j = 0`. At `m = 14` the left side is
504. At `m = 15` it reaches 525. By symmetry around 25, the weights
from 0.15 through 0.35 are unstable. That gives 21 per cell.

| i + j | Cells | Unstable per cell |
| --- | ---: | ---: |
| −8 through −4 | 15 | 49 |
| −3 | 6 | 47 |
| −2 | 7 | 45 |
| −1 | 8 | 39 |
| 0 | 9 | 21 |
| 1 through 8 | 36 | 0 |

Multiply across each row and add. The remaining **6,267** settings
are stable. None lands exactly on the boundary.

## Figure 2. Finite-iteration error

The sweep fixes the variances at 3/25 and 1/10. The right side of
the same test is now 240. The shaded interval runs from 0.06 through
0.44, the 39 unstable weights. The dashed line at 0.60 marks the
benchmark.

![Six curves show relative coefficient error after 1, 2, 3, 10, 99 and 100 updates. The last two nearly coincide over much of the sweep.](../figures/Fig2_finite_iteration_error.png)

[Figure 2 PDF](../figures/Fig2_finite_iteration_error.pdf) · [Sweep values](../results/source_sweep_cells.csv) · [Grid and sweep with exact-zero flags, 24 MB](../results/stability_grid.json)

Each curve counts returned updates. At the benchmark, the [first pair
of coefficients](PARTIAL_ORBIT.md#a-two-line-diagnostic) is 68/103 and 16/103. The vertical
axis is logarithmic. A point on the floor can mean a tiny error or an
exact zero. The plot puts both at 10⁻¹⁸. At a weight of 1, the error is
exactly zero on all six curves.

## Figure 3. Pole geometry

**A shrinking path can still reach a point where the next update
is undefined.** This example uses the private-information model.
The left panel takes `t = 1.216`. Start at the point marked **1**,
where `w = t²`. One update sends it to `−t`, the red ring. The next
update would divide by zero.

![The left panel marks the pole and four starting points, numbered by their distance in updates from the pole. On the right, the magnitude grows, stays constant or shrinks as t moves from below one to above one.](../figures/Fig3_pole_geometry.png)

[Figure 3 PDF](../figures/Fig3_pole_geometry.pdf) · [Exact pole checks](../results/boundary_pole_diagnostics.json)

The [scalar reduction](../replication/check_theory.py) writes
`y′ = ty/(y − 1)` in the coordinate `w = 1 − (1 + t)/y`.
In that coordinate the rule looks linear, `w′ = −w/t`.
The two open circles have different meanings.

- At `w = −t` the current value is `y = 1`. The denominator of the next update vanishes.
- At `w = 1` there is no finite current value of `y`.

For any of the four numbered points, start at `(−t)^(j+1)`.
Each valid update removes one power of `−t`. After exactly `j`
updates the path reaches the pole.

The right panel starts all three paths at `w₀ = −250/581`.
It shows magnitude, so it hides the sign changes. At `t = 1` the
horizontal line represents two alternating values. At `t = 0.82` the
magnitude grows. At `t = 1.216` it shrinks.

## Figure 4. Private-map paths

The two rules disagree about the weight on mean supply. The article’s
update uses denominator `H` for that weight. The deposited fixed-point
routine uses `D`. At their fixed points the weights are `80/581` and
`11080/116781`, a difference of **5000/116781**, or about 0.0428.

![The left panel shows both weights oscillating around distinct fixed levels over 20 updates. In the right panel each price difference is flat across the plotted interval.](../figures/Fig4_private_map_paths.png)

[Figure 4 PDF](../figures/Fig4_private_map_paths.pdf) · [Exact values](../tables/table2_private_identities.csv)

Why are the lines on the right flat? The two rules give the same
coefficient on the realization `x`. Subtract the price functions and
the terms in `x` cancel. The panel compares absolute differences
after 1, 10 and 20 updates for `x` from 0.5 to 1.5. The dotted line
marks the fixed-point difference. To get the [relative gaps](../RESULTS.md#why-are-there-two-first-update-percentages),
choose a reference price. Table 1 of the preprint gives 16.64% for the first update
on its original grid. The separate 101-point grid uses a narrower
range and a fixed reference price, giving 23.41%.

The [source record](../PROVENANCE.md) explains why the discrepancy alone
does not establish a change in the original article’s figures.

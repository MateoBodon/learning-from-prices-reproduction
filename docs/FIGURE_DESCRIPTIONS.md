# Stability and prices in two learning models

[Stability](#figure-1-stability-regions) · [Timing](#figure-2-finite-iteration-error) · [Poles](#figure-3-pole-geometry) · [Price differences](#figure-4-prices-under-two-rules)

The first two figures study a market where some traders observe a common signal and others learn from the price. The last two turn to the model with private signals. All four figures come from the equations and parameter choices in the [Python analysis](../replication/run_analysis.py).

## Figure 1. Stability regions

Stability depends on the product of the two variances. Moving one cell to the right doubles the signal variance. Moving one cell down halves the noise variance. Take both steps and the product stays the same, so the count of unstable settings is unchanged.

![Each of nine cells on the central diagonal has 21 unstable settings. Counts rise to 49 toward the lower left and fall to zero above the diagonal.](../figures/Fig1_stability_regions.png)

[Figure 1 PDF](../figures/Fig1_stability_regions.pdf) · [Grid values](../results/stability_grid_cells.csv)

Each cell counts how often the equilibrium is locally unstable as the share of informed traders rises from 1% to 100% in steps of one percentage point. The share `h` corresponds to φ in [Section F of the authors’ appendix](https://paulfontanier.github.io/papers/onlineappendix_PETinGE_BF_Restud.pdf#page=26). Write `h = m/100`. The signal and noise variances are `b = (4/25) × 2^i` and `c = (4/25) × 2^j`. Both exponents range from −4 through 4.

With risk aversion set to 2, the [update multiplier](PARTIAL_ORBIT.md#derivation) has magnitude `h(1 − h) / (h² + 4bc)`. It exceeds one when `m(50 − m) > 20,000bc`. On this grid the test becomes

**m(50 − m) > 512 × 2<sup>i + j</sup>**

On the central diagonal, `i + j = 0`. At `m = 14` the left side is 504. At `m = 15` it reaches 525. The expression is symmetric around 25, so the informed shares from 15% through 35% all give instability. That makes 21 settings per cell.

| i + j | Cells | Unstable per cell |
| --- | ---: | ---: |
| −8 through −4 | 15 | 49 |
| −3 | 6 | 47 |
| −2 | 7 | 45 |
| −1 | 8 | 39 |
| 0 | 9 | 21 |
| 1 through 8 | 36 | 0 |

Multiply the last two columns and add. Of the 8,100 settings, **1,833 are unstable and 6,267 are stable**. None lands exactly on the boundary.

## Figure 2. Finite-iteration error

At the [benchmark](PARTIAL_ORBIT.md#a-two-line-diagnostic), 60% of traders are informed. From update 7 through update 1,000, the largest absolute error across the four coefficients stays within 1% of the largest equilibrium coefficient in absolute value. The [table](PARTIAL_ORBIT.md#consequences-for-persistence) skips from update 5 to update 10, so it reports 10.

![Relative coefficient error after 1, 2, 3, 10, 99 and 100 updates. The last two curves almost coincide. Errors remain large across much of the shaded region, which extends from about 5.38% to 44.62% informed.](../figures/Fig2_finite_iteration_error.png)

[Figure 2 PDF](../figures/Fig2_finite_iteration_error.pdf) · [Sweep values](../results/source_sweep_cells.csv) · [Full results with exact-zero flags, 24 MB](../results/stability_grid.json)

The shading shows where the fixed point is locally unstable. With signal and noise variances of 3/25 and 1/10, the test above reduces to `m(50 − m) > 240`, where `m` is the percentage of informed traders. The boundaries are 25 ± √385, or about 5.38% and 44.62%. At either boundary the multiplier has magnitude one.

The calculation uses whole percentages. That leaves 39 unstable settings on the grid, from 6% through 44%. At 5.5% the fixed point is already unstable, even though the curves simply connect the values at 5% and 6%.

The vertical axis uses a logarithmic scale. A point at the lower edge can mean either a tiny error or an exact zero. The plot puts both at 10⁻¹⁸. When all traders are informed, the error is exactly zero on all six curves.

## Figure 3. Pole geometry

Even a shrinking path can reach a point where the next update would divide by zero. In the upper panel, start at the point marked **1**. One update takes it to the red ring. The path ends there.

![The upper panel marks the pole and four starting points numbered by their distance in updates from it. The lower panel compares growth, constant magnitude and decay.](../figures/Fig3_pole_geometry.png)

[Figure 3 PDF](../figures/Fig3_pole_geometry.pdf) · [Exact pole checks](../results/boundary_pole_diagnostics.json)

The [scalar reduction](../replication/check_theory.py) writes the rule as `y′ = ty/(y − 1)`. The change of variable `w = 1 − (1 + t)/y` turns it into a straight line, `w′ = −w/t`. Two values need special treatment.

- At `w = −t` the current value is `y = 1`. The denominator of the next update vanishes.
- At `w = 1` there is no finite current value of `y`.

The upper panel uses `t = 1.216`. At point `j` the starting value is `(−t)^(j+1)`. Each valid update removes one power of `−t`. After exactly `j` updates the path reaches the pole.

The lower panel starts all three paths at `w₀ = −250/581`. It shows magnitudes, which hide changes of sign. At `t = 1` the horizontal line represents two alternating values. At `t = 0.82` the magnitude grows. At `t = 1.216` it shrinks.

## Figure 4. Prices under two rules

The two prices are closer at update 10 than they are in the long run. Their absolute difference falls to 0.0098, then rises to 0.0379 by update 20. The gap between the fixed points is 0.0428.

![The weight on expected supply oscillates toward two distinct levels. The absolute price gap is 0.2507 at update 1 and falls below the fixed-point gap at updates 10 and 20.](../figures/Fig4_private_map_paths.png)

[Figure 4 PDF](../figures/Fig4_private_map_paths.pdf) · [Price differences](../results/price_gap_grid.json) · [Exact values](../tables/table2_private_identities.csv)

The upper panel shows the weight on expected supply. The article’s update uses denominator `H` for that weight. A fixed-point routine in the deposit uses `D`. The light horizontal lines mark the two limiting weights, `80/581` and `11080/116781`.

The lower panel gives one difference per horizon. Both rules put the same weight on the realization `x`, so the terms in `x` cancel when the price functions are subtracted. With expected supply equal to one, the absolute price difference equals the gap between the weights on expected supply at all 101 realizations from 0.50 to 1.50.

The [reference price](../RESULTS.md#price-differences-and-reference-prices) explains why the same first-update difference gives 16.64% in Table 1 of the preprint and 23.41% on the narrower grid. The [source record](../PROVENANCE.md#the-fixed-point-routine) explains which output the authors’ plotting driver used.

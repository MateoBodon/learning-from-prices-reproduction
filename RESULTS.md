# Timing, stability and price differences

Correcting the first update moved the reported timing in one direction. Of the 13,125 grid entries that changed, **13,117 reached the error limit earlier** and eight qualified for the first time at update 1,000. The correction left every local stability classification intact.

## Timing at four error limits

For each setting, the calculation asks when the relative error in the coefficients falls within a limit and stays there through update 1,000. Take the largest absolute difference between corresponding coefficients and divide it by the largest absolute coefficient at the fixed point.

The table compares [v1.0.2 and the corrected calculation](docs/PARTIAL_ORBIT.md#verification). Each row counts changes in the first qualifying start among the twelve listed updates. The grid has 8,100 settings per row. A separate sweep holds the variances fixed and varies the share of informed traders across 100 settings.

| Error limit | Grid | Sweep |
| ---: | ---: | ---: |
| 5% | 2,320 | 38 |
| 1% | 3,805 | 35 |
| 0.1% | 3,824 | 26 |
| 0.01% | 3,176 | 21 |
| **Total** | **13,125** | **120** |

A single setting can contribute to all four rows. At least one answer changed at 5,823 grid settings and 51 sweep settings. Most grid changes came early. In 5,013 cases the answer moved from update 2 to 1, and in 3,976 it moved from 3 to 2. The list can also hide a change. At the [benchmark](docs/PARTIAL_ORBIT.md#consequences-for-persistence) the 0.1% limit first holds at update 11 instead of 12. Both round up to 20 on the list.

## Local stability

The [correction](docs/PARTIAL_ORBIT.md#a-two-line-diagnostic) aligns the signal and expected supply weights at the first update. It leaves the multiplier that governs later deviations unchanged. Its magnitude exceeds one at **1,833 of 8,100 grid settings** and **39 of 100 sweep settings**. The [diagonals in Figure 1](docs/FIGURE_DESCRIPTIONS.md#figure-1-stability-regions) give a way to check both counts.

The closest stable setting on the grid has multiplier magnitude `625/626`. Neither design contains a case exactly on the stability boundary, and the [exact scan](results/finite_pole_certificate.json) found no path that would divide by zero.

On the unstable paths, the signal weight approaches zero. At zero the rule substitutes a provisional weight, so applying it again would move the price rule away from that limit. By update 1,000 every unstable path still misses the 5% test against the nonzero fixed point. The [cycle and expanding path outside these designs](docs/PARTIAL_ORBIT.md#when-a-cycle-stays-in-the-band) show why a finite test alone cannot establish stability.

The [integer audit](replication/audit_partial.py) follows each path through every update. It confirms all 32,800 timing entries and the 196,800 comparisons of finite accuracy with stability at six individual updates. The [formula check](results/persistence_certificate.json) covers the stable subset of those paths and reports the smallest error on unstable paths at the end of the window.

## The weight on expected supply

A separate calculation studies the model with private signals. The article’s rule uses a denominator called `H` for the weight on expected supply. A fixed-point routine in the authors’ replication package uses `D` instead.

At the benchmark the article’s fixed point is `(304/581, 277/581, 80/581, -4432/14525)`. The alternative denominator changes only the third coefficient, from `80/581` to `11080/116781`. Substituting the second value into the article’s market-clearing condition leaves a residual of `5000/116781`.

The [plotting driver](PROVENANCE.md#the-fixed-point-routine) does not use that output to draw the article’s figures. [Figure 4 here](docs/FIGURE_DESCRIPTIONS.md#figure-4-prices-under-two-rules) compares the two rules directly.

## Price differences and reference prices

With expected supply set to one, the first update gives the same absolute price difference, `15000/59843`, across all realizations. Two choices of reference price turn that difference into **16.64%** and **23.41%**. At the fixed point the difference falls to `5000/116781`.

[Table 2](tables/table2_private_identities.csv) corresponds to Table 1 in the preprint. The prior mean, expected supply and realized supply each equal one. The reference price is the largest absolute price from the article’s rule at each horizon, for realizations from 0.20 to 1.80 in steps of 0.01.

- At the first update, dividing by 3879/2575 gives 125000/751233, or **16.64%**.
- At the fixed point, dividing by 2519/2075 gives 125000/3544233, or **3.53%**.

The [second calculation](results/price_gap_grid.json) narrows the range to 0.50 through 1.50 and uses a single reference price, `31111/29050`, from the fixed point of the article’s rule. The first percentage becomes 750000/3204433 (**23.41%**) and the second becomes 250000/6253311 (**4.00%**).

The choice matters when comparing horizons. Dividing the first percentage by the second gives `168773/35773` on the original grid. With a common reference price it gives `603/103`, exactly the ratio of the two absolute differences.

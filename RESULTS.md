# Timing, stability and price differences

The earlier formula paired a signal weight from one round with an expected supply weight from the next. Aligning them brought the first qualifying update forward in **19,777** stable grid comparisons. In eight more, only the corrected path qualified. **None moved later.** The [proof](docs/PARTIAL_ORBIT.md#the-last-update) explains why this holds for the coefficient error when the final update is even.

## Timing at four error limits

A start qualifies if the relative error stays within the limit from that update through 1,000, inclusive. To calculate the error, take the largest absolute difference between corresponding coefficients and divide by the largest absolute coefficient at the fixed point.

The [published comparison](docs/PARTIAL_ORBIT.md#verification) allows twelve starting points. The [new calculation](replication/compare_starts.py) allows all 1,000. Both require every intervening update to meet the limit. The columns count how many of the 6,267 stable settings return different starts under [v1.0.2](https://github.com/MateoBodon/learning-from-prices-reproduction/tree/8763c2a00d0bd16a37b6a3c4cbed2baa3aeca9ba) and the corrected rule.

| Limit | Listed starts | All starts |
| ---: | ---: | ---: |
| 5% | 2,320 | 2,843 |
| 1% | 3,805 | 5,011 |
| 0.1% | 3,824 | 5,948 |
| 0.01% | 3,176 | 5,983 |
| **Total** | **13,125** | **19,785** |

The list misses **6,660 changes**. Of those, 5,410 bring the start forward by a single update. The other 1,250 save two or more updates. The [largest hidden change](docs/PARTIAL_ORBIT.md#the-size-of-the-timing-change) is from 938 to 590.

There are 11,926 comparisons with the same qualifying start on the list. Only 5,266 agree on the actual first update. In 17 further comparisons neither path qualifies.

All eight newly qualifying paths appear at 1,000 on the list. Only one needs all 1,000 updates. For example, when 36% of traders are informed and all three variances are 0.16, the old rule still exceeds the 0.1% limit at update 1,000. The corrected error falls from 0.100199% at update 898 to 0.099737% at 899 and stays within the limit.

### Settings and error limits

A setting can contribute to all four rows. At least one listed answer changes at 5,823 of 8,100 settings. Counting every possible start raises that number to **6,186**. At the extra 363 settings the published answers agree at every limit. The 81 stable settings with no change at any limit all have fully informed traders.

A separate sweep holds the variances at 0.16, 0.12 and 0.10 and varies the share of informed traders. Of 100 settings, 61 are stable. At least one answer changes in 60 of those settings, compared with 51 on the list. The list misses 107 changes across the four limits.

| Limit | Listed starts | All starts |
| ---: | ---: | ---: |
| 5% | 38 | 49 |
| 1% | 35 | 58 |
| 0.1% | 26 | 60 |
| 0.01% | 21 | 60 |
| **Total** | **120** | **227** |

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

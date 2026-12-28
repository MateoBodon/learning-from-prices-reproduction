# What the calculations show

## When does the rule become unstable?

Exactly **1,833 of 8,100** grid settings are unstable. On the separate
sweep, 39 of 100 weights are unstable. The [diagonals in Figure 1](docs/FIGURE_DESCRIPTIONS.md#figure-1-stability-regions)
give a way to check both counts by hand.

Correcting the [first update](docs/PARTIAL_ORBIT.md) changes when paths
meet an error limit. At the benchmark the first signal and mean-supply
weights are `68/103` and `16/103`. The direct update and the closed
form give identical coefficient and price errors at every listed horizon
for that start.

- The closest stable grid setting has multiplier magnitude `625/626`.
  No grid or sweep setting lies exactly on the boundary.
- The exact scan found no finite poles on either set of paths.
- For stable paths the persistence check covers 25,068 grid decisions
  and 244 sweep decisions. All agree. On every unstable path the error
  relative to the nonzero fixed point still exceeds 5% at update 1,000.
- The separate integer audit covers **all** paths. It visits 8,200,000
  updates and checks 32,800 persistence decisions and 196,800
  finite-horizon agreement flags. The stable cases above are included.

## Why are there two first-update percentages?

The two private-information rules differ in the weight they put on
mean supply. With mean supply fixed at one, the first update gives
an absolute price difference of `15000/59843`. The percentage depends
on the comparison price.

[Table 2 in this repository](tables/table2_private_identities.csv)
corresponds to Table 1 of the preprint. It uses the largest absolute
price from the article’s rule on the original grid, 0.20 to 1.80 in
steps of 0.01. The prior mean, mean supply and realized supply are each
one. The reference price changes with the horizon.

- **First update.** Divide by 3879/2575 to get 125000/751233, or **16.64%**.
- **Fixed point.** Divide the smaller gap of 5000/116781 by 2519/2075
  to get 125000/3544233, or **3.53%**.

The [second calculation](results/price_gap_grid.json) narrows the range
to 0.50 through 1.50 and uses the **same** fixed-point reference price,
`31111/29050`, at both horizons. The first gap becomes
`750000/3204433` (23.41%) and the fixed-point gap becomes
`250000/6253311` (4.00%).

Dividing the first percentage by the fixed-point percentage gives
`168773/35773` on the original grid. With a common denominator the ratio
is `603/103`, exactly the ratio of the two absolute price differences.

## Which coefficient changes?

The article’s update uses denominator `H`. Its fixed point in coefficient
order is `(304/581, 277/581, 80/581, -4432/14525)`. Using denominator
`D` in the deposited fixed-point routine changes only the third
coefficient, to `11080/116781`. Substituting that value in the article’s
market-clearing condition leaves a residual of `5000/116781`.

[Figure 4](docs/FIGURE_DESCRIPTIONS.md#figure-4-private-map-paths)
shows the size of the shift across realizations. The [source record](PROVENANCE.md)
explains which routine produced the original plots. The calculations
in [results](results/) distinguish exact quantities, approximations
for display and undefined states.


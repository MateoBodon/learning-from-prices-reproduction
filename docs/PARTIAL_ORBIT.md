# What the first update changes

This correction concerns the partial-revelation calculation in
[v1.0.2](https://github.com/MateoBodon/learning-from-prices-reproduction/tree/8763c2a00d0bd16a37b6a3c4cbed2baa3aeca9ba).
The release's direct map and closed form gave different results for the same
start. This note makes no claim about an error in the cited article or its
software. The private-signal calculations are separate.

## A two-line diagnostic

At the benchmark `(a,b,c,h,A) = (4/25,3/25,1/10,3/5,2)`, compare the signal
loading and the mean-supply loading, in that order.

| State | Signal | Mean supply |
| --- | ---: | ---: |
| Internal proxy for a zero input | 4/9 | 0 |
| First stored output in the direct map | 68/103 | 16/103 |
| Earlier closed form at K = 1 | 4/9 | 16/103 |
| Corrected closed form at K = 1 | 68/103 | 16/103 |

A change of labels alone cannot align both coordinates. The proxy enters
the map internally. The first returned vector is
`(35/103, 68/103, 16/103, -136/515)`. This is also the convention in the
[public deposit, version 1](https://zenodo.org/records/10780393).
Static inspection of `programs/klevelupdating.m` lines 17–35 and
`programs/main_figures.m` lines 526–548 showed that the driver stores the
updated coefficients and feeds them into the next call. The archive digest
is in [PROVENANCE.md](../PROVENANCE.md). No MATLAB execution is needed.

## Derivation

For positive variances and `0 < h <= 1`, write the signal and mean-supply
loadings as `s` and `q`. The proxy and each defined output satisfy
`p0 = 1 - s` and `pz = z s`, where `z = -A b/h`. Hence the gain is constant.
Set `r = 1/s`, `u = q/s`, and define

```text
beta = a/(a + b)                     g = a/(a + b + c z²)
T = h (1 - g) beta
B = [h (1 - g) + (1 - h) (1 - beta)] / T
e = (1 - h) (1 - beta) g / T = h (1 - h)/(h² + A² b c).
```

Dividing the direct map's expressions gives
`r' = B - e r` and `u' = -e (u + z)`. The proxy supplies
`r0 = (b + a h)/(a h)` and `u0 = 0` internally. The actual input is the
zero vector. The stationary coordinates are `r* = B/(1 + e)` and
`u* = -e z/(1 + e)`. Both deviations are multiplied by `-e` on each update.

Let `s* = 1/r*`, `q* = u*/r*`, `delta = r0/r* - 1 = e (1 - s*)`.
For each positive K before a pole, reconstruction gives

```text
x = (-e)^K                    D = 1 + delta x
s_K = s*/D                    q_K = q* (1 - x)/D.
```

An exact zero of D terminates the orbit. A later algebraic value cannot
restart it. At `(b,c,h,A) = (1,1/128,1/4,2)`, choosing `a = 4, 20, 84`
produces poles on updates 1, 3, 5 respectively. For the unstable paths
without a pole, the limiting vector is `(1,0,-q*/delta,0)`. The map's
special rule at zero loading prevents identifying this limit as a fixed point.

## Consequences for persistence

A path enters a band persistently at the earliest update whose entire suffix
through update 1,000 lies inside the band. The published horizon list rounds
that time up to the next listed K. At the benchmark, the sequences below
use bands of 10%, 5%, 1%, 0.1% and 0.01%, from left to right.

| Metric and clock | v1.0.2 | Corrected |
| --- | --- | --- |
| Coefficients, every integer | 3, 5, 8, 12, 16 | 2, 4, 7, 11, 15 |
| Coefficients, listed K | 3, 5, 10, 20, 20 | 2, 5, 10, 20, 20 |
| Price, every integer | 3, 4, 7, 11, 16 | 1, 2, 5, 9, 14 |
| Price, listed K | 3, 5, 10, 20, 20 | 1, 2, 5, 10, 20 |

The grid and sweep use only the four tighter coefficient bands. The table
counts changed **listed** entries by comparing the old and corrected
`results/stability_grid.json` files at the same identifiers and bands.

| Surface | Cells with any change | Changed entries | Changed agreement flags |
| --- | ---: | ---: | ---: |
| Variance grid | 5,823 / 8,100 | 13,125 / 32,400 | 11,712 / 194,400 |
| Source sweep | 51 / 100 | 120 / 400 | 100 / 2,400 |

Eight grid entries first meet the published criterion at K = 1,000 after
the correction. Previously they were marked unattained. The underlying
stability classifications and the labels of the limiting objects resolved
at K = 1,000 are unchanged. The closed-form correction changes the plotted
errors in Figure 2 even where an entry stays in the same listed interval.

## When a cycle stays in the band

At `(a,b,c,h,A) = (1,1/100,25/8,1/4,2)`, the multiplier is `-1`.
The first two returned vectors differ. The third repeats the first,
so the deterministic map keeps alternating. Both states lie within 5%
of the fixed point on both measures.

| Error relative to the fixed point | Odd updates | Even updates |
| --- | ---: | ---: |
| Coefficients | 26/625 (4.16%) | 1/25 (4%) |
| Price | 5/148 | 125/3848 |

![Every even update meets 4%. Only step 1,000 starts an unbroken run through the end of this window.](finite-window.svg)

The 5% band qualifies at update 1. Tighten the coefficient band to 4%
and only update 1,000 qualifies as a starting point. Its suffix has one
member. Update 1,001 misses again.

In [1.0.3-dev.2](https://github.com/MateoBodon/learning-from-prices-reproduction/tree/9cc1f676775f146569219a4ef8f382282cefc03a)
the two persistence functions rejected every case with `e >= 1`. Even
a growing deviation can stay small for 1,000 updates. Change only `c` to
`499975/160016` and `e` becomes `10001/10000`. Both errors still stay
within 5% throughout the measured window.

### How to check the finite window

Use the zero start, positive rational variances, `0 < h <= 1`, `A = 2`
and a nonnegative rational band. A pole at or before 1,000 leaves no
complete suffix. The two persistence functions then raise `ValueError`.
For a defined path, subtract the fixed vector from the reconstruction above.

```text
v_K - v* = (x / D) (delta s*, -delta s*, -(1 + delta) q*, -delta z s*).
```

The coefficient error divides the largest absolute coordinate difference
by the largest absolute fixed coordinate. The price error uses the same
ratio of maximum absolute differences to fixed values for prices on
`[0.5, 1.5]`. The price function is linear in the vector and affine in
the realization, so the endpoints suffice. Each error therefore equals
`C |x / D|` for a metric-specific constant `C`.

For `e <= 1`, `0 <= delta < 1`. Errors along each parity never increase.
Checking the first odd and even members of a suffix suffices when both
exist. For `e > 1`, first check update 1,000. If it passes, recover
`C = error(2) (e^(-2) + delta)` and work backwards. For `x = n/d` with
`d > 0`, the exact test is `C |n| <= band |d + delta n|`. The first
listed horizon after the last violation qualifies. If none violate the
band, update 1 qualifies.

OpenAI Codex derived and implemented this check. Neither published design
contains a boundary case. The [existing certificate](../results/persistence_certificate.json)
puts the smallest unstable coefficient error at step 1,000 above 65% on
the grid and above 72% on the sweep. Every such endpoint misses even the
widest 5% band. The published counts therefore stand.

## Verification

After [installing the dependencies](../README.md#rebuild), run
`make test-partial` for direct rational vector comparisons. Run
`make audit-partial` for an independent pass through the committed data.
The second program reconstructs the parameter design, iterates the affine
system with integer arithmetic and compares the full coefficient vector
with its stationary value by cross multiplication. It records the last
violation of each band across all 1,000 updates. It never calls the
closed form or assumes that passing two successive points is sufficient.
The earlier guard uses a shared formula and remains as a consistency check.

To verify the reported changes between versions, save the
[comparison](https://github.com/MateoBodon/MateoBodon/blob/6fe14b47764be526c64448425158a2f5d2e6413f/guides/convergence.html)
and [checker](https://github.com/MateoBodon/MateoBodon/blob/6fe14b47764be526c64448425158a2f5d2e6413f/guides/verify_grid.py)
together outside the repository using **Download raw file**. Save
the [original table](https://github.com/MateoBodon/learning-from-prices-reproduction/blob/8763c2a00d0bd16a37b6a3c4cbed2baa3aeca9ba/results/stability_grid.json)
as `original.json` and the
[corrected table](https://github.com/MateoBodon/learning-from-prices-reproduction/blob/9cc1f676775f146569219a4ef8f382282cefc03a/results/stability_grid.json)
as `corrected.json`. From that folder run
`python3 verify_grid.py original.json corrected.json`. This checks the
32,800 pairs of listed entries and their stability labels. The separate
agreement flags compare each finite band verdict with asymptotic stability
at updates 1, 2, 3, 10, 99 and 100.

These tests compare implementations of the same mathematical model. They
establish internal agreement on the specified paths. They do not establish
empirical relevance or reproduce the recorded MATLAB run.

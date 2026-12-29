# The first update of the price rule

Start the pricing rule at zero and ask for the first pair of weights on the signal and expected supply. At the benchmark, direct iteration gives `68/103` and `16/103`. The formula in [v1.0.2](https://github.com/MateoBodon/learning-from-prices-reproduction/tree/8763c2a00d0bd16a37b6a3c4cbed2baa3aeca9ba) combined the earlier signal weight, `4/9`, with the new supply weight. The correction puts both on the same update.

This derivation concerns partially revealing prices in [Section F](https://paulfontanier.github.io/papers/onlineappendix_PETinGE_BF_Restud.pdf#page=23) of the authors’ appendix. The [denominator comparison](../RESULTS.md#the-weight-on-expected-supply) concerns the separate model with private signals.

## A two-line diagnostic

At the benchmark, the prior, signal and supply variances are `a = 4/25`, `b = 3/25` and `c = 1/10`. The share of informed traders is `h = 3/5` and risk aversion is `A = 2`.

The direct calculation substitutes a provisional vector, called the proxy, when the signal weight is zero. It then updates all four coefficients before returning anything.

| Stage | Signal | Supply |
| --- | ---: | ---: |
| Proxy | 4/9 | 0 |
| First output | 68/103 | 16/103 |

The earlier formula took the signal from the first row and expected supply from the second. Renumbering the rows cannot recover that pair. The first full output is `(35/103, 68/103, 16/103, −136/515)`.

The [deposited code](https://zenodo.org/records/10780393) follows the second row. In `programs/klevelupdating.m`, lines 17–35 give the substitution and update. In `programs/main_figures.m`, lines 526–548 store the returned coefficients and feed them to the next call. The [source record](../PROVENANCE.md) identifies the exact archive.

## Derivation

For positive variances and `0 < h ≤ 1`, write the coefficient vector as `(p₀, s, q, p_z)`. The signal weight is `s` and the weight on expected supply is `q`. The proxy and each defined output satisfy `p₀ = 1 − s` and `p_z = z s`, where `z = −A b/h`.

The ratio `p_z/s` is constant, so the gain `g` is constant too. Write `β = a/(a + b)` and set

```math
\begin{aligned}
g &= \frac{a}{a+b+cz^2},\\
T &= h(1-g)\beta,\\
B &= \frac{h(1-g)+(1-h)(1-\beta)}{T},\\
e &= \frac{(1-h)(1-\beta)g}{T}\\
  &= \frac{h(1-h)}{h^2+A^2bc}.
\end{aligned}
```

Now use the reciprocal signal weight `r = 1/s` and the ratio `u = q/s`. Dividing the expressions in the [direct update](../replication/run_analysis.py) gives two affine recurrences.

```math
\begin{aligned}
r' &= B-e r,\\
u' &= -e(u+z).
\end{aligned}
```

The proxy supplies the initial values `r₀ = (b + a h)/(a h)` and `u₀ = 0`. The stationary coordinates are `r* = B/(1 + e)` and `u* = −e z/(1 + e)`. A single multiplier, `−e`, governs both deviations from those coordinates.

Recover the fixed weights as `s* = 1/r*` and `q* = u*/r*`. With `δ = r₀/r* − 1 = e(1 − s*)`, the weights after any positive number of updates `K` before a pole are

```math
\begin{aligned}
x &= (-e)^K, & D &= 1+\delta x,\\
s_K &= \frac{s^*}{D}, & q_K &= \frac{q^*(1-x)}{D}.
\end{aligned}
```

An exact zero of `D` ends the path. A later algebraic value cannot restart it. At `(b,c,h,A) = (1,1/128,1/4,2)`, choosing `a = 4, 20, 84` produces poles at updates 1, 3 and 5 respectively.

On an unstable path without a pole the limiting vector is `(1, 0, −q*/δ, 0)`. Its signal weight is zero, so applying the rule at the limit invokes the proxy and returns a nonzero signal weight. That rules out a fixed point at the limit.

## Consequences for persistence

A start qualifies when every update from that point through update 1,000 meets the error limit. The first such update can fall between the starts available in the published table. Those starts are 1, 2, 3, 5, 10, 20, 50, 99, 100, 200, 500 and 1,000.

At the benchmark a one-step difference in the coefficient calculation can disappear in the table. For a 1% limit, the first qualifying update moves from 8 to 7. Both give a listed start of 10. In the price calculation the start moves from 7 to 5, which changes the listed answer from 10 to 5.

The arrows run from v1.0.2 to the corrected value. A single number means the value stayed the same.

**Coefficient error**

| Limit | First | Listed |
| ---: | ---: | ---: |
| 10% | 3 → 2 | 3 → 2 |
| 5% | 5 → 4 | 5 |
| 1% | 8 → 7 | 10 |
| 0.1% | 12 → 11 | 20 |
| 0.01% | 16 → 15 | 20 |

**Price error**

| Limit | First | Listed |
| ---: | ---: | ---: |
| 10% | 3 → 1 | 3 → 1 |
| 5% | 4 → 2 | 5 → 2 |
| 1% | 7 → 5 | 10 → 5 |
| 0.1% | 11 → 9 | 20 → 10 |
| 0.01% | 16 → 14 | 20 |

The [grid and sweep](../RESULTS.md#timing-at-four-error-limits) use only the four tighter coefficient limits. The plotted errors in [Figure 2](FIGURE_DESCRIPTIONS.md#figure-2-finite-iteration-error) can change even where the listed answers agree. Both designs retain their original stability classifications and the same limiting objects identified at update 1,000.

## When a cycle stays in the band

At `(a,b,c,h,A) = (1,1/100,25/8,1/4,2)`, the multiplier is `−1`. The first two outputs differ. The third repeats the first, so the rule keeps alternating. Both states meet a 5% limit on both measures.

- On odd updates the relative errors are 26/625 for the coefficients and 5/148 for the price.
- On even updates they are 1/25 and 125/3848 respectively.

![Coefficient error alternates between 4.16% and 4%. Every even update meets the tighter 4% limit. The first odd update after the test window misses it.](finite-window.svg)

At 4%, only update 1,000 starts an unbroken run through the end of this window. The run has a single member. Update 1,001 misses again.

In [1.0.3-dev.2](https://github.com/MateoBodon/learning-from-prices-reproduction/tree/9cc1f676775f146569219a4ef8f382282cefc03a) the two persistence functions rejected every case with `e ≥ 1`. Even an expanding deviation can stay small for 1,000 updates. Change only `c` to `499975/160016` and `e` becomes `10001/10000`. Both errors still stay within 5% throughout the measured window.

### How to check the finite window

For the calculation here, use the zero start, positive rational variances, `0 < h ≤ 1`, `A = 2` and a nonnegative rational error limit. A pole at or before update 1,000 leaves no complete run to the end. Both persistence functions then raise `ValueError`.

On a defined path, subtract the fixed vector from the reconstruction above.

```math
v_K-v^*=\frac{x}{D}
\begin{pmatrix}
\delta s^*\\
-\delta s^*\\
-(1+\delta)q^*\\
-\delta z s^*
\end{pmatrix}.
```

For the coefficient error, divide the largest absolute coordinate difference by the largest absolute fixed coordinate. For the price error, divide the largest absolute price difference by the largest absolute fixed-point price on `[0.5, 1.5]`. Prices are linear in the vector and affine in the realization, so the two endpoints suffice. Each error has the form `C |x/D|`, with a different constant `C` for each measure.

- **For `e ≤ 1`**, `0 ≤ δ < 1`. The errors at odd updates never increase, and the same is true at even updates. Check the first odd and the first even update in the proposed run, when both exist.
- **For `e > 1`**, first check update 1,000. If it passes, recover `C = error(2) (e⁻² + δ)` and work backwards. For `x = n/d` with `d > 0`, the exact test is `C |n| ≤ limit |d + δ n|`. The first listed start after the last violation qualifies. If there are no violations, update 1 qualifies.

Codex derived and implemented the finite-window check. Neither published design includes a case with `e = 1`. The [certificate](../results/persistence_certificate.json) puts the smallest unstable coefficient error at update 1,000 above 65% on the grid and above 72% on the sweep. All unstable endpoints miss even the widest 5% limit. Extending the check therefore leaves the published counts unchanged.

## Verification

After [installing the dependencies](../README.md#rebuild), run `make test-partial` to compare the rational vectors directly. The separate `make audit-partial` command needs only Make and the Python standard library. It reconstructs the parameter choices, iterates the affine system in integer coordinates and compares the full coefficient vector to its stationary value by cross multiplication. It records the last violation of each limit over all 1,000 updates without invoking the closed form or assuming that two successive passes suffice.

To compare versions, use **Download raw file** for each of these four files. Save them together in a separate folder.

- [convergence.html](https://github.com/MateoBodon/MateoBodon/blob/6fe14b47764be526c64448425158a2f5d2e6413f/guides/convergence.html) and [verify_grid.py](https://github.com/MateoBodon/MateoBodon/blob/6fe14b47764be526c64448425158a2f5d2e6413f/guides/verify_grid.py)
- [Original grid](https://github.com/MateoBodon/learning-from-prices-reproduction/blob/8763c2a00d0bd16a37b6a3c4cbed2baa3aeca9ba/results/stability_grid.json), saved as `original.json`
- [Corrected grid](https://github.com/MateoBodon/learning-from-prices-reproduction/blob/9cc1f676775f146569219a4ef8f382282cefc03a/results/stability_grid.json), saved as `corrected.json`

From that folder run

```sh
python3 verify_grid.py original.json corrected.json
```

The checker compares all 32,800 pairs of listed entries and their stability labels. The tables also record whether the verdict at an individual update agrees with local stability. At updates 1, 2, 3, 10, 99 and 100, those flags changed in 11,712 of 194,400 grid comparisons and 100 of 2,400 sweep comparisons.

These checks establish agreement between implementations on the specified paths. The [MATLAB comparisons](../PROVENANCE.md#recorded-matlab-comparisons) come from a separate, earlier execution.

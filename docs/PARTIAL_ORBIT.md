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

## The size of the timing change

A mismatch of one round can cost far more than one extra update. Take `h = 0.36`, `a = 0.16`, `b = 0.64`, `c = 0.04` and `A = 2`. The corrected coefficient error stays within 1% from update 590. The earlier calculation needs 938 updates.

The correction changes how far the weights start from their limiting values. It leaves the rate of decay alone. Here the deviations in the two affine recurrences retain 144/145 of their magnitude at every step, so a difference in the starting point can persist for hundreds of rounds.

### Comparing the same round

Assume a stable path, so `0 ≤ e < 1`. Use bars for the old weights. At update `k ≥ 1`, put `x = (−e)^(k−1)`. To reconstruct [the old path](https://github.com/MateoBodon/learning-from-prices-reproduction/blob/8763c2a00d0bd16a37b6a3c4cbed2baa3aeca9ba/replication/run_analysis.py#L257-L276), pair the proxy signal weight with the first updated supply weight `q₁`. Iterating the same two affine recurrences from this mixed row gives

```math
\begin{aligned}
\bar s_k &= \frac{s^*}{1+\delta x},\\
q_1 &= q^*\frac{1+e}{1-\delta e},\\
\bar q_k &= \frac{q^*+w x}{1+\delta x},\\
w &= (1+\delta)q_1-q^*.
\end{aligned}
```

These expressions reproduce `partial_closed` in v1.0.2. The code calls the multiplier magnitude `eps` and the numerator coefficient `w` above appears there as `r`.

The coefficient error is the largest absolute coordinate difference divided by the largest absolute fixed coordinate. Call the errors before and after the correction `E_old` and `E_new`.

### Advancing the old path one step

The old signal weight at update `k + 1` equals the corrected one at `k`. The intercept and the weight on the supply shock also agree. Only the expected supply weight can give different errors at these two steps.

All four absolute errors share the factor `|y|/(1 + δy)`, where `y = (−e)^k`. Before dividing by the fixed norm, the largest error among the three matching coordinates has constant `M`. The two expected supply errors have constants `U` and `V`.

```math
\begin{aligned}
M &= \delta s^* \max(1,|z|),\\
U &= (1+\delta)(q_1-q^*),\\
V &= (1+\delta)q^*.
\end{aligned}
```

For `e > 0` the common factors cancel, leaving an exact ratio that does not depend on the update.

```math
\begin{aligned}
E_{\mathrm{old}}(k+1)&=G E_{\mathrm{new}}(k),\\
G&=\frac{\max(M,U)}{\max(M,V)}.
\end{aligned}
```

In the example, `G = 15696/1405`. The expected supply error dominates in both paths. Even after an extra round, the original error is **11.17 times as large** as the corrected error, to two decimal places.

When `G ≤ 1`, the corrected rule can gain **at most one update** if both starts exist. If the corrected rule qualifies from `j`, the old rule qualifies from `j + 1` whenever that start fits inside the window. Rounding up to the published list can make a single step look much larger.

## The last update

For the coefficient error, **every qualifying run of two or more updates survives the correction**. A run of just one update survives too if the last update is even. These statements apply on stable paths from the zero start, for the same error limit and cutoff. At `e = 0` both paths already equal the fixed point at the first output.

For `0 < e < 1`, first compare the expected supply errors at the same update. From the expressions above,

```math
\begin{aligned}
|q_k-q^*|&=\lambda_k |\bar q_k-q^*|,\\
\lambda_k &=
 \frac{(1-\delta e)(1+\delta x)}
 {(1+\delta)(1-\delta e x)}.
\end{aligned}
```

Subtracting the numerator from the denominator gives `δ(1 + e)(1 − x) ≥ 0`. That coordinate can never spoil an earlier pass.

For the other three coordinates the corrected value at `k` equals the old value at `k + 1`. Suppose the old rule passed at every update from `j` through `N`. The shift accounts for every corrected step before `N`. It remains to check the old values at `N + 1`.

- If `j < N`, the old values at `N − 1` passed. Their errors decrease separately along the odd and even updates, so the old values at `N + 1` pass too.
- If `j = N` and `N` is even, the shared error factor drops from `e^(N−1)/(1 − δe^(N−1))` at `N` to `e^N/(1 + δe^N)` at `N + 1`.

Consequently, with the actual cutoff of 1,000, a qualifying start stays eligible on either list. The first qualifying start can only move earlier or stay put.

The exception for an odd final update is real. Set `h = 0.50` and `b = c = 0.01`, keeping `a = 0.16` and `A = 2`. At update 71 the old relative error is 4.993% and the corrected error is 5.537%. If the test ended there, only the old path would qualify at 5%, and only from 71. With the actual cutoff the start moves from 133 to 132. The argument uses the largest absolute coefficient error. It gives no such guarantee for the price error.

## When a cycle stays in the band

At `(a,b,c,h,A) = (1,1/100,25/8,1/4,2)`, the multiplier is `−1`. The first two outputs differ. The third repeats the first, so the rule keeps alternating. Both states meet a 5% limit on both measures.

- On odd updates the relative errors are 26/625 for the coefficients and 5/148 for the price.
- On even updates they are 1/25 and 125/3848 respectively.

![Coefficient error alternates between 4.16% and 4%. Every even update meets the tighter 4% limit. The first odd update after the test window misses it.](finite-window.svg)

At 4%, only update 1,000 starts an unbroken run through the end of this window. The run has a single member. Update 1,001 misses again.

In [1.0.3-dev.2](https://github.com/MateoBodon/learning-from-prices-reproduction/tree/9cc1f676775f146569219a4ef8f382282cefc03a) the two persistence functions rejected every case with `e ≥ 1`. Even an expanding deviation can stay small for 1,000 updates. Change only `c` to `499975/160016` and `e` becomes `10001/10000`. Both errors still stay within 5% throughout the measured window.

### How to check the finite window

For the calculation here, use the zero start, positive rational variances, `0 < h ≤ 1`, `A = 2` and a nonnegative rational error limit. A pole at or before update 1,000 leaves no complete run to the end. Both persistence functions then raise `ValueError`.

Return to the corrected path and put `x = (−e)^K` and `D = 1 + δx`. On a defined path, subtract the fixed vector from the reconstruction above.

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

### First qualifying updates

In a clean checkout with the published grid, run

```sh
python3 replication/compare_starts.py
```

The [comparison](../replication/compare_starts.py) starts the two paths at their respective first outputs and iterates the rule with integer coordinates. Once two successive updates pass the tightest limit, each parity has passed and all remaining updates qualify. It checks stability for the entire grid and sweep, then compares the listed starts for the stable cases with the published table.

The comparison checks the SHA-256 digest of each reference before iterating. If you rebuilt the results, [retrieve the published grid separately](../ENVIRONMENT.md#comparing-the-two-formulas). Pass that file to `--corrected` to preserve both versions.

To compare both published tables after a rebuild, save the original and corrected grids linked below as `../original.json` and `../corrected.json`, outside the repository. Then export the comparison to a new CSV.

```sh
python3 replication/compare_starts.py \
  --corrected ../corrected.json \
  --original ../original.json \
  --csv ../starts.csv
```

The command writes one row per stable setting and error limit. It refuses to overwrite an existing file. In the CSV, `h_percent` is a percentage and `band` is a fraction. The `old_first_pass` and `new_first_pass` columns record a single pass. The `old` and `new` columns give the first start of an unbroken run. The `shift_factor` column gives the exact ratio [derived above](#advancing-the-old-path-one-step). It is empty when everyone is informed and both errors are zero.

### Listed starts in the offline guide

Save these four files together in a separate folder. On GitHub, choose **Download raw file**. On a phone, open **More file actions** and choose **Download**. Both tables arrive with the same name, so rename the first before saving the second.

- [convergence.html](https://github.com/MateoBodon/MateoBodon/blob/0883f2bb0586974608777af8882fc9a55807d882/guides/convergence.html) and [verify_grid.py](https://github.com/MateoBodon/MateoBodon/blob/0883f2bb0586974608777af8882fc9a55807d882/guides/verify_grid.py)
- [Original grid](https://github.com/MateoBodon/learning-from-prices-reproduction/blob/8763c2a00d0bd16a37b6a3c4cbed2baa3aeca9ba/results/stability_grid.json), saved as `original.json`
- [Corrected grid](https://github.com/MateoBodon/learning-from-prices-reproduction/blob/9cc1f676775f146569219a4ef8f382282cefc03a/results/stability_grid.json), saved as `corrected.json`

From that folder run

```sh
python3 verify_grid.py original.json corrected.json
```

The checker compares all 32,800 pairs of listed entries and their stability labels. The tables also record whether the verdict at an individual update agrees with local stability. At updates 1, 2, 3, 10, 99 and 100, those flags changed in 11,712 of 194,400 grid comparisons and 100 of 2,400 sweep comparisons.

These checks establish agreement between implementations on the specified paths. The [MATLAB comparisons](../PROVENANCE.md#recorded-matlab-comparisons) come from a separate, earlier execution.

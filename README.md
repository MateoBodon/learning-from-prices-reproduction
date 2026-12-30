# Learning from Prices

In [Francesca Bastianello and Paul Fontanier’s model](https://doi.org/10.1093/restud/rdae059), some traders observe a signal about the value of an asset. Others try to infer it from the price. Each round of reasoning changes how much weight the price gives to the signal and to expected supply.

An earlier formula in this reproduction took those weights from different rounds. In **6,660** comparisons on the stable grid, the corrected rule stayed within the error limit sooner even though the published table gives the same start for both paths. In the largest of these changes, the qualifying run began **348 updates earlier**.

## Timing on the published grid

The test asks when the relative error in the coefficients falls within a limit and stays there through update 1,000. In the example below, a single check at update 586 would suggest that the corrected rule had already reached 1% accuracy.

| Update | Old | New |
| --- | ---: | ---: |
| First within 1% | 938 | 586 |
| Within 1% through 1,000 | 938 | 590 |
| First listed start | 1,000 | 1,000 |

The error rises above 1% again at updates 587 and 589. The unbroken run starts at 590. The published table allows twelve starts and jumps from 500 to 1,000. Both paths therefore get the same listed start.

Here 36% of traders observe the signal and risk aversion is 2. The prior variance is 0.16, the variance of the noise in the signal is 0.64 and the variance of the supply shock is 0.04. The [derivation](docs/PARTIAL_ORBIT.md#the-size-of-the-timing-change) explains why a mismatch of one round can cost hundreds of updates. The [results](RESULTS.md#timing-at-four-error-limits) show how often the listed starts conceal a change across the grid.

In the [interactive grid](https://github.com/MateoBodon/MateoBodon/blob/0883f2bb0586974608777af8882fc9a55807d882/guides/convergence.html), switch between **Every update** and **Listed starts**. The chart below the grid shows another case where an even update passes and the next odd one misses. For the corrected rule on a stable path from zero, [a pass on an odd update guarantees that every later update passes](https://github.com/MateoBodon/MateoBodon/blob/0883f2bb0586974608777af8882fc9a55807d882/guides/persistence.md).

To try the grid, choose **Download raw file** on GitHub and open the saved HTML file in a browser. On a phone, tap **More file actions** beside the filename and choose **Download**. The [online note](https://mateobodon.com/work/learning-from-prices) traces the error in the earlier formula.

## A cycle that passes a finite test

A price rule can meet a 5% error limit for a thousand updates and still never converge. Here the weights alternate between two states. The relative error is 4.16% on odd updates and exactly 4% on even ones.

![Odd updates miss the 4% limit. Even updates meet it. A vertical line marks the end of the test at update 1,000.](docs/finite-window.svg)

Now require the error to stay at or below 4% from a chosen update through 1,000. Only the last update qualifies. Extend the test through 1,001 and no start qualifies.

This [two-cycle](docs/PARTIAL_ORBIT.md#when-a-cycle-stays-in-the-band) lies outside the published grid. On the grid, the same [1,833 settings](docs/FIGURE_DESCRIPTIONS.md#figure-1-stability-regions) remain locally unstable under both formulas.

A [separate calculation with private signals](RESULTS.md#price-differences-and-reference-prices) compares two pricing rules. The same first-round price difference gives 16.64% or 23.41% depending on the reference price. The [figure guide](docs/FIGURE_DESCRIPTIONS.md) connects both models to their equations and source tables.

## Versions and sources

This software accompanies Mateo Bodon’s preprint [*When Finite Learning Looks Reliable: Equilibrium Consistency and Iteration Dynamics in Learning from Prices*](https://doi.org/10.21203/rs.3.rs-10743822/v1). The preprint’s timing results predate the correction.

- [v1.0.2](https://github.com/MateoBodon/learning-from-prices-reproduction/tree/v1.0.2) preserves the earlier implementation.
- [1.0.3-dev.2](https://github.com/MateoBodon/learning-from-prices-reproduction/tree/9cc1f676775f146569219a4ef8f382282cefc03a) corrected the first update. It changed 13,125 of 32,400 listed entries on the grid and 120 of 400 on a separate sweep.
- **1.0.3-dev.3**, the development build here, also handles cycles and expanding paths over a finite window. That extension leaves every grid and sweep entry intact.

The Python build preserves [selected MATLAB comparisons](provenance/recorded_source_checks.json) from an earlier run under the label `RECORDED_NOT_REGENERATED`. The [source record](PROVENANCE.md) identifies the routines and figures checked.

## Rebuild

In a clean checkout, run these commands from the project root with Python 3.12 and Make. Both use only the standard library.

```sh
python3 replication/compare_starts.py
make audit-partial
```

The first command follows both formulas on stable paths and reproduces the example above. The [timing comparison](docs/PARTIAL_ORBIT.md#first-qualifying-updates) can also check the original table and export the results. The second command independently checks the current grid and sweep at every update, including unstable paths.

For a full rebuild, use Python 3.12.2 with `qpdf`, `pdffonts` and `pdfinfo` on your path. Poppler supplies the last two programs. Run these commands in a POSIX shell.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
make release
```

`make release` replaces the generated files, rebuilds and verifies the analysis, then writes the archive, its SHA-256 checksum and the [manifest](RELEASE_MANIFEST.json) under `dist/`. After installation the calculations run offline. For a quicker check, `make test-partial` tests the first two coefficient vectors, the two-cycle chart, limiting cases and poles.

On [macOS and Ubuntu](ENVIRONMENT.md#the-same-calculation-on-two-systems), the two builds agreed on every listed decision. Some logarithms differed in the last digit. If the timing comparison rejects a rebuilt file, [use a separate copy of the published grid](ENVIRONMENT.md#comparing-the-two-formulas) and keep your local results.

## Use of generative AI tools

Mateo Bodon [personally reviewed and approved every result in 1.0.3-dev.2](https://github.com/MateoBodon/learning-from-prices-reproduction/blob/9cc1f676775f146569219a4ef8f382282cefc03a/README.md#use-of-generative-ai-tools). Codex implemented and tested the corrections and the finite-window extension, including the two-cycle example. Codex also derived the comparison of first qualifying updates, checked both builds and prepared the code for Table 2, the input checks, figure layouts and documentation.

**Original release (v1.0.2).**

Generative-AI tools served as supplementary research and technical aids during
literature review, for assistance with programming syntax and package use
during code development, and for secondary and adversarial checks of
mathematical derivations, code, and reproducibility materials. Mateo Bodon
determined the research questions, methods, mathematical arguments,
implementation, interpretation, and wording; independently reviewed the
cited sources and every reported equation, result, figure, table, code file,
and statement in the prepared public materials; and accepts full responsibility
for the work.

## Citation and license

See [CITATION.cff](CITATION.cff) and the [BSD 3-Clause license](LICENSE).
The [notice](NOTICE.md) explains which third-party materials remain
outside that license.

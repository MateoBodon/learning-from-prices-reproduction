# Learning from Prices

A price rule can pass a 5% error test for a thousand updates and still never converge. In the example below, its weights alternate between two states. The relative error in the coefficients is 4.16% on every odd update and exactly 4% on every even one.

![Odd updates miss the 4% limit. Even updates meet it. A vertical line marks the end of the test at update 1,000.](docs/finite-window.svg)

Now require the error to stay at or below 4% from a chosen update through 1,000. Only the last update qualifies. Extend the test through 1,001 and no start qualifies.

This [exact two-cycle](docs/PARTIAL_ORBIT.md#when-a-cycle-stays-in-the-band) lies outside the grid in this reproduction of Francesca Bastianello and Paul Fontanier’s [*Expectations and Learning from Prices*](https://doi.org/10.1093/restud/rdae059). A finite test measures how closely the rule tracks its fixed point over the chosen interval.

## Timing on the published grid

Some traders see a signal about the value of an asset. Others try to infer it from the price. Each round of reasoning updates the weights on the signal and on expected supply.

An earlier formula in this reproduction combined weights from different rounds. Taking both from the same round changed when the error stayed within a given limit for **5,823 of 8,100 settings**. The same 1,833 settings remained locally unstable.

Consider a stable case where 36% of traders are informed, risk aversion is 2 and all three variances equal 0.16. The old calculation still missed the 0.1% error limit at update 1,000. The corrected calculation last missed at update 898.

- **899** is the first update from which the error stays within 0.1% through update 1,000.
- **1,000** is the first qualifying start on the published list. Starting at 500, the previous choice on the list, would include the miss at 898.

[Explore the grid](https://mateobodon.com/work/learning-from-prices) · [Trace the first update](docs/PARTIAL_ORBIT.md#a-two-line-diagnostic) · [Count unstable settings by hand](docs/FIGURE_DESCRIPTIONS.md#figure-1-stability-regions)

The [results](RESULTS.md) compare four error limits and explain how two reference prices turn the same absolute difference into 16.64% and 23.41% in a separate model with private signals. The [figure guide](docs/FIGURE_DESCRIPTIONS.md) connects each result to its equations and source tables.

## Versions and sources

This software accompanies Mateo Bodon’s preprint [*When Finite Learning Looks Reliable: Equilibrium Consistency and Iteration Dynamics in Learning from Prices*](https://doi.org/10.21203/rs.3.rs-10743822/v1). Its timing results predate the correction.

- [v1.0.2](https://github.com/MateoBodon/learning-from-prices-reproduction/tree/v1.0.2) preserves the earlier implementation.
- [1.0.3-dev.2](https://github.com/MateoBodon/learning-from-prices-reproduction/tree/9cc1f676775f146569219a4ef8f382282cefc03a) corrected the first update. It changed 13,125 of 32,400 timing entries on the grid and 120 of 400 on a separate sweep.
- **1.0.3-dev.3**, the development build here, also handles cycles and expanding paths over a finite window. That extension leaves every grid and sweep entry intact.

The Python build preserves [selected MATLAB comparisons](provenance/recorded_source_checks.json) from an earlier run under the label `RECORDED_NOT_REGENERATED`. The [source record](PROVENANCE.md) identifies the routines and figures checked.

## Rebuild

From the repository root, check the committed grid and sweep with Make and the Python 3.12 standard library.

```sh
make audit-partial
```

This independent check iterates the rule in integer coordinates without calling the closed form. The reference run agreed on all 32,800 timing decisions. The [verification note](docs/PARTIAL_ORBIT.md#verification) explains how to compare the versions directly.

For a full rebuild, use Python 3.12.2 with `qpdf`, `pdffonts` and `pdfinfo` on your path. Poppler supplies the last two programs. Run these commands in a POSIX shell.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
make release
```

`make release` replaces the generated files, rebuilds and verifies the analysis, then writes the archive, its SHA-256 checksum and the [manifest](RELEASE_MANIFEST.json) under `dist/`. After installation the calculations run offline. For a quicker check, `make test-partial` tests the first two coefficient vectors, the two-cycle chart, limiting cases and poles.

The [environment notes](ENVIRONMENT.md) explain how to compare builds across systems and why the [hosted run at 4f08394](https://github.com/MateoBodon/learning-from-prices-reproduction/actions/runs/52278956992) stopped during Python setup.

## Use of generative AI tools

Mateo Bodon [personally reviewed and approved every result in 1.0.3-dev.2](https://github.com/MateoBodon/learning-from-prices-reproduction/blob/9cc1f676775f146569219a4ef8f382282cefc03a/README.md#use-of-generative-ai-tools). Codex implemented and tested the corrections and the finite-window extension, including the two-cycle example. Subsequent work by Codex includes the code for Table 2, the system comparison, figure layouts and documentation.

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

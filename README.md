# Learning from Prices

[Results](RESULTS.md) · [Figures](docs/FIGURE_DESCRIPTIONS.md) · [Derivation](docs/PARTIAL_ORBIT.md) · [Rebuild](#rebuild) · [Provenance](PROVENANCE.md)

**When do the weights in a price rule get close to a fixed point
and stay close through update 1,000?** The original calculation paired
weights from different steps. Fixing it changed **13,125 of 32,400**
answers on the grid.
The same **1,833 of 8,100** settings remained locally unstable.

The model comes from Francesca Bastianello and Paul Fontanier’s
*Expectations and Learning from Prices*. The price rule assigns weights
to a signal and to the expected supply of an asset.

## What changed in the reproduction?

Starting from zero, the benchmark calculation uses a provisional
signal weight of `4/9`. The first update returns `68/103` for the
signal and `16/103` for mean supply. The old formula paired `4/9`
with `16/103`. Both weights must come from the same update.

Each setting has four limits on relative coefficient error, **5%,
1%, 0.1% and 0.01%**. For each limit, find the first listed update
from which every update through **1,000** meets the limit. If the
last update misses, no start qualifies. A single setting can account
for as many as four changed answers.

| Comparison | Count |
| --- | ---: |
| Grid settings with a change | 5,823 of 8,100 |
| Changed answers on the separate sweep | 120 of 400 |
| Disagreements with the forward calculation | 0 of 32,800 |

An independent forward calculation checks all 8,200,000 updates
across the grid and sweep, including the steps between listed starts.
[Explore the grid](https://mateobodon.com/work/learning-from-prices)
to see which settings changed, or [count the unstable settings by hand](docs/FIGURE_DESCRIPTIONS.md#figure-1-stability-regions).

- [v1.0.2](https://github.com/MateoBodon/learning-from-prices-reproduction/tree/v1.0.2)
  preserves the earlier release.
- [1.0.3-dev.2](https://github.com/MateoBodon/learning-from-prices-reproduction/tree/9cc1f676775f146569219a4ef8f382282cefc03a)
  corrected the first update. The change counts compare these two versions.
- **1.0.3-dev.3**, the development build here, also tests cycles and
  expanding paths over a finite window. That change leaves every grid
  and sweep entry intact. [Check the two tables](docs/PARTIAL_ORBIT.md#verification)
  or [trace an update by hand](docs/PARTIAL_ORBIT.md#a-two-line-diagnostic).

## Can a cycle pass the test?

This [exact two-cycle](docs/PARTIAL_ORBIT.md#when-a-cycle-stays-in-the-band)
is a mathematical counterexample **outside the published grid**.
The coefficient error alternates between 4.16% and 4.00% forever.
The weights never settle, yet every update meets a 5% limit.

![A two-cycle alternates between 4.16% and 4.00% coefficient error. Update 1,000 meets a 4% limit and 1,001 misses it.](docs/finite-window.svg)

At **4%**, only update 1,000 starts an unbroken run to the end of
that window. Extend the window through 1,001 and no start qualifies.

## Scope

This software accompanies Mateo Bodon’s manuscript *When Finite Learning
Looks Reliable: Equilibrium Consistency and Iteration Dynamics in Learning
from Prices*. The earlier counts in the manuscript predate this
correction. The manuscript, external archives and cited article remain
unchanged.

The [results](RESULTS.md) separate the equilibrium in the article from
the fixed point of a deposited routine. They explain why the same
first-update price gap can appear as **16.64% or 23.41%** depending on
the reference price.

The 1,833 unstable paths approach a singular boundary where the
signal weight vanishes. At exactly zero, the update uses a special starting
rule that gives a nonzero weight. The limit therefore fails the
fixed-point test.

The Python code regenerates this repository’s calculations, figures
and tables. Exact arithmetic determines the classifications. The
[recorded MATLAB checks](provenance/recorded_source_checks.json) come
from an earlier execution and carry the label `RECORDED_NOT_REGENERATED`.
The third-party source and manuscript are excluded.

## Rebuild

From the repository root, **Python 3.12 and its standard library** suffice
to check the committed grid and sweep. The audit uses integer arithmetic
and never calls the closed-form solution.

```bash
make audit-partial
```

For a full rebuild, use Python 3.12.2 with `qpdf`, `pdffonts` and `pdfinfo`
on PATH. Poppler supplies the last two programs. A [hosted run](https://github.com/MateoBodon/learning-from-prices-reproduction/actions/runs/52232643925)
stopped while setting up Python, before the checks began.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
make test-partial
make release
```

`make test-partial` covers the first two vectors, the two-cycle,
nearby parameter values, poles and the chart above. `make release`
runs `make rebuild`, verifies the generated files and writes the archive,
its SHA-256 digest and a manifest under `dist/`. These targets use local
files after installation. A rebuild replaces only the listed generated
files. To recreate the chart by itself, run
`python replication/plot_cycle.py > dist/cycle.svg` after the release build.

Use the [manifest](RELEASE_MANIFEST.json) to check a specific copy.
When comparing builds across systems, start with the [exact results](RESULTS.md).
[Display values and graphics](ENVIRONMENT.md) can differ even when every
decision agrees.

## Use of generative AI tools

Mateo Bodon
[personally reviewed and approved every result in 1.0.3-dev.2](https://github.com/MateoBodon/learning-from-prices-reproduction/blob/9cc1f676775f146569219a4ef8f382282cefc03a/README.md#use-of-generative-ai-tools).
Codex implemented and tested the corrections and the finite-window
extension, including the two-cycle example. Its later work includes the
figure guide, the Figure 3 layout, the code that calculates Table 2 and
the comparison between systems.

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

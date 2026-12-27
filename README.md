# Learning from Prices

[Results](RESULTS.md) · [Derivation and corrections](docs/PARTIAL_ORBIT.md) · [Rebuild](#rebuild) · [Provenance](PROVENANCE.md)

**If the first thousand updates stay close to a fixed point, has the
model converged?**

Consider a price rule that puts weight on a signal and on the expected
supply of an asset. Each round of learning changes those weights. In the
example below, the normalized coefficient error alternates between
4.16% and 4.00% forever. Both values clear a 5% test from the first
update. The rule never settles on one set of weights.

![A two-cycle alternates between 4.16% and 4.00% coefficient error. Update 1,000 meets a 4% limit and 1,001 misses it.](docs/finite-window.svg)

Tighten the limit to **4%**. Now the only starting point that passes
through update 1,000 is update 1,000 itself. Extend the window by one
step and even that answer disappears. The [exact two-cycle](docs/PARTIAL_ORBIT.md#when-a-cycle-stays-in-the-band)
is a constructed test outside the published grid.

## What changed in the reproduction?

At the benchmark, the calculation starts with a provisional signal
weight of `4/9`. The first call returns `68/103`. The original shortcut
combined that provisional signal weight with a supply weight from the
next step. Recomputing both at the same step changed many answers about
**when** the path stays close. The long-run stability count held up.

| Test | Result after aligning the first update |
| --- | ---: |
| Persistent-band decisions changed on the grid | 13,125 of 32,400 |
| Decisions changed on the separate sweep | 120 of 400 |
| Unstable grid settings | 1,833 of 8,100, unchanged |
| Disagreements with an independent forward calculation | 0 of 32,800 |

A decision asks for the first **listed** starting point after which
every update through 1,000 meets a given error limit. Each parameter
setting produces four decisions, one per limit. The forward check visits
all 8,200,000 updates across the grid and sweep, including the steps
between listed starting points.

- [v1.0.2](https://github.com/MateoBodon/learning-from-prices-reproduction/tree/v1.0.2)
  preserves the earlier release.
- [1.0.3-dev.2](https://github.com/MateoBodon/learning-from-prices-reproduction/tree/9cc1f676775f146569219a4ef8f382282cefc03a)
  corrected the first update. The counts above compare these two versions.
- **1.0.3-dev.3**, the development build here, also tests cycles and
  expanding paths over a finite window. That change leaves every grid
  and sweep entry intact. [Check the two tables](docs/PARTIAL_ORBIT.md#verification)
  or [trace an update by hand](docs/PARTIAL_ORBIT.md#a-two-line-diagnostic).

## Scope

This software accompanies Mateo Bodon’s manuscript *When Finite Learning
Looks Reliable: Equilibrium Consistency and Iteration Dynamics in Learning
from Prices*. These corrections apply to the software. They leave the
manuscript, external archives and cited article untouched.

The [results](RESULTS.md) separate the equilibrium in the article from
the fixed point of a deposited routine. They also show where the 1,833
unstable paths go. They approach a singular boundary where the signal
weight vanishes. At exactly zero, the update uses a special starting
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
on PATH. Poppler supplies the last two programs. A previous [hosted
run](https://github.com/MateoBodon/learning-from-prices-reproduction/actions/runs/52056453989)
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

The [figure guide](docs/FIGURE_DESCRIPTIONS.md) describes the four
research figures. The [manifest](RELEASE_MANIFEST.json) lists digests
for each file it covers.

## Use of generative AI tools

OpenAI Codex implemented both corrections and their checks. Mateo Bodon
[personally reviewed and approved every result in 1.0.3-dev.2](https://github.com/MateoBodon/learning-from-prices-reproduction/blob/9cc1f676775f146569219a4ef8f382282cefc03a/README.md#use-of-generative-ai-tools).
The later two-cycle example, figure, finite-window code, tests and
explanation in this build are Codex work.

The following disclosure concerns the previously released v1.0.2 materials.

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

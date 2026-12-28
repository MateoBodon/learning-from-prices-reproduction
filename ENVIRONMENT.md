# Reference environment

The reference build used the following versions.

- Python 3.12.2
- NumPy 2.2.6
- Matplotlib 3.9.2
- SymPy 1.13.1
- mpmath 1.3.0
- Poppler 26.06.0 for PDF inspection
- GNU Make 3.81
- macOS 26.5.1 on Apple silicon

## How to compare rebuilds

The Makefile fixes the time zone, locale, Python hash seed, Matplotlib
backend and source date. It disables user-site packages and bytecode
caches. The [manifest](RELEASE_MANIFEST.json) identifies the exact
files in one build. Verify the hashes against the files that produced
them.

Across systems, compare the rational values, classifications and
tables directly. The [integer audit](replication/audit_partial.py)
checks when each path enters an error band without using the
logarithms drawn in Figure 2.

For example, builds of [01d4424](https://github.com/MateoBodon/learning-from-prices-reproduction/tree/01d442400a113ce79e282ceef763f99947902135)
on Apple silicon and in a local x86-64 Ubuntu 24.04.5 guest agreed
on all 32,800 timing decisions and all four CSV and LaTeX table
pairs. Five result files differed only in displayed base-ten
logarithms. The largest difference was 10⁻¹³ in log units.

The four PDFs gave identical text and rendered identically at
144 dpi on the same Poppler installation. The PNG for Figure 3
differed at 273 of 2,192,799 pixels, by at most two levels on an
eight-bit channel.

Those measurements refer to the linked revision, before the new
layout of [Figure 3](docs/FIGURE_DESCRIPTIONS.md#figure-3-pole-geometry).
The guest used the [Linux build of Python 3.12.2](https://github.com/actions/python-versions/releases/tag/3.12.2-11057786931)
with offline packages. A local run does not exercise GitHub’s hosted setup.

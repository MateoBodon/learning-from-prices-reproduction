# Rebuilding and comparing results

Compare the exact fractions, stability classifications and timing entries first. The same answers can produce different file hashes on two systems. The [integer audit](replication/audit_partial.py) uses cross multiplication, so rounding in the logarithms plotted in [Figure 2](docs/FIGURE_DESCRIPTIONS.md#figure-2-finite-iteration-error) cannot affect its verdicts.

## Local setup

The [rebuild commands](README.md#rebuild) use Python 3.12.2 and GNU Make. The [requirements file](requirements.txt) pins NumPy 2.2.6, Matplotlib 3.9.2, SymPy 1.13.1 and mpmath 1.3.0. PDF checks use `qpdf` and Poppler’s `pdffonts` and `pdfinfo`.

The original reference build ran on Apple silicon with macOS 26.5.1, GNU Make 3.81 and Poppler 26.06.0. The current figures and local archive were built on Apple silicon with macOS 27.2, the same Python and package versions, GNU Make 3.81, Poppler 26.06.0 and qpdf 12.3.2.

The [Makefile](Makefile) fixes the time zone, locale, Python hash seed, Matplotlib backend and source date. It disables user-site packages and bytecode caches. The [manifest](RELEASE_MANIFEST.json) identifies the exact files from a particular build. To verify a local package against its own manifest and checksum, run this command after `make release`.

```sh
python replication/verify_release.py
```

## How to compare rebuilds

A comparison at [01d4424](https://github.com/MateoBodon/learning-from-prices-reproduction/tree/01d442400a113ce79e282ceef763f99947902135) used Apple silicon and a local x86-64 Ubuntu 24.04.5 guest. Both systems agreed on all 32,800 timing entries and all four pairs of CSV and LaTeX tables. Five result files differed only in displayed base-ten logarithms. The largest difference was 10⁻¹³ in log units.

The four PDFs produced identical text and matched pixel for pixel at 144 dpi on the same Poppler installation. The PNG for Figure 3 differed at 273 of 2,192,799 pixels, by at most two levels on an eight-bit channel.

Those measurements apply to the linked revision, before the current figure layouts. The guest used the [Linux build of Python 3.12.2](https://github.com/actions/python-versions/releases/tag/3.12.2-11057786931) with offline packages. The separate [GitHub Actions run](https://github.com/MateoBodon/learning-from-prices-reproduction/actions/runs/52278956992) on Ubuntu 26.04 stopped during Python setup, before any calculation ran.

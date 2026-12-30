# Rebuilding and comparing results

Two computers can agree on when the learning rule meets its error limit and still produce different files. The rule depends on exact fractions. The figures also use logarithms, and the last digit of a logarithm can vary across systems.

## Checking a local build

Run this command from the project root to check the grid in `results/`, before or after a rebuild.

```sh
make audit-partial
```

The [independent calculation](replication/audit_partial.py) follows all 1,000 updates for each of the 8,200 settings, including unstable paths. It uses integer arithmetic to check stability, the reported limiting behavior and the timing decisions at four error limits. An update number must be an integer. For example, the number `1` means that every update passed the test. A yes or no flag cannot identify the first qualifying update.

## Comparing the two formulas

The [timing comparison](replication/compare_starts.py) counts the cases where the correction moved the start of an uninterrupted run even though the published table lists the same start. The program checks the exact file digest of each published grid it uses. A local rebuild can change that digest.

In a clean checkout, run `python3 replication/compare_starts.py`. If you have already run `make release`, use the following commands in a Git checkout of this version. They read the published grid into a temporary directory and leave your results in place.

```sh
ref=$(mktemp -d)
git show HEAD:results/stability_grid.json > "$ref/grid.json"
python3 replication/compare_starts.py \
  --corrected "$ref/grid.json"
```

If you started from a ZIP, use **Download raw file** on the [published grid](https://github.com/MateoBodon/learning-from-prices-reproduction/blob/f51004192a6d748e57d78349b86ab7bca481f5bf/results/stability_grid.json). On a phone, choose **More file actions → Download**. Save the grid outside the project and pass its path to `--corrected`. You can also [check the original grid and export the comparison](docs/PARTIAL_ORBIT.md#first-qualifying-updates).

## The same calculation on two systems

At [revision f510041](https://github.com/MateoBodon/learning-from-prices-reproduction/tree/f51004192a6d748e57d78349b86ab7bca481f5bf), the macOS and Ubuntu builds agreed on all 32,800 listed decisions. Both produced identical CSV and LaTeX tables. Their exports of the first qualifying updates also matched byte for byte.

The largest difference in a displayed logarithm was 10⁻¹³. Consider the case where 16% of traders observe the signal, the noise variance is 0.08 and the supply variance is 0.02. At update 1,000, both systems put the coefficient error at 132%, well above the widest limit of 5%. No listed start qualified.

The discrepancy appears in a separate diagnostic. The path is so close to a singular boundary that the program reports the distance on a base-ten log scale. The Mac printed −623.3264315365942 and Ubuntu printed −623.3264315365943. That last digit plays no part in the timing test.

All four PDFs gave identical text and pixels when rendered at 144 dpi with the same copy of Poppler. The pixels also matched in three of the four PNGs. In Figure 3, 609 of 3,663,378 pixels differed by one level in an eight-bit channel.

The test used an Apple silicon Mac running macOS 27.2 and an x86-64 Ubuntu 24.04.5 guest emulated on that Mac. The guest used the [Linux distribution of Python 3.12.2](https://github.com/actions/python-versions/releases/tag/3.12.2-11057786931). A separate [GitHub Actions run](https://github.com/MateoBodon/learning-from-prices-reproduction/actions/runs/52658394022) on Ubuntu 26.04 stopped during Python setup, before any calculation ran.

## Full build and archive

The [build instructions](README.md#rebuild) use Python 3.12.2, GNU Make, `qpdf` and Poppler’s `pdffonts` and `pdfinfo`. The [package versions](requirements.txt) include NumPy 2.2.6, Matplotlib 3.9.2, SymPy 1.13.1 and mpmath 1.3.0. The Mac build used GNU Make 3.81, Poppler 26.06.0 and qpdf 12.3.2. The [earlier record](https://github.com/MateoBodon/learning-from-prices-reproduction/blob/f51004192a6d748e57d78349b86ab7bca481f5bf/ENVIRONMENT.md) covers the original reference system and an earlier set of figures.

The [Makefile](Makefile) fixes the time zone, locale, Python hash seed, Matplotlib backend and source date. It disables user-site packages and bytecode caches. After `make release`, verify the archive against its own [manifest](RELEASE_MANIFEST.json) and checksum.

```sh
python replication/verify_release.py
```

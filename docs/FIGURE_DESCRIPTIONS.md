# Figure descriptions

## Figure 1: Stability regions

A nine-by-nine heatmap reports the number of unstable partial-revelation
weights among 100 values at each signal-variance and noise-variance exponent
pair. Every cell contains its count as text, and a labeled color bar runs from
zero to 100. The prespecified grid contains 6,267 stable and 1,833 unstable
parameter cells.

## Figure 2: Finite-iteration error

Six distinctly colored, marked, and dashed curves plot relative coefficient
error across partial-revelation weights for iterations 1, 2, 3, 10, 99, and
100. The vertical axis is logarithmic. A shaded band marks the asymptotically
unstable interval from 0.06 through 0.44, and a vertical line marks the
displayed benchmark at 0.60. Each K counts returned map updates. The
logarithmic display clips errors below `10^-18` to its floor, including the
exact zeros at weight 1. The result files distinguish those cases.

## Figure 3: Pole geometry

The left panel plots the reduced update `w' = -w/t`, identifies the true pole,
the chart-infinity location (`w=1`, representing the point at infinity in the
original `y` coordinate), and four finite preimages. The right panel plots
the magnitude of the reduced coordinate over 20 updates for contraction,
two-cycle, and expansion cases, using distinct colors, markers, and line
styles.

## Figure 4: Private-map paths

The left panel compares the mean-supply loading over 20 map applications under
the article/updater-H residual and the distinct deposited fixed-point-routine
residual. Horizontal
lines show their distinct fixed loadings. The right panel shows the absolute
price-function gap over realizations from 0.5 to 1.5 at iterations 1, 10, and
20, together with the fixed-point constant-coefficient gap.

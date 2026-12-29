# Model, software and source comparisons

The Python analysis implements the model in Francesca Bastianello and Paul Fontanier’s [*Expectations and Learning from Prices*](https://doi.org/10.1093/restud/rdae059), *The Review of Economic Studies* 92(3), 1341–1374 (2025). Their [online appendix](https://paulfontanier.github.io/papers/onlineappendix_PETinGE_BF_Restud.pdf) develops the role of higher-order beliefs in Section D, partially revealing prices in Section F and private signals in Section G.

The equilibrium equations, recurrence and stability boundary come from the authors’ work. This repository examines how implementations agree, how many updates an error test requires and what happens when a rule reaches a zero denominator. [Table 4](tables/table4_claim_boundary.csv) gives the scope of each comparison.

## The first update

In the authors’ [replication package, version 1](https://doi.org/10.5281/zenodo.10780393), `programs/klevelupdating.m` substitutes provisional weights for a zero input before it returns the first updated vector. The driver in `programs/main_figures.m` stores that vector and passes it to the next call.

The [first-update correction](docs/PARTIAL_ORBIT.md#a-two-line-diagnostic) concerns the earlier closed form in this Python reproduction. The code in the deposit already followed the convention used by the direct calculation.

## The fixed-point routine

A separate question concerns the denominator in the model with private signals. The deposited fixed-point routine returns a different weight on expected supply from the one implied by the article’s update. The [comparison](RESULTS.md#the-weight-on-expected-supply) shows the effect of using each denominator.

The plotting driver assigns the output of the fixed-point routine but never reads that value again. Changing it alone would therefore leave the original plots unchanged.

## Recorded MATLAB comparisons

The [execution record](provenance/recorded_source_checks.json) and [Table 1](tables/table1_source_custody.csv) preserve comparisons from one run of the unmodified deposit in MATLAB R2023b Update 11. The run returned normally and produced eleven figure objects. Seven nonlinear solves reported problems converging.

- For objects 10 and 11, which correspond to Figures 6 and 8 of the online appendix, the largest absolute difference between plotted values was about 4.44 × 10⁻¹⁶.
- For the coefficient vector from the deposited denominator, the largest absolute difference was about 4.93 × 10⁻¹³.

The comparison excludes objects 1 through 9. The Python build reads the recorded numbers without running MATLAB. It labels these entries `RECORDED_NOT_REGENERATED`.

## Source archive and rights

The recorded SHA-256 digest of the authors’ [Zenodo v1 archive](https://zenodo.org/records/10780393) is `812151e7045c7b16478a6023d48dc1bbe2f7802d0d5d0c9ca010991af9d367c6`.

The record displayed no license value when checked. The archive and its files remain outside this distribution. See the [rights notice](NOTICE.md) and [bibliographic entries](references.bib).

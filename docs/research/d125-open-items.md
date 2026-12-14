# Open items of d125: analysis for the maintainer's decision (10 December 2026)

This note analyses five open items of decision d125 that need a choice, not a source. Each section
states what was checked, the numbers, the options and their consequences. Nothing here changes the
code. The numbers come from the regression snapshot of `main` after #148 (`--models all`, every
workbook) and from the article ranking built from it.

The MSWT item is closed separately: its U2 conversion $a' = a/(2-a)$ is correct, and the
documentation is fixed in PR #149.

## Decisions (14 December 2026)

The maintainer decided the five items; each has its own decision record and pull request.

| Item | Decision | Record | Effect on the numbers |
|---|---|---|---|
| 1. CARSPA frame | (a) published method in the specimen frame only; refused on FE and load-history inputs (`requires_specimen_frame`) | d134 | none |
| 2. LIU2025 tie | (b) larger normal stress peak, also on a 3-D cone (`tie_key_on_planes`) | d135 | at most 4e-9 (relative) |
| 3. SE of Z | (a) cell SE and lambda kept; dataset-level paired bootstrap reported beside them, pairs on their shared datasets | d137 | new files only |
| 4. k > 15 | (b) threshold on the stress-equivalent slope `dp_degree * k` | d136 | none |
| 5. Regression direction | (c) ln DP on ln N kept; the ASTM E739 sensitivity is reported (section 5) | d138 | none |

On item 1 the maintainer asked whether the frame dependence is a property of the method or a
defect that a frame-invariant variant could remove. The free-surface normal is physical (cracks
start at the surface), but averaging Euler angles in a fixed frame is not frame-invariant. The
frame-invariant variant is a different criterion that its own paper does not support (index $I$
of Tables 2-4 off by 32-34 points), so the published method is kept within its frame.

The analysis below is the state before the decisions (10 December 2026, before d133).

## 1. CARSPA depends on the frame out of phase

**Finding.** CARSPA averages Euler angles of the principal directions in a fixed frame and folds
them into its first octant (Carpinteri et al. 1999, reductions 1 and 2). The result therefore
depends on how that frame is oriented whenever the principal directions rotate, that is out of
phase. This is a property of the published method, not an implementation error:
`tests/methods/test_carspa.py` reproduces Tables 2-4 in the specimen frame (Y = axis, Z = normal
to the free surface).

$\sigma_{eq}$ for $\sigma_a = 300$, $\tau_a = 180$ MPa, $\sigma_{af} = 400$, $\tau_{af} = 260$ MPa,
$m_\sigma = 10$, with the frame rotated by the angle shown (in degrees):

| $\beta$ | rotation about | 0 | 15 | 30 | 45 | 60 | 90 | 180 |
|---|---|---|---|---|---|---|---|---|
| 0 | surface normal | 404.8 | 404.8 | 404.8 | 404.8 | 404.8 | 404.8 | 404.8 |
| 45 | surface normal | 399.6 | 400.0 | 378.2 | 378.0 | 378.0 | 378.0 | 399.6 |
| 90 | surface normal | 377.0 | 352.0 | 344.3 | 343.7 | 343.1 | 311.8 | 377.0 |
| 90 | specimen axis | 377.0 | 377.1 | 377.1 | 377.1 | 377.1 | 311.8 | 377.0 |

A canonical frame does not help. Taking the principal frame at the instant of largest
$\sigma_1$ as the fixed frame makes the result frame-invariant, but it destroys the reproduction
of Tables 2-4: the largest error on the index $I$ grows from 2 to 32-34 points, whichever principal
direction is put on which axis.

**Consequence for the data.** The workbooks use the paper's frame: axial `yy`, torsion `xy`, free
surface normal `z`. The dataset results are those of the published method. The open question
concerns FE input and any history given in another frame.

**Options.**

- (a) Keep the method as published and require the specimen frame. Raise `LoadingScopeError` for
  FE input, or for any input that does not declare a surface normal and a reference axis.
- (b) Accept FE input with a declared local surface frame (normal and reference direction) and
  rotate into it before the averaging. This stays faithful to the source but needs a new input.
- (c) Use the canonical frame. This is frame-invariant but not the published method: Tables 2-4
  are not reproduced.

**Recommendation.** Option (a) now, with option (b) when the FE path carries surface frames.

## 2. LIU2025 tie rule in three dimensions

**Finding.** Liu, Xie & Hao (2025) search surface planes (Eqs. 9-11). Of the two planes of
maximum shear amplitude, they take the one with the larger peak normal stress. In 3-D the set of
maximum-shear planes can be a cone, for example under an alternating uniaxial component. The
repository resolves ties towards the larger damage, not the larger normal peak.

- On the dataset histories the two rules give the same plane: either the mean is along the axis,
  or static torsion is combined with alternating axial stress.
- In 300 random plane-stress cases (alternating uniaxial plus an arbitrary mean), the larger-damage
  plane exceeds the larger-peak plane by at most 2.2 % in DP. The chosen planes then lie out of
  the surface (φ = 108° against 160° on the cone), so the paper would not consider them at all.

**Options.**

- (a) Keep the current rule (larger damage).
- (b) Resolve ties by the larger peak normal stress, as the paper does.
- (c) Restrict the search to surface planes. This is the closest to the source, but needs the
  surface normal, as for CARSPA.

**Recommendation.** Option (b): it is the paper's own rule, and no dataset number changes. Option
(c) would come together with the surface-frame input of CARSPA.

## 3. Standard error of Z: a paired bootstrap

**Current.** `compute_method_ranking` resamples the tests within each cell. It does so
independently for every method, with the dataset medians held fixed. The SE therefore measures
only the test-to-test noise within the chosen datasets. It ignores the choice of datasets and the
correlation between methods scored on the same datasets.

**Prototype.** A dataset-level paired bootstrap resamples the 16 datasets with replacement,
jointly for all methods, and recomputes the medians and Z (2000 resamples; scratch script, not in
the repository).

| | SE, cells (current) | SE, datasets (paired) |
|---|---|---|
| Böhme–Papuga | 0.051 | 0.099 |
| CAIM | 0.050 | 0.095 |
| Matsubara | 0.067 | 0.133 |
| Liu–Mahadevan | 0.039 | 0.306 |
| median over ranked methods | 0.046 | 0.105 |

Differences between methods, paired:

| Pair | ΔZ | SE(ΔZ) | P(ΔZ < 0) |
|---|---|---|---|
| Böhme–Papuga − CAIM | −0.021 | 0.016 | 0.91 |
| Böhme–Papuga − Matsubara | −0.030 | 0.163 | 0.54 |
| CAIM − Matsubara | −0.009 | 0.166 | 0.49 |
| Böhme–Papuga − Findley | −0.332 | 0.177 | 0.97 |
| Findley − Matsubara | +0.302 | 0.128 | 0.00 |

Here Z is recomputed on the ranked methods only, so it differs from the article by up to 0.01.

**Reading.**

- The dataset SE is about twice the current one, and much larger for criteria scored on few
  datasets (Liu–Mahadevan, K = 5).
- Paired differences are much sharper than the individual SEs suggest. Böhme–Papuga and CAIM
  share 15 datasets, and on them Böhme–Papuga is better in 91 % of the resamples.
- Matsubara's 9 datasets make its comparisons with the other two undecided (P ≈ 0.5).

**Consequences of switching.** $\lambda$ = median SE would go from 0.046 to about 0.105. The effort
term would then weigh about twice as much: the leaders by $A$ shift towards simpler criteria, and
the "same three for λ < 0.31" sentence changes. The one-standard-error selection would admit more
candidates per family.

**Options.**

- (a) Keep the cell SE and add the paired dataset bootstrap as a reported uncertainty: SE(Z) and
  pairwise P in a new table, λ unchanged.
- (b) Switch SE and λ to the dataset bootstrap.
- (c) Report both and set λ from the dataset SE.

**Recommendation.** Option (a) for the article in preparation. Paired differences answer the
reader's question ("is the first really better?") without changing the scores.

## 4. The k > 15 life-suppression threshold

**Current.** Lives are not predicted when the master curve is flatter than $k = -1/b > 15$
(`cli/run.py`, `K_SLOPE_MAX`). The DP of an energy criterion is quadratic in the stress amplitude
(SWT, MSWT, GSE, MGSE, VSE, LI, KUJAWSKI2021, PDS_SWT, SWTD). Its $b$ is therefore about twice that
of a stress criterion, and its $k$ about half. The same threshold means $k_\sigma = 30$ for energy
criteria and 15 for stress criteria.

**Numbers.** Of 285 identifiable master curves, 15 have $k > 15$. All are stress criteria:
MWHS, WANG2018 and WANG2022 on the torsion design set; VHN, PI and ZHANGYAO on 42CrMo4_Santus.
No energy curve has a stress-equivalent $2k > 15$.

**Options.**

- (a) Keep the threshold.
- (b) Apply it to the stress-equivalent $k_\sigma = d\,k$, with $d$ the degree of DP in the
  stress. This needs a small capability attribute `dp_degree` (default 1, 2 for energy criteria).

**Consequence.** Option (b) changes no number today; it only prevents future inconsistency.
Recommended for its consistency, at no numerical cost. The load-equivalent error used in the
ranking does not depend on the threshold.

## 5. Direction of the master-curve regression

**Current.** `fit_power_law_with_survival_std` regresses $\ln \mathrm{DP}$ on $\ln N$. Lives are
then predicted by inverting the curve, and the scatter is quoted in $\ln N$. ASTM E739 treats life
as the dependent variable ($\ln N$ on $\ln \mathrm{DP}$). Its slope is $k' = R^2 k$, steeper in
life.

| Design set | median $R^2$ | $k$ (current) | $k$ (ASTM) |
|---|---|---|---|
| 42CrMo4_Santus | 0.72 | 13.0 | 9.4 |
| 42CrMo4_FABEST_bar | 0.90 | 9.6 | 8.6 |
| Al7075_T6 | 0.88 | 9.4 | 8.3 |
| 42CrMo4_FABEST | 0.93 | 11.6 | 10.8 |
| 42CrMo4_Reis | 0.98 | 10.9 | 10.8 |
| Al7075_T651_Wang | 0.96 | 9.7 | 9.3 |
| Ti6Al4V_Berto | 0.98 | 9.0 | 8.9 |

**Consequences.** With the ASTM direction, lives away from the centre of the design set move
(most on Santus) and the life scatter changes. The calibrated plane constants (`k_FS`, `k_FI`,
`L_LI`, `k_MGSE`, `a_MSWT`) minimise that scatter, so they can change. The load-equivalent error
also changes, because it is read on the same curve. All master-curve outputs move; native-life
models do not.

**Options.**

- (a) Keep $\ln \mathrm{DP}$ on $\ln N$. It is consistent with reading the error in load and with
  run-outs placed in DP.
- (b) Switch to ASTM E739 ($\ln N$ on $\ln \mathrm{DP}$), the standard for S-N data, and rerun
  everything.
- (c) Keep (a) and report the life-direction fit as a sensitivity.

**Sensitivity run (done).** The nine life datasets of the ranking were rerun with the ASTM
direction (`--models all`, fatigue-limit datasets unchanged) and the article ranking rebuilt.

- *Flat design sets.* With the ASTM direction, AISI316L, whose six axial failures give a DP-N
  slope of -0.0006 ± 0.011, gets a steep inverted slope ($b = -2.9$ for MGSE_ZHU) and passes the
  identifiability test. That test is made in DP space, so 34 cells enter the ranking on a
  meaningless curve. Regressing $\ln N$ on $\ln \mathrm{DP}$ is unstable when DP barely varies;
  the identifiability test would have to be made in the same direction.
- *Direction alone.* AISI316L is kept on its current (non-identifiable) fit. One FABEST_bar cell
  drops out, leaving 12 055 assessed failures.

| | current | ASTM |
|---|---|---|
| Böhme–Papuga Z / R | −0.49 / 0.08 | −0.45 / 0.10 |
| CAIM Z / R | −0.47 / 0.08 | −0.43 / 0.10 |
| Matsubara Z / R | −0.46 / 0.12 | −0.45 / 0.12 |
| λ | 0.046 | 0.046 |
| leader by A | Böhme–Papuga for λ < 0.026, Matsubara above | Matsubara for every λ |
| same three leaders | λ < 0.31 | λ < 0.29 |
| leave-one-out, integral | Böhme–Papuga 8, SIH 8 | Böhme–Papuga 7, SIH 9 |

  The median RMS per dataset moves by at most 0.009 (42CrMo4_Santus 0.170 → 0.179). The three
  leaders and the family conclusions do not depend on the direction. The two best criteria lose
  about 0.04 in Z, and the order within the top three changes.

**Sensitivity after d133 (14 December 2026, decision d138).** The eight life datasets with an
identifiable design set were rerun with the ASTM direction (`--models all`); AISI316L and the
fatigue-limit datasets keep the current results, and the article ranking was rebuilt.

| | current (ln DP on ln N) | ASTM E739 (ln N on ln DP) |
|---|---|---|
| assessed failures / limit states | 12 332 / 4 106 | 12 294 / 4 106 |
| SIH Z (K = 6) | −0.77 | −0.76 |
| Böhme–Papuga Z / R | −0.53 / 0.08 | −0.49 / 0.10 |
| CAIM Z / R | −0.50 / 0.08 | −0.46 / 0.10 |
| Matsubara Z / R | −0.47 / 0.12 | −0.46 / 0.12 |
| λ | 0.046 | 0.046 |
| first by A | SIH for λ < 0.30, Matsubara above | SIH for λ < 0.30, Matsubara above |
| leave-one-out, critical plane | CAIM 16 | CAIM 15, Liu–Mahadevan 1 |

The median RMS per dataset moves by at most 0.009 (42CrMo4_Santus 0.170 → 0.179). The leading
criteria and the family conclusions do not depend on the direction; the two best criteria with
wide coverage lose about 0.04 in Z.

**Recommendation.** Option (c): keep $\ln \mathrm{DP}$ on $\ln N$. The ranking metric is a load
error, for which regressing DP on life is the natural direction. The ASTM direction needs its own
identifiability test before it could be used. Report the sensitivity above if a reviewer asks.

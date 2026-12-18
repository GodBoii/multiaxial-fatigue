# Material sensitivity to non-proportional loading

Does a 90° out-of-phase axial-torsion load damage a material more than the in-phase load with the
same equivalent amplitude? The answer depends on the material, and it is the question that
non-proportional criteria are built to answer. This page measures it directly on the repository
data, without any multiaxial criterion. Code: `src/multifat/eval/np_sensitivity.py`; results:
`examples/np_sensitivity.py` (CSV in `examples/data/np_sensitivity/`); tests:
`tests/test_np_sensitivity.py`.

## Definition

For combined axial (or bending) and torsional loading with amplitude ratio
$\lambda=\tau_a/\sigma_a$, the same mean stresses and a phase shift $\delta$ between the two
channels,

$$
\eta_{NP}(\delta)=\frac{\sigma_{vM,a}(\delta)}{\sigma_{vM,a}(0)}\quad\text{at equal life},\qquad
\sigma_{vM,a}=\sqrt{\sigma_a^2+3\tau_a^2}.
$$

- **S-N series:** a Basquin curve $\sigma_{vM,a}=A\,N^b$ is fitted to the failures of each path,
  and $\eta_{NP}$ is the ratio of the two curves at $N_{ref}=10^6$ cycles.
- **Fatigue-limit datasets:** $\eta_{NP}$ is the ratio of the limits.

At equal $\lambda$ the ratio does not depend on the equivalent stress chosen (von Mises, Tresca or
Gough give the same value), so $\eta_{NP}$ is a property of the data, not of a criterion.

- $\eta_{NP}<1$: the out-of-phase path is **more damaging** than the in-phase path at the same
  equivalent amplitude.
- $\eta_{NP}>1$: it is **less damaging**.
- Von Mises with amplitudes implies $\eta_{NP}=1$ for every material.

## Rules

Decisions of the maintainer (30 November 2026): von Mises amplitude at equal life, $N_{ref}=10^6$.

- **Only within one dataset.** Paths are compared only within one dataset (one batch, specimen
  type and laboratory). A pair needs the same mean state and $\lambda$ within 3 %.
  - The mean state is $\sigma_m/\sigma_a$ and $|\tau_m|/\tau_a$ for an S-N series, which is usually
    run at a fixed load ratio.
  - For a fatigue limit it is $\sigma_m$ and $|\tau_m|$ in MPa, together with the reference life of
    the limit.
- **S-N curves:** each curve must meet the identifiability rule of the master curves (≥ 5 failures,
  ≥ 1 decade of life, slope distinct from 0). $N_{ref}$ must lie within the lives of both paths;
  nothing is extrapolated. The 95 % interval is a percentile bootstrap (2000 resamples, the tests of
  each path resampled independently).
- **Fatigue limits:** the limits of one path are averaged, with no interval. If the limits of one
  path differ by more than 10 %, the pair is not compared, because the dataset then mixes series.
- **Scope:** only axial-torsion paths without radial stress. The phase is folded to 0–90°: $\delta$
  and $180°-\delta$ are mirror images ($\tau\to-\tau$) for an isotropic material.
- **Skipped pairs:** every skipped pair is listed in the CSV with its reason.

## Results

30 comparisons on 8 datasets (`docs/images/np_sensitivity.png`):

![eta_NP against the phase shift](images/np_sensitivity.png)

| Dataset | Kind | $\lambda$ | $\delta$ | $\eta_{NP}$ |
|---|---|---|---|---|
| 42CrMo4_FABEST (QT steel) | S-N, 18 + 21 failures | 0.58 | 90° | 1.00 (0.88–1.07) |
| Al7075_T6 | S-N, 11 + 12 failures | 0.58 | 90° | 1.12 (1.08–1.18) |
| Al7075_T6, $R=0.1$ | S-N, 5 + 6 failures | 1.00 | 90° | 1.03 (0.99–1.34) |
| 34Cr4 (1.5e6 cycles) | limits | 0.25–2.0 | 60°, 90° | 1.00–1.06, rising with $\lambda$ |
| 30NCD16 ($\sigma_m$ = 0, 300 and 600 MPa) | limits | 0.25–1.75 | 45°–90° | 0.92–1.05, rising with $\lambda$ |
| CX18 (XC18 carbon steel, Lasserre & Froustey 1992) | limits | 0.58 | 45°, 90° | 1.00, 1.05 |
| 982FA (Nishihara & Kawamoto) | limits | 0.21–1.21 | 30°–90° | 1.02–1.09, rising with $\delta$ and $\lambda$ |
| S65A (SAE 52100 bainitic, Bomas et al. 2010, d124) | limits | 0.5, 1.0 | 90° | 0.83, 0.95 |
| Ti6Al4V_Delahay | limits | 0.58 | 90° | 1.29 (one pair) |

What the data show:

- In high-cycle fatigue under load control, the 90° out-of-phase path is **not generally more
  damaging** at equal von Mises amplitude. For the low-alloy steels 42CrMo4 (quenched and
  tempered), 34Cr4 and 30NCD16, $\eta_{NP}$ lies between 0.92 and 1.06, close to von Mises.
- The aluminium alloy, the titanium alloy, 982FA and XC18 are **less** sensitive to the out-of-phase path
  than von Mises assumes ($\eta_{NP}$ 1.02–1.29; the Al7075_T6 interval at $R=0.1$ includes 1).
- Only the hard bearing steel SAE 52100 of the S65A workbook ($\eta_{NP}=0.83$ at $\lambda=0.5$, 0.95 at $\lambda=1$) and 30NCD16
  at a small shear share ($\eta_{NP}=0.92$ at $\lambda=0.25$, 90°) are **more** damaged
  ($\eta_{NP}\le0.95$). Each of these values is a single pair of fatigue limits, without an interval.
- In 34Cr4, 30NCD16 and 982FA $\eta_{NP}$ increases with the share of torsion $\lambda$.
- The low-cycle literature reports the opposite. Itoh et al. (1995) found lives reduced up to ten
  times under strain-controlled out-of-phase loading of 304 stainless steel, and attributed it to
  additional cyclic hardening. That mechanism needs cyclic plasticity, which the elastic,
  load-controlled tests here do not have.
- The only austenitic dataset (AISI316L) has out-of-phase tests only, so it cannot be compared.

These are observations on eight datasets, not a law. Most limit pairs are single tests, with no
interval. The next section compares the ranking of the materials by $\eta_{NP}$ with their
properties.

## Does a material property predict the sensitivity?

The low-cycle literature ranks materials by their **additional cyclic hardening** under
non-proportional strain control. Borodii & Shukaev (2007),
[doi:10.1016/j.ijfatigue.2006.06.014](https://doi.org/10.1016/j.ijfatigue.2006.06.014), relate it
to the static hardening $\beta$:

$$
\beta=\frac{\sigma_u}{\sigma_y}-1\quad(4),\qquad \lg|\alpha| = 0.705\,\beta-1.22\quad(5).
$$

Their categories are:

| $\beta$ | Category | Additional hardening $\alpha$ |
|---|---|---|
| below 0.2 | insensitive | up to about 10 % |
| 0.2–1 | medium | up to about 35 % |
| above 1 | highly sensitive | more than 35 % |

`eval/np_sensitivity.py` provides Eqs. (4) and (5); `tests/methods/test_borodii_shukaev.py`
reproduces the $\beta$ column of their Table 3 (23 materials; 800H prints 1.52 against
$530/200-1=1.65$, a strict xfail). Eq. (5) is a low-cycle fit, and the paper itself notes that at
elastic, high-cycle amplitudes the additional hardening "hardly reveals itself" (p. 1187), so here
$\beta$ and $\alpha$ only rank the materials.

![eta_NP at 90 deg against the static hardening](images/np_sensitivity_materials.png)

On the eight datasets with a 90° comparison, neither $\beta$ nor $\tau_{-1}/\sigma_{-1}$ orders the
materials by $\eta_{NP}$:

| Dataset | Class | $\beta$ | $\tau_{-1}/\sigma_{-1}$ | $\eta_{NP}(90°)$, median (range) |
|---|---|---|---|---|
| 42CrMo4_FABEST | low-alloy steel | 0.07 | 0.71 | 1.00 |
| Ti6Al4V_Delahay | Ti alloy | 0.11 | 0.63 | 1.29 |
| Al7075_T6 | Al alloy | 0.12 | 0.70 | 1.08 (1.03–1.12) |
| 30NCD16 | low-alloy steel | 0.14 | 0.63 | 1.01 (0.92–1.05) |
| S65A (SAE 52100) | hard steel | 0.17 | 0.62 | 0.89 (0.83–0.95) |
| 34Cr4 | low-alloy steel | 0.21 | 0.62 | 1.01 (1.00–1.06) |
| CX18 (XC18) | carbon steel | 0.49 | 0.58 | 1.05 |
| 982FA | steel | 0.70 | 0.63 | 1.05 (1.02–1.09) |

- Spearman rank correlation of the median with $\beta$ is 0.00, and with
  $\tau_{-1}/\sigma_{-1}$ it is 0.07. With eight materials neither is distinguishable from no
  relation.
- The two materials made more sensitive by the out-of-phase path (SAE 52100 of the S65A workbook,
  30NCD16 at $\lambda=0.25$) lie in the middle of the $\beta$ range (0.17 and 0.14), since the S65A
  Summary now holds the Bomas values (d124; it held Gough's S65A steel, $\beta = 0.06$).
- The two most hardening ones (982FA and XC18, medium category) are among the least sensitive
  steels ($\eta_{NP}=1.05$).
- Within one material, $\eta_{NP}$ varies with $\lambda$ as much as it varies between materials.

In these high-cycle data, then, the susceptibility to additional cyclic hardening does not visibly
order the materials by their sensitivity. With eight materials, mostly single limit pairs, and $\beta$
between 0.07 and 0.70, this is an absence of evidence for a relation, not evidence against one. This is consistent with Borodii &
Shukaev's own remark on elastic amplitudes. Austenitic steels, the materials with the largest
additional hardening, are missing from the comparison (AISI316L has no in-phase partner), so the
statement holds for steels with $\beta<1$, an aluminium and a titanium alloy.

## Do the criteria handle the non-proportional tests as well as the proportional ones?

`examples/np_errors.py` joins the load-equivalent error $e=\ln(1/s^*)$ of every base method (the
assessed failures and the assessed limit states of the homepage ranking) to the factor $f_{NP}$ of
the test, computed on its elastic strain history. Tests are grouped by $f_{NP}$:

- **proportional:** $f_{NP}<0.01$ (uniaxial, torsion, in-phase combined);
- **moderate:** $0.01\le f_{NP}<0.5$;
- **strong:** $f_{NP}\ge0.5$ (90° out-of-phase axial-torsion near $\lambda=0.6$ gives about 0.9).

The classes hold different materials, so the comparison is made **within each dataset**:
- the ratio RMS(strong)/RMS(proportional);
- the bias shift bias(strong) − bias(proportional);
- then the median over the datasets that have both classes.

Results: `examples/data/np_sensitivity/np_errors.csv`.

![RMS ratio and bias shift of the strongly non-proportional tests](images/np_errors.png)

| Approach | RMS ratio, failures (4-5 datasets) | RMS ratio, limits (8 datasets) | Bias shift, failures | Bias shift, limits |
|---|---|---|---|---|
| Integral | 1.06 | 1.34 | +0.05 | +0.03 |
| Critical plane | 1.09 | 1.67 | +0.07 | 0.00 |
| Invariant | 1.48 | 1.83 | −0.08 | +0.01 |

- The order **integral < critical plane < invariant** of the median RMS ratio is the same for
  failures and limit states. The invariant criteria lose most accuracy on the strongly
  non-proportional tests. On failures their bias moves towards the non-conservative side (−0.08),
  while the critical-plane and integral criteria move slightly towards the conservative side; on
  limit states no family shifts by more than 0.03.
- The ratio of a single dataset ranges from 0.34 to 5.9 (in limit datasets the classes hold few
  states), so these medians describe the present data, not a property of the families.
- On failures, the strongly non-proportional class contains 42CrMo4_FABEST, 42CrMo4_Reis,
  AISI316L, Al7075_T6 and Al7075_T651_Wang. On limit states it contains 30NCD16, 34Cr4, 982FA,
  CX18, S65A and Ti6Al4V_Delahay.
- Repository choices:
  - the strain is the elastic strain from the workbook E and $\nu$;
  - in a workbook without E and $\nu$ (34CrNiMo6_Pallares) a proportional stress path is
    proportional in strain for any elastic constants, so $f_{NP}=F=0$; non-proportional tests
    without E and $\nu$ would be left out (none here);
  - limit states are matched to the fatigue-index rows by order, as in the ranking, and the pure
    R = −1 references are left out;
  - the cross-batch transfer runs are not included.

## Thin-walled tubes only: the effect on nucleation

The comparison and its grouping follow an idea of J. Papuga (personal communication, December
2026):
- **Thin-walled tubes.** The whole wall is near the peak stress, so the out-of-phase effect on
  crack nucleation is not masked by a stress gradient, unlike in a solid bar under torsion or
  bending.
- **Very small solid specimens.** These may also be dominated by nucleation, but in torsion they
  keep the relative surface gradient $\chi = 2/d$, which grows as $d$ shrinks. They are therefore
  reported as a separate group, not pooled with the tubes.

The datasets, their geometry and the evidence for it are in
`examples/data/np_sensitivity/specimens.json`. `examples/np_tubes.py` writes
`examples/data/np_sensitivity/np_tubes.csv` and the figure below, and `tests/test_np_tubes.py`
checks that both are current.

**Common-slope comparison.** The finite-life series of the tubes span less than the decade the
rule above needs: Wang 7075-T651 covers 0.5–0.7 decades. Their main value therefore comes from
parallel Basquin lines (maintainer decision, 3 December 2026):

$$\ln\sigma_{vM,a} = a + d\,[\mathrm{OP}] + b\ln N_f,\qquad \eta_{NP} = e^{d},$$

The rules:
- one slope $b$ is shared by the in-phase and out-of-phase paths, so $\eta_{NP}$ is the same at
  every life, with no $N_\mathrm{ref}$ and no extrapolation;
- each path needs at least 3 failures at two or more amplitudes;
- equal slopes are checked with the F test of the interaction term. A pair with $p < 0.05$ is not
  given a common-slope value. It is reported with $\eta_\mathrm{overlap}$ instead: the ratio of
  the two separate Basquin lines at the geometric mean of the common lives;
- the 95 % interval is a percentile bootstrap. A resample in which a path keeps a single life or
  amplitude level gives no slope information and is left out.

**Shear stress radius.** The sources give the shear stress of the tubes without saying whether it
refers to the outer surface or to the mean radius. The study reads it as the outer-surface value,
as the maintainer expects. Every value is repeated with
$\tau \times r_m/r_o = \tau\,(D_o+D_i)/(2D_o)$ to measure the possible error.

![Out-of-phase sensitivity on thin-walled tubes and on the small solid specimens](images/np_tubes.png)

| Dataset | Specimen | $t/r_m$ | Mean state | $\lambda$ | $\delta$ | $\eta_{NP}$ (95 % CI) |
|---|---|---|---|---|---|---|
| 42CrMo4_FABEST | tube 8.1/7 mm | 0.15 | $R=-1$ | 0.577 | 90° | 1.021 (0.989–1.052), $p_{slope}=0.51$ |
| Al7075_T651_Wang | tube 12.5/10.5 mm | 0.17 | $\sigma_m/\sigma_a = \tau_m/\tau_a = 1.13$ | 0.577 | 30° | 1.033 (1.006–1.060) |
| | | | | | 45° | 1.036 (0.993–1.085) |
| | | | | | 90° | 1.063 (1.019–1.103) |
| 34Cr4 (limits) | tube 34/32 mm | 0.06 | $R=-1$ | 0.25 / 0.5 / 1 / 2 | 90° | 0.996 / 1.006 / 1.028 / 1.057 |
| | | | | 0.5 | 60° | 1.003 |
| | | | $\tau_m = 158$ MPa | 0.5 | 90° | 0.997 |
| 42CrMo4_Reis (small solid) | solid 6.3 mm | — | $R=-1$ | 0.577 | 90° | slopes differ ($p = 0.003$); 1.062 with separate lines at $N = 1.8\times10^5$ |
| S65A, SAE 52100 (small solid, limits) | solid 6 mm | — | $R=-1$ | 0.5 / 1 | 90° | 0.827 / 0.948 |

- **Out of phase is never more damaging beyond the scatter on the thin-walled tubes.**
  - The values lie between 0.996 and 1.063.
  - FABEST is compatible with 1. With separate lines at $N_\mathrm{ref} = 10^6$ it gives
    1.000 (0.88–1.07).
  - Wang at 30° and 90° and 34Cr4 at $\lambda \ge 1$ are slightly above 1, i.e. slightly less
    damaging out of phase.
- **The two small solid specimens disagree.** 42CrMo4_Reis is slightly less damaged out of phase
  (1.06), the bainitic SAE 52100 of Bomas et al. (2010, S65A workbook, added on the maintainer's
  decision of 9 December 2026) clearly more (0.83 at $\lambda = 0.5$, 0.95 at $\lambda = 1$). The two
  differ in material (hardness 715 HV against a quenched and tempered steel) and in surface state
  (ground, with -479 MPa residual stress), so the small diameter alone does not explain either value.
- **This is a smaller effect than the full table above.** That table ranges from 0.83 (S65A) to
  1.29 (Ti6Al4V_Delahay), on solid, bending-torsion or uncertain data. The materials differ as
  well, so the contrast does not by itself prove a geometry effect.
- **The shear radius moves $\lambda$, not $\eta_{NP}$.**
  - At the mean radius, $\lambda$ falls by 7 % (FABEST 0.577 → 0.538), 8 % (Wang → 0.531) and
    3 % (34Cr4).
  - $\eta_{NP}$ changes by less than $10^{-4}$, because the same factor acts on both paths of a
    pair.
  - The unknown radius therefore matters for the position of a test in the $(\sigma, \tau)$
    plane and for the criteria, not for this comparison.
- **Limits of the data:**
  - Wang's 90° series has 5 tests over 0.46 decades, and its own slope is not distinct from 0, so
    its value rests on the common slope;
  - the Wang tests carry a mean stress;
  - the 34Cr4 geometry comes from the workbook only. The original report (Heidenreich, FKM-Heft
    105) is to be checked.
- **Datasets left out** (reasons in `specimens.json`):
  - 25CrMo4 (tube, but the meaning of the pressure and radial channels has to be checked on Troost
    et al. 1987);
  - AISI316L (no in-phase reference);
  - the solid and bending-torsion datasets.

## Skipped pairs and data notes

- **42CrMo4_Reis:** its lives end at $6\times10^5$ cycles, so $N_{ref}=10^6$ would be an
  extrapolation.
- **Al7075_T651_Wang:** under 1 decade of life per path.
- **AISI316L, CX18 and part of 30NCD16, 34Cr4 and S65A:** no in-phase partner.
- **30NCD16 and CX18:** until decision d121 the 30NCD16 workbook held the five XC18 limits and CX18
  the 30NCD16 Summary, with wrong phases. The spread guard of this analysis flagged them (limits of
  one path about 100 % apart); the overlays now follow Tables 3 and 4 of Lasserre & Froustey 1992
  (`Experimental_Data/PROVENANCE.md`).
- **GJS600 and the multiaxial tests of Ti6Al4V_Meneghetti:** not in the plain-specimen benchmark,
  so not imported.

## Path measures of a single history

Two measures of the degree of non-proportionality of one strain history are in
`history/np_factor.py` ([load histories](load-histories.md)):

- the factor $f_{NP}$ of Itoh et al. (1995);
- the rotation factor $F$ of Kanazawa, Miller & Brown (1979),
  [doi:10.1111/j.1460-2695.1979.tb01357.x](https://doi.org/10.1111/j.1460-2695.1979.tb01357.x).
  $F$ is the shear strain range at 45° to the plane of maximum shear strain range over that
  maximum, with the closed form of Eq. (10) for sinusoidal axial-torsion straining.

Both describe the path, not the material; $\eta_{NP}$ describes the material on a given path. The
factor of Savchuk et al. (2026), doi:10.3390/materproc2026033006, is cited but not implemented:
its paper gives only the limiting values and figures.

# Arbitrary periodic loading: design note

Status: phase 1 implemented, 19 December 2026: the `mcc` shear rule (d150), the `Paths` sheet
with the per-test out-of-scope skip (d151), the polygon reductions for FS, MWCM, MATAKE and MCD
with common-test comparisons (d152), and the Gates Tri and Kim data with the Gates Fig. 6
reproduction (d153). Next: phase 2, multiaxial counting (Modified Wang-Brown), and the source
checks that would enable more methods on polygons. Decisions taken by the
maintainer on 18 December 2026:

- **Q1:** the vertex sheet `Paths`.
- **Q2/Q3:** skip where the source gives no rule for general paths, including $\sqrt{J_{2,a}}$ by MCE.
- **Q4:** collect the literature so that multiaxial cycle counting is designed with the paths,
  instead of limiting them to convex single-loop polygons.

**Q5** (order) is still open.

Decisions on the literature findings (A1, A2, A3, C1, D1, E1), 18 December 2026: see
[periodic-loading-literature/README.md](periodic-loading-literature/README.md#decided-on-18-december-2026).
In short: split `longest_chord` into chord and MCC rules by source; phase 1 is convex single loops
without counting, phase 2 the Modified Wang-Brown algorithm; optional vertex times; `rss` criteria
skipped on non-harmonic paths.

## Why

Decision d142 keeps tests whose load is not one harmonic out of the workbooks: they are
transcribed but not imported. Two transcribed datasets are waiting for this:

| Source | Tests | Waveform | Path in the (sigma, tau) plane |
|---|---|---|---|
| Kim et al. 2004 (d142), `Experimental_Data/sources/Kim2004/` | 42 (uniaxial, torsion, combined at measured phases 0-108 deg) | triangular on both channels, load control | segment (in phase) or parallelogram (out of phase) |
| Gates & Fatemi 2017 (d143), `Experimental_Data/sources/Gates2017/`, Fig. 5 | 4 ("Tri", k = 0.5 and 2) | piecewise linear, axial stress held while the shear reverses | triangle with vertices $(-\sigma_a, 0)$, $(\sigma_a, \tau_a)$, $(\sigma_a, -\tau_a)$ |

Heidenreich, Richter & Zenner 1984 (Table 2) adds a trapezoidal series (series 22, 34Cr4,
240 MPa, a tentative test), and two series with different frequencies (series 21 and 42). The
different-frequency series are outside the scope proposed below.

Today every case is single-harmonic. The importer turns amplitude, mean, phase and frequency into
`S_mean`, `S_sin` and `S_cos` (and `E_*`). It refuses different frequencies on the active components
(`imp/experimental_data.py`, "single-harmonic model"). Every reduction then works on those
coefficients:

- `eval/evaluator.py::prepare_planes`, which also applies the shear rules `rss` and `longest_chord`;
- `invariant_methods/stress_invariants.py`, which gives $\sqrt{J_{2,a}}$ by MCC or MCE and the
  hydrostatic amplitude and peak;
- `integral_methods/*`, the plane amplitudes of SIH, Papadopoulos and Morel;
- `models/utils/shear_amplitude.py`.

A sinusoid on a triangular test is not an approximation of that test. In-phase, it changes only the
waveform, which a rate-independent criterion does not see. Out of phase, it changes the path
itself: the parallelogram becomes an ellipse. That is why d142 was needed.

## Proposed representation: a closed polygonal path

Both datasets are piecewise linear in time. Their stress path over one period is therefore exactly
a closed polygon in stress space. The proposal is to describe one period by its ordered vertices:

$$
\mathbf{S}(t) = (1-s)\,\mathbf{S}_k + s\,\mathbf{S}_{k+1}, \qquad s \in [0, 1], \quad k = 0, \dots, K-1, \quad \mathbf{S}_K = \mathbf{S}_0 .
$$

The elastic strains follow vertex by vertex from $E$ and $\nu$, so the strain path is the same
polygon mapped linearly. Time between vertices does not enter: every criterion in the registry is
rate-independent.

Linearity makes the reductions exact from the vertices alone:

- **Extrema of a scalar.** A linear functional of $\mathbf{S}$ (a normal stress on a plane, a
  component, the trace) is linear on each segment. Its maximum and minimum over the period are at
  vertices, so the amplitude $(\max - \min)/2$ and the mean $(\max + \min)/2$ are exact.
- **Shear path on a plane.** The shear vector on a plane is a linear image of the path, hence also
  a closed polygon. Its minimum circumscribed circle (MCC) and its longest chord are those of its
  vertices.
- **Deviatoric path.** The minimum enclosing ball of the deviatoric path (MCC rule for
  $\sqrt{J_{2,a}}$) is that of its vertices. Welzl's algorithm computes it exactly in the five
  deviatoric dimensions.

A sinusoid is not a polygon. The existing harmonic route stays for sinusoidal cases and keeps their
numbers bit for bit. The polygon route is used only for cases that declare a path.

## Scope of a first version

Without multiaxial cycle counting, a period must contain exactly one cycle on every scalar that a
criterion reads. A sufficient condition is that the path is a **closed convex polygon in a plane
of stress space, traversed once**: every linear projection of a convex curve has one maximum and
one minimum per period. The scalar quadratic quantities (such as the shear magnitude) are then read
through MCC or the longest chord, not counted.

Both datasets meet this condition:

- The Kim parallelogram is convex in the $(\sigma, \tau)$ plane. Its in-phase and uniaxial tests are
  segments, a degenerate convex polygon.
- The Gates triangle is convex.

This exemption is a repository choice, not a result of the literature: the path-dependent
counting of Dong et al. 2010 splits a convex triangle into three half cycles, and Wang & Brown
count any closed path as two reversals from the point of maximum equivalent strain. It holds only
for criteria whose source reads each scalar through its extrema over the period (see the findings
below).

Paths that fail the condition raise `LoadingScopeError` ("non-convex or multi-loop periodic path"),
as different frequencies are refused today. Examples are the two-frequency series of HRZ 1984 and
any path with sub-cycles. Their multiaxial counting is the follow-up already listed in
[load-histories.md](../load-histories.md).

## What each family needs

| Family | Quantity | Polygon rule | Source definition for general paths |
|---|---|---|---|
| Critical-plane (`cp_methods`) | $\tau_a$ on the plane | `longest_chord`: half the longest vertex distance; MCC radius where the method uses MCC | per method; see **Q2** |
| | $\sigma_{n,\max}$, $\sigma_{n,a}$, $\sigma_{n,m}$ | vertex extrema | exact |
| | strain amplitudes (SWT, FS, energy terms) | same rules on the strain polygon | per method |
| Invariant | $\sqrt{J_{2,a}}$ | minimum enclosing ball (MCC); MCE has no polygon definition, see **Q3** | the repository default is MCC (`rule="mcc"`); each source is checked before use |
| | $\sigma_{H,\max}$, $\sigma_{H,a}$ | vertex extrema | exact |
| | peak principal stress | vertex maximum (convexity of $\sigma_1$) | exact |
| Integral (SIH, Papadopoulos, Morel, ...) | plane amplitudes inside the sphere integral | as critical-plane, per plane | per method |
| Native-life (MOREL, MDC, MMCCM, TVEIT2025, LIUMAHADEVAN) | own path functionals | per method; TVEIT2025 is not touched (owned by another contributor) | per method |

On the shear-amplitude rules:

- The default `rss` rule (the root-sum-square of the ellipse semi-axes) is defined only for a
  harmonic. A method using it has no polygon value unless the maintainer gives one (**Q2**).
- `longest_chord` and MCC are defined for any closed path. Methods that declare them are the
  natural first candidates.

The extension point is a capability attribute, inherited by default as the other attributes are:

```text
path_support = "harmonic"        # default: polygon cases raise LoadingScopeError
path_support = "polygon"         # the method has a polygon reduction
```

`CPModelAdapter` forwards it like `np_shear_rule`. `prepare_planes` gains a polygon branch that
writes the same two load steps per plane as now:

- normal stress: the mean $\pm$ the amplitude from the vertex extrema;
- shear: the centre of the shear polygon $\pm \tau_a$ along the chord direction.

Plane-level methods therefore need no change. The eligibility matrix reports `out_of_scope` for
`harmonic`-only methods on polygon cases.

## Workbook input (Q1)

There are two options, and either can feed the same internal polygon:

1. **Vertex table.** An optional sheet `Paths` with one row per vertex: `Case`, `Vertex`,
   `Radial`, `Axial`, `Shear` (MPa) and, where present, `Pressure`. This is exact for any
   piecewise-linear test, including Gates Fig. 5, and gives an auditable link to the figure or
   table of the source.
2. **Waveform columns.** A `Waveform` column per channel (`sine`, `triangle`, `trapezoid`) next to
   the existing amplitude, mean, phase and frequency. It is compact for Kim (triangle and phase)
   and HRZ series 22 (trapezoid). It cannot express the Gates path (axial hold over one third of
   the period), and the trapezoid needs a ramp-to-hold ratio the papers do not always give.

Recommendation: option 1 as the contract, with a small generator that writes the vertices of
triangle waves with a phase. Kim is then input as published (amplitudes and measured phases) and
expanded reproducibly. A `Paths` sheet is a schema change, so every dataset fingerprint moves once
(`tests/test_dataset_overlays.py`). It should arrive in one PR with no other numerical change.

## Evidence plan

Software checks (regression):

- With no polygon case, the full regression snapshot is unchanged.
- A sinusoid sampled as a polygon with $K$ vertices converges to the harmonic result as
  $K \to \infty$, for MCC, longest chord, $\sqrt{J_{2,a}}$ (MCC) and the vertex extrema. This is a
  convergence test, not an equality: the polygon is inscribed in the ellipse.
- Closed forms on the Gates triangle and the Kim parallelogram for a few planes, computed by hand
  in the test.

Paper reproduction (method implemented as published):

- **Gates & Fatemi 2017, Fig. 6.** The authors chose the Tri stresses so that the FS parameter on
  the maximum-damage plane equals that of the STSA tests (Section 5). FS with their Table 1
  constants should therefore give the same predicted life for Tri k = 0.5, Tri k = 2 and STSA,
  about 8e4 reversals on Fig. 6. The tolerance is set by reading the bar chart and stated in the
  test.

This reproduces the path handling of FS. It is not a validation of any criterion against the four
measured lives.

## Decisions for the maintainer

- **Q1 Input.** *Decided:* vertex sheet `Paths`.
- **Q2 Shear amplitude of `rss` methods on polygons.** *Decided:* each method is checked against
  its own source. Where the source defines no rule for general paths, the method is skipped with
  `LoadingScopeError`.
- **Q3 $\sqrt{J_{2,a}}$ with the `--j2-amplitude mce` option on polygons.** MCE is defined for
  ellipses (Papuga et al., Eq. (57)). Options:
  - skip;
  - use the minimum-volume enclosing ellipsoid of the vertices, a different quantity that must be
    declared.

  *Decided:* skip.
- **Q4 Scope.** *Decided:* the counting literature is collected first (below). The convex
  single-loop polygon stays as the exact special case that needs no counting.
- **Q5 Order.** Proposed order:
  1. the polygon branch and the `path_support` attribute, with no polygon data;
  2. the `Paths` sheet;
  3. Gates (4 tests, added to `23_Al2024_T3_Gates`) with the Fig. 6 reproduction;
  4. the Kim workbook (d142).

## Literature for multiaxial cycle counting and general-path amplitudes

The DOIs were checked on Crossref on 18 December 2026. Every F-coded paper was received and read
the same day; the findings are in the next section and the per-paper dossiers in
[periodic-loading-literature/](periodic-loading-literature/README.md). The two Zenner data rows
are still to be requested. The F codes are the follow-up tasks of
[load-histories.md](../load-histories.md).

| Code | Reference | DOI | Needed for |
|---|---|---|---|
| F1 | Wang C.H., Brown M.W. (1996) Life prediction techniques for variable amplitude multiaxial fatigue, Part 1: Theories. J Eng Mater Technol 118:367-370 | 10.1115/1.2806821 | multiaxial rainflow on the equivalent strain (relative-path counting) |
| F1 | Wang C.H., Brown M.W. (1996) Part 2: Comparison with experimental results. J Eng Mater Technol 118:371-374 | 10.1115/1.2806822 | as above, benchmark lives |
| F1 | Meggiolaro M.A., Castro J.T.P. (2012) An improved multiaxial rainflow algorithm for non-proportional stress or strain histories, Part I: Enclosing surface methods. Int J Fatigue 42:217-226 | 10.1016/j.ijfatigue.2011.10.014 | path ranges by enclosing surfaces |
| F1 | Meggiolaro M.A., Castro J.T.P. (2012) Part II: The Modified Wang-Brown method. Int J Fatigue 42:194-206 | 10.1016/j.ijfatigue.2011.10.012 | counting algorithm with worked examples |
| F2 | Bibbo N.D., Larsen A., Baumgartner J., Arora V. (2022) An improved rainflow counting method for multiaxial stress states using the minimum circumscribed circle. Int J Fatigue 163:106997 | 10.1016/j.ijfatigue.2022.106997 | MCC-based counting, consistent with the polygon MCC |
| F2 | Anes V., Reis L., Li B., Fonte M., de Freitas M. (2014) New approach for analysis of complex multiaxial loading paths. Int J Fatigue 62:21-33 | 10.1016/j.ijfatigue.2013.05.004 | read: a stress scale factor fitted on 42CrMo4 (equivalent shear $\max_t(\tau + \mathrm{ssf}\,\sigma)$), not a counting method; background only |
| F3 | Papadopoulos I.V. (1998) Critical plane approaches in high-cycle fatigue: on the definition of the amplitude and mean value of the shear stress acting on the critical plane. Fatigue Fract Eng Mater Struct 21:269-285 | 10.1046/j.1460-2695.1998.00459.x | shear amplitude of a general path (MCC, and the shortcomings of the longest chord) |
| F3 | Bernasconi A., Papadopoulos I.V. (2005) Efficiency of algorithms for shear stress amplitude calculation in critical plane class fatigue criteria. Comput Mater Sci 34:355-368 | 10.1016/j.commatsci.2005.01.005 | exact MCC algorithms and their cost |
| F3 | Mamiya E.N., Araújo J.A. (2002) Fatigue limit under multiaxial loadings: on the definition of the equivalent shear stress. Mech Res Commun 29:141-151 | 10.1016/S0093-6413(02)00239-2 | prismatic hull for general periodic paths |
| F3 | Araújo J.A., Dantas A.P., Castro F.C., Mamiya E.N., Ferreira J.L.A. (2011) On the characterization of the critical plane with a simple and fast alternative measure of the shear stress amplitude in multiaxial fatigue. Int J Fatigue 33:1092-1100 | 10.1016/j.ijfatigue.2011.01.002 | maximum rectangular hull |
| F6 | Langlais T.E., Vogel J.H., Chase T.R. (2003) Multiaxial cycle counting for critical plane methods. Int J Fatigue 25:641-647 | 10.1016/S0142-1123(02)00148-2 | counting on the critical plane |
| F6 | Dong P., Wei Z., Hong J.K. (2010) A path-dependent cycle counting method for variable-amplitude multi-axial loading. Int J Fatigue 32:720-734 | 10.1016/j.ijfatigue.2009.10.010 | path-dependent counting |
| F6 | Susmel L., Tovo R. (2011) Estimating fatigue damage under variable amplitude multiaxial fatigue loading. Fatigue Fract Eng Mater Struct 34:1053-1077 | 10.1111/j.1460-2695.2011.01594.x | critical-plane counting with the MWCM |
| F6 | Carpinteri A., Spagnoli A., Vantadori S. (2017) A review of multiaxial fatigue criteria for random variable amplitude loads. Fatigue Fract Eng Mater Struct 40:1007-1036 | 10.1111/ffe.12619 | review, choice of a reference method |
| data | Zenner H., Heidenreich R., Richter I. (1985) Dauerschwingfestigkeit bei nichtsynchroner mehrachsiger Beanspruchung. Z Werkstofftech 16:101-112 | 10.1002/mawe.19850160310 | non-synchronous (different-frequency) 34Cr4 tests, the first counting benchmark at the fatigue limit |
| data | Zenner H., Heidenreich R., Richter I. (1983) Bewertung von Festigkeitshypothesen für kombinierte statische und schwingende sowie synchrone schwingende Beanspruchung. Z Werkstofftech 14:391-406 | 10.1002/mawe.19830141206 | source cited by `21_34Cr4_Zenner1983` (its workbook gives pages 406-417) |

The F1-F2 rows define the counting. F3 fixes the amplitude of one counted cycle. The
two data rows give fatigue-limit tests under non-synchronous loading, where a counting rule can be
checked against experiments without any life law.

## Findings from the literature (18 December 2026)

Extracted from the originals, every statement tagged with page and equation in the dossiers; the
worked examples were recomputed (scripts next to each dossier). Summary:

- **Shear amplitude of one cycle (F3).** The minimum circumscribed circle (MCC) is defined directly
  on a vertex polygon (Papadopoulos 1998, p. 276) and has exact algorithms (Bernasconi &
  Papadopoulos 2005). The longest chord equals MCC on centrally symmetric paths only; on
  Papadopoulos's triangle they differ by $2/\sqrt3$. The repository's `longest_chord` rule is
  exact on harmonics (an ellipse is centrally symmetric) but must be split into a chord rule and an
  MCC rule before polygons are accepted, so that each criterion follows its own source. The
  maximum rectangular hull (Araújo et al. 2011) equals the repository's `rss` on one harmonic. The
  prismatic hull of Mamiya & Araújo 2002 depends on the basis for general paths and is restricted
  by its authors to near-ellipsoidal paths, which supports the Q3 skip for MCE.
- **Enclosing surfaces and moment of inertia (F1).** Meggiolaro & Castro 2012 work in the 5-D
  deviatoric space with the shear scaled by $\sqrt3$. The ball, ellipsoid and prism methods depend
  only on the convex hull, so the vertices suffice; the moment-of-inertia range
  $\Delta\sigma_\mathrm{Mises}/2 = \sqrt{3 I_{ZZ}}$ (Eq. 15) needs the ordered segments.
- **Counting (F1, F2, F6).** Wang & Brown 1996 (relative equivalent strain, Eq. 5) reduce exactly
  to rainflow with rearrangement on uniaxial histories, but their own Fig. 3 departs from Eq. 5,
  and the details are deferred to Wang & Brown 1993 and 1994 (not held). The Modified Wang-Brown
  algorithm (Meggiolaro & Castro 2012 Part II) is fully reproduced on its worked example, with
  open choices for ties and for the points of a counted half cycle. Langlais et al. 2003 count one
  scalar per candidate plane (their algorithms carry index misprints, confirmed by their own
  examples); Dong et al. 2010 count in $(\sigma, \sqrt3\,\tau)$ and depend on where the period
  starts; Bibbo et al. 2022 count the normal stress and need a time parametrisation of the path.
- **Variance-based planes.** The MWCM under variable amplitude (Susmel & Tovo 2011) takes the
  plane of maximum variance of the resolved shear stress. A variance is a time average, so it is
  not defined by the vertices alone: a polygonal path would need vertex times.
- **Which criteria have a source rule for non-harmonic loading** (Carpinteri et al. 2017, the
  review's account, to be checked on each original): MWCM, MMCCM, PBP, CARSPA, MOREL, FS, RFB (to
  confirm), OTT. For the others the review names only third-party extensions or nothing, so under
  Q2/Q3 they are skipped on non-harmonic paths.

The decisions these findings open are listed in each dossier (Q-A, Q-B, Q-C, Q-D, Q-E) and
collected in [periodic-loading-literature/README.md](periodic-loading-literature/README.md).


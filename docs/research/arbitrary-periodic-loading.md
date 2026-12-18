# Arbitrary periodic loading: design note

Status: proposal, 18 December 2026. Nothing here is implemented yet. The decisions marked **Q1-Q5**
are the maintainer's.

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

- **Q1 Input.** Vertex sheet `Paths` (recommended, exact, one fingerprint change), or waveform
  columns (compact, cannot express Gates)?
- **Q2 Shear amplitude of `rss` methods on polygons.** Each method is checked against its own
  source:
  - (a) where the source defines no rule for general paths, the method is skipped with
    `LoadingScopeError` (recommended);
  - (b) MCC as a declared repository choice for all of them.
- **Q3 $\sqrt{J_{2,a}}$ with the `--j2-amplitude mce` option on polygons.** MCE is defined for
  ellipses (Papuga et al., Eq. (57)). Options:
  - skip;
  - use the minimum-volume enclosing ellipsoid of the vertices, a different quantity that must be
    declared.

  Recommendation: skip.
- **Q4 Scope.** First version limited to planar convex single-loop paths (recommended), or wait
  for multiaxial counting?
- **Q5 Order.** Proposed order:
  1. the polygon branch and the `path_support` attribute, with no polygon data;
  2. the `Paths` sheet;
  3. Gates (4 tests, added to `23_Al2024_T3_Gates`) with the Fig. 6 reproduction;
  4. the Kim workbook (d142).

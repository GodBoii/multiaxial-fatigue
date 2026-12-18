# Dossier A: shear and deviatoric amplitude definitions for general periodic paths

Scope: four papers supplied by the maintainer (18 Dec 2026), read page by page (rendered page images
for every equation, table and figure; `pdftotext -layout` only for running text). Context: the
polygon-path proposal of `docs/research/arbitrary-periodic-loading.md` (Q2, Q3, Q4).

Markers: **[STATED p.X Eq.Y]** = what the paper says; **[INFERRED]** = my reading or my
computation; **[CHECK]** = recomputed in Python (scripts and outputs in
`A_checks/`). Journal page numbers are used throughout.

| Key | Reference | DOI |
|---|---|---|
| P98 | Papadopoulos I.V. (1998) FFEMS 21:269-285 | 10.1046/j.1460-2695.1998.00459.x |
| BP05 | Bernasconi A., Papadopoulos I.V. (2005) Comput Mater Sci 34:355-368 | 10.1016/j.commatsci.2005.01.005 |
| MA02 | Mamiya E.N., Araújo J.A. (2002) Mech Res Commun 29:141-151 | 10.1016/S0093-6413(02)00239-2 |
| A11 | Araújo J.A., Dantas A.P., Castro F.C., Mamiya E.N., Ferreira J.L.A. (2011) IJF 33:1092-1100 | 10.1016/j.ijfatigue.2011.01.002 |

---

## 0. Summary of findings

1. **Four plane-level definitions** appear in P98/BP05/A11: Longest Projection (LP), Longest Chord
   (LC), Minimum Circumscribed Circle (MCC), Maximum Rectangular Hull (MRH). MA02 adds a
   deviatoric (5-D) "prismatic hull" quantity, and cites MCC hypersphere (Crossland), Deperrois
   (iterated longest chords) and Bin Li (MCC + ellipse) definitions.
2. **All four plane-level definitions are well defined on a closed polygon and are functions of its
   vertices only** [INFERRED, elementary convexity]: the MCC of a polygon is the MCC of its vertex
   set (a disc is convex), the diameter (LC/LP length) is attained at two vertices, and the width
   of a polygon in any direction is attained at vertices (so the rectangular hulls, hence MRH, are
   functions of the convex hull). P98 explicitly *defines* MCC on a polygon of sampled vertices
   [STATED p.275] and BP05 does the same [STATED p.358-359].
3. **LC and MCC coincide only for centrally symmetric paths** (lines, harmonic ellipses, the Kim
   parallelogram). On a triangle they differ: P98 example 3 gives LC amplitude $a/3$ but MCC
   amplitude $2a/(3\sqrt3)$ (ratio $2/\sqrt3 = 1.155$) [CHECK]. P98 itself only complains about
   the non-unique *mean* of LC, not its amplitude. **Consequence for the repo**: the current
   `np_shear_rule = "longest_chord"` is described as "the MCC radius" for MWCM and as "the
   longest chord" for FS/LI/...; on the Gates triangle these must be split into two polygon rules.
4. **MRH (A11) is the general-path quantity that reduces, for one harmonic, to the repo's `rss`
   rule** $\sqrt{a^2+b^2}$: A11 states that for isofrequency sinusoidal loads every rectangular hull
   gives the same value [STATED p.1095-1096, citing MA02]; I verified it [CHECK]. MRH is not
   normalised to MCC: circle of radius $a$ gives $\sqrt2 a$ [STATED Fig.12]. It is defined for any
   path but its maximisation over the hull angle is done numerically (10° steps) [STATED p.1098].
5. **MA02 (prismatic hull in deviatoric space)** gives, for one harmonic, exactly the repo's
   $\sqrt{J_{2,a}}$ MCE value (times $\sqrt2$ because its coordinates use the Frobenius norm). It
   is **not basis-independent for general paths**, needs a Dang Van centre, and the authors
   restrict it to paths whose convex hull is close to an ellipsoid [STATED p.149].
6. **Reproductions.** P98 Tables 1-3 and Eqs. 21-25: reproduced exactly, with one sign
   inconsistency (Table 2 / Fig. 9a vs Eq. 20) and two text misprints. BP05 Tables 1, 3 (n = 10 to
   160) and 4: reproduced to the printed 6 significant figures, after identifying the sampling
   ($t_i = iT/n$, $i = 0\dots n-1$) and the spline parametrisation (uniform in vertex index). MA02
   Tables 1-4 "our model" column: reproduced to 0.00 points at phases 0°, 45°, 90°, 180° with an
   [INFERRED] Crossland-type calibration (the paper does not state it); small unexplained
   deviations (0.08-0.21 points) at 30°, 60°, 120°. A11: the maximum MCC and MRH amplitudes of
   Fig. 9 are reproduced for all 21 tests (figure reading); the EI values depend on the
   critical-plane tolerance and are reproduced (test 12, stated in the text: 28.44 / −2.87 vs
   28.4 / −2.9) only with a near-zero band, not with the stated 99 % band; tests 16-17 contradict
   their printed material constants (probable copy error).

---

## 1. Papadopoulos (1998), FFEMS 21:269-285 (P98)

### 1.1 Setting [STATED p.271-272]

Plane $\Delta$ with unit normal $\mathbf n(\varphi,\theta)$, Eq. (13). Stress vector
$\mathbf S_n = \boldsymbol\sigma\cdot\mathbf n$ (Eq. 3); normal stress vector
$\boldsymbol\sigma_n = (\mathbf n\cdot\boldsymbol\sigma\cdot\mathbf n)\,\mathbf n$ (Eq. 4); shear
stress vector
$$\boldsymbol\tau = \boldsymbol\sigma\cdot\mathbf n-(\mathbf n\cdot\boldsymbol\sigma\cdot\mathbf n)\,\mathbf n \qquad (5)$$
During a cycle the tip of $\boldsymbol\tau$ describes a closed curve $\Psi$ on $\Delta$ (the
projection of the curve $\Omega$ described by $\mathbf S_n$).

Normal stress, Eq. (6) [STATED p.272]:
$$\sigma_{n,a}=\tfrac12\Big(\max_t \mathbf n\cdot\boldsymbol\sigma(t)\cdot\mathbf n-\min_t \mathbf n\cdot\boldsymbol\sigma(t)\cdot\mathbf n\Big),\qquad
\sigma_{n,m}=\tfrac12\Big(\max_t (\cdot)+\min_t (\cdot)\Big).$$
This is defined for any periodic history (max/min of a scalar over one period).

Critical plane: $\max\tau_a=\max_{\varphi,\theta}\{\tau_a(\varphi,\theta)\}$, Eq. (7). The mean shear
stress is taken as a positive quantity independent of polarity, $|\tau_m|$ [STATED p.270]. In the
fatigue-limit form (Eq. 2) $\tau_m$ is dropped [STATED p.270].

In-plane frame used in the examples [STATED p.277 Eqs. 13-16]:
$$\mathbf n=\begin{pmatrix}\sin\theta\cos\varphi\\ \sin\theta\sin\varphi\\ \cos\theta\end{pmatrix},\;
\mathbf l=\begin{pmatrix}-\sin\varphi\\ \cos\varphi\\ 0\end{pmatrix},\;
\mathbf r=\begin{pmatrix}-\cos\theta\cos\varphi\\ -\cos\theta\sin\varphi\\ \sin\theta\end{pmatrix},\quad
\tau_l=\mathbf l\cdot\boldsymbol\sigma\cdot\mathbf n,\;\tau_r=\mathbf r\cdot\boldsymbol\sigma\cdot\mathbf n .$$

### 1.2 Definitions compared

**(a) Longest Projection (LP)**, attributed to Grubisic & Simbürger [STATED p.272-273, Fig. 2a]:
project $\Psi$ on every line of $\Delta$ through the origin O; $\tau_a = A'Z'/2$, half the longest
projection; $\tau_m = OM'$, $M'$ the midpoint of that projection.

- Counterexample 1 [STATED p.273-274, Fig. 3a]: path $A\to Z\to A$, a segment AZ whose midpoint M
  satisfies $OM \perp AZ$. LP gives $\tau_a = AZ/2$ (correct) but $\tau_m = 0$ because $M'\equiv O$,
  whereas the "intuitive" value is $OM$.

**(b) Longest Chord (LC)**, attributed to Lemaitre & Chaboche [STATED p.274, Fig. 2b]: among all
chords joining two points of $\Psi$ take the longest, AZ; $\tau_a = AZ/2$; $\tau_m$ = length of
OM, M the midpoint of AZ.

- Counterexample 2 [STATED p.274, Fig. 3b]: $\Psi$ an isosceles triangle ABC with AB = AC the two
  longest chords: $\tau_a$ unaffected, but two candidate means OD, OE (midpoints D, E). "the longest
  chord of a curve is not necessarily unique" [STATED p.274].

**(c) Minimum Circumscribed Circle (MCC)** [STATED p.274-276]: first locate the mean, then the
amplitude. $\tau_m$ is the vector to the centre of the minimum circle circumscribed to $\Psi$;
$\tau_a$ its radius. The curve is approximated by the polygon P of $m$ sampled vertices
$\boldsymbol\tau(t_i)$, $i=1..m$ ("By increasing m, one can make the polygon P be as close to $\Psi$
as one wishes" [STATED p.275]). The minimum circumscribed circle of P is unique [STATED p.275,
citing Lay 1982].
$$\boldsymbol\tau_m=\min_{\mathbf w}\Big\{\max_{t_i}\|\boldsymbol\tau(t_i)-\mathbf w\|\Big\}\qquad(8)$$
$$R'=\max_{t_i}\|\boldsymbol\tau(t_i)-\mathbf w'\|\qquad(9)$$
$$\tau_m=\|\boldsymbol\tau_m\|,\qquad \tau_a=\max_{t_i}\|\boldsymbol\tau(t_i)-\boldsymbol\tau_m\|\qquad(12)$$
Note [INFERRED]: Eq. (8) is printed with "min"; it must be read as the minimiser (arg min) $\mathbf w$,
since the left side is a vector; the minimum value is $\tau_a$ (Eq. 12).

Theorem [STATED p.276, proof in Papadopoulos 1987 thesis]: the MCC of a plane polygon P is either
a circle whose diameter is a segment joining two vertices, or the circumcircle of a triangle of
three vertices.

Algorithm [STATED p.276, steps 1-4]:
1. Build all $n_D=\binom m2$ vertex pairs (sides and chords), Eq. (10); draw the circle having each
   as diameter.
2. Build all $n_T=\binom m3$ vertex triangles, Eq. (11); draw each circumcircle.
3. For each of the $n_D+n_T$ circles compute the distances from its centre to all vertices; if all
   are "smaller than or equal to the radius" the circle contains P; store it in set C.
4. The circle of smallest radius in C is the MCC.

Previous incremental algorithm of Dang Van et al. 1989 [ref 18]: "the convergence of which to the
solution is not demonstrated" [STATED p.276].

Uniqueness [STATED p.277]: "Because of the uniqueness of the Minimum-Circumscribed Circle, no
counterexample producing inconsistent results exists."

General-path statements [STATED p.271-275]: the path is "a closed curve" of "a complex periodic
load"; the method is applied to the polygon of samples. Nothing is said about multi-loop paths,
sub-cycles, or non-convexity [STATED by absence]. [INFERRED] For a polygonal path, the MCC of the
polygon equals the MCC of its vertices (the disc is convex; any segment between two enclosed
vertices is enclosed), so Eq. (8) on the vertices is **exact**, not an approximation. Repeated loops
in one period, self-intersections and non-convexity do not change the MCC (it depends only on the
convex hull of the visited set). That is precisely why MCC cannot count sub-cycles: a period
containing a large loop and a small loop is reduced to the large one.

Statements on special classes [STATED p.280-281]: for **proportional** loading LP, LC and MCC give
identical $\tau_a,\tau_m$; for **affine** loading ($\boldsymbol\sigma_m\neq k\boldsymbol\sigma_a$,
path a segment not through the origin) LC and MCC agree and LP fails on the mean.

### 1.3 Worked examples (reproduction candidates)

All use the plane $\varphi=45^\circ$, $\theta=30^\circ$, giving [STATED Eq. 20 p.279]
$\tau_l=-\tfrac14(\sigma_{xx}-\sigma_{yy})$, $\tau_r=-\tfrac{\sqrt3}{8}(\sigma_{xx}+\sigma_{yy})$
[CHECK: reproduced from Eqs. 13-16].

**Example 1, proportional biaxial** [STATED p.278-280, Eq. 17, Fig. 6-7, Table 1]:
$\sigma_{xx}=2af(t)+3a$, $\sigma_{yy}=af(t)+3a/2$, $f$ triangular, $-1\le f\le 1$; instants A, B,
C, D at $0, T/4, T/2, 3T/4$ ($f = 0, 1, 0, -1$ [INFERRED from Table 1]).
Table 1: $\tau_l=(-3a/8,-5a/8,-3a/8,-a/8)$, $\tau_r=(-9\sqrt3a/16,-15\sqrt3a/16,-9\sqrt3a/16,-3\sqrt3a/16)$.
Results: $\tau_a=\sqrt{31}\,a/8$ (Eq. 21), $\boldsymbol\tau_m=(-3a/8,-9\sqrt3a/16)$,
$\tau_m=3\sqrt{31}\,a/16$ (Eq. 22), identical for LP, LC, MCC.
[CHECK] all eight table entries exact; MCC (pairs + triples, and Welzl) radius $0.695971a$ =
$\sqrt{31}/8$, $|\tau_m| = 1.043956a = 3\sqrt{31}/16$; LC and LP identical. **Agreement exact.**

**Example 2, affine biaxial** [STATED p.280-281, Fig. 8-9, Table 2, Eq. 23]: amplitude and mean of
each component equal to $a$, out of phase (Fig. 8a: $\sigma_{xx}=a+af$, $\sigma_{yy}=a-af$
[INFERRED from the figure]). Results: $\boldsymbol\tau_m=(0,-\sqrt3a/4)$, $\tau_m=\sqrt3a/4$,
$\tau_a=a/2$; LC = MCC; LP gives $\tau_m=0$.
[CHECK] $\tau_a$, $\tau_m$, LC, LP **exact**. **Sign inconsistency** [CHECK]: Eq. (20) with the
Fig. 8 history gives $\tau_l(B)=-a/2$, $\tau_l(D)=+a/2$, whereas Table 2 and Fig. 9(a) print
$\tau_l(B)=+a/2$, $\tau_l(D)=-a/2$. Fig. 9(b) places B at $\tau_l=-a/2$, consistent with Eq. (20).
The path is symmetric about the $\tau_r$ axis, so no result is affected. A reproduction test should
compare Table 2 up to the sign of $\tau_l$, or as a strict `xfail` on the two entries with this
reason. Text misprint: p.280 prints "$\tau_r$ constant and equal to $-\sqrt3a/\sqrt4$" twice; the
literal value $-\sqrt3a/2$ contradicts Table 2, Eq. (23) and Eq. (20) ($-\sqrt3a/4$).

**Example 3, triangular path, both definitions fail** [STATED p.281-283, Fig. 10-13, Table 3,
Eqs. 24-25]: $\sigma_{xx}$, $\sigma_{yy}$ between 0 and $2a$, triangular (asymmetric sawtooth),
$\sigma_{xx}$ peaking at $T/4$, $\sigma_{yy}$ at $3T/4$ (Fig. 10a). Stress vertices A = (0, 0),
B = (2a, 2a/3), C = (4a/3, 4a/3), D = (2a/3, 2a) in $(\sigma_{xx},\sigma_{yy})$, read from Fig. 10(b)
and confirmed by Table 3 [CHECK]; C lies on BD, so the path is the triangle ABD.
Table 3: $\tau_l=(0,-a/3,0,a/3)$, $\tau_r=(0,-a/\sqrt3,-a/\sqrt3,-a/\sqrt3)$. $\Psi$ is equilateral
with side $2a/3$ [STATED p.282].
- LP: three maximising lines, means $\{0, a/3, a/3\}$ [STATED p.282-283; CHECK].
- LC: three longest chords (the sides), means $AM_1=AM_2=a/3$, $AM_3=a/\sqrt3$ [STATED p.283; CHECK]
  (A coincides with O here).
- MCC: none of the 3 diameter circles encloses the path, the circumcircle does:
  $\boldsymbol\tau_m=(0,-2a/(3\sqrt3))$ (Eq. 24), $\tau_a=\tau_m=2a/(3\sqrt3)$ (Eq. 25) [CHECK exact:
  0.384900a].
- **Text misprint**: p.283 states "the coordinates of the centre of this circle are
  $(0, 2a/3\sqrt3)$"; Eq. (24), Fig. 13(d) and the geometry give $(0,-2a/(3\sqrt3))$.
- **Not stated in the paper, but important** [CHECK]: the LC *amplitude* here is $a/3 = 0.3333a$,
  the MCC amplitude $0.3849a$: they differ by $2/\sqrt3$. MRH (A11) gives $0.4553a$.

Path data for a test: the three examples are fully specified by vertices and give closed forms, so
they can be exact (to rounding) reproduction tests of an MCC / LC / LP routine on polygon input.

### 1.4 Repository status for P98

- MCC: `shear_amplitude(..., "mcc_harmonic")` and `np_shear_rule="longest_chord"` compute the
  semi-major axis of a **single-harmonic** ellipse (closed form). For a centred ellipse this equals the
  MCC radius and half the longest chord. Harmonic only: the module docstring says it "does not
  enclose arbitrary sampled or multi-frequency paths". No general MCC solver exists in the repo
  [checked: `models/utils/shear_amplitude.py`, `eval/evaluator.py::_apply_harmonic_overrides`].
- The repo's MCC **mean** is the harmonic centre (midpoint of the two load steps); for a polygon the
  MCC centre is not the vertex-average or the component mid-range in general (Example 3:
  centre $-2a/(3\sqrt3)$ in $\tau_r$, whereas the $\tau_r$ mid-range is $-a/(2\sqrt3)$) [CHECK].
- LP: not implemented (correctly; it is the rejected definition).

---

## 2. Bernasconi & Papadopoulos (2005), Comput Mater Sci 34:355-368 (BP05)

### 2.1 Definitions [STATED p.356-359]

- Normal stress amplitude and mean as P98, Eqs. (3)-(5); shear vector Eq. (6).
- Proportional loading $\boldsymbol\sigma(t)=\boldsymbol\sigma_a f(t)+\boldsymbol\sigma_m$,
  $\boldsymbol\sigma_m=k\boldsymbol\sigma_a$, $f\in[-1,1]$ with zero time average (Eq. 7):
  $\tau_a=\|\boldsymbol\sigma_a\cdot\mathbf n-(\mathbf n\cdot\boldsymbol\sigma_a\cdot\mathbf n)\mathbf n\|$ (Eq. 11),
  $\tau_m=k\,\tau_a$ (Eq. 12). Affine loading: Eq. (8), $\boldsymbol\sigma_m\ne k\boldsymbol\sigma_a$.
  [INFERRED] Eqs. (11)-(12) assume $\max f = -\min f = 1$; the "zero mean value" condition is not
  what makes them hold (an asymmetric $f$ with zero average and range $[-1,1]$ still gives these).
- Three definitions (Sect. 2.1-2.3, Fig. 2): longest chord (non-unique for an acute isosceles
  triangle, Fig. 3), longest projection (two longest projections for the same triangle), MCC:
  $$\boldsymbol\tau_m=\min_{\boldsymbol\tau'}\max_{t\in T}\|\boldsymbol\tau(t)-\boldsymbol\tau'\|\quad(13),\qquad
  \tau_a=\max_{t\in T}\|\boldsymbol\tau(t)-\boldsymbol\tau_m\|\quad(14).$$
  "This method is the only one, amongst the three existing, to allow for a unique mean shear stress
  value (and amplitude) for any possible shear stress path and thus for any periodic
  non-proportional or proportional loading" [STATED p.359]. Same arg-min reading of Eq. (13) as P98.
- "the radius of the MCC ... is at present the preferred definition of the shear stress amplitude.
  Actually, this proposal is applicable to any periodic stress path" [STATED p.356].
- Affine closure (Sect. 5, Eqs. 20-23) [STATED p.367]: $\tau_m=\|\boldsymbol\sigma_m\cdot\mathbf n-(\mathbf n\cdot\boldsymbol\sigma_m\cdot\mathbf n)\mathbf n\|$,
  $\tau_a=\|\boldsymbol\sigma_a\cdot\mathbf n-(\mathbf n\cdot\boldsymbol\sigma_a\cdot\mathbf n)\mathbf n\|$.
- **Centrally symmetric paths** [STATED p.367, Eqs. 24-25]: for
  $\sigma_{ij}=\sigma_{ij,a}\sin(\omega t-\varphi_{ij})+\sigma_{ij,m}$ the path "has a centre of
  symmetry, which is given by the mean stress state", the mean shear is derived from
  $\sigma_{ij,m}$ only (Eq. 25), and the MCC problem "reduces to a problem of a simple maximisation
  over time of the shear stress derived from the time dependent parts". "This result can be
  generalised also for non-sinusoidal loadings, provided that the load path in the stress space
  possesses a centre of symmetry." [STATED p.367]. **Relevance**: the Kim parallelogram (triangular
  waves, any phase) is centrally symmetric about the mean, so on every plane
  $\tau_a=\max_k\|\boldsymbol\tau_k-\boldsymbol\tau(\boldsymbol\sigma_m)\|$ over the vertices
  [INFERRED from the stated generalisation + polygon convexity]; the Gates triangle is not.
- Deviatoric analogue: "fatigue criteria based on the stress deviator [9] require the solution of
  the similar problem of finding the smallest enclosing hypersphere ... in the 5-dimensional
  Euclidean space" [STATED p.368]; randomised planar algorithms "can be adequately adapted"
  (Welzl 1991, ref [21]) [STATED p.368]. No 5-D algorithm is given.

### 2.2 Algorithms (all exact except IA and the optimiser) [STATED p.359-363]

| Algorithm | Exact? | Cost | Notes |
|---|---|---|---|
| Points Combination (PCA, P98) | exact "apart from numerical precision" [p.359] | $O(n^4)$, Eqs. (15)-(16) | all pairs + triples |
| PCA of Weber et al. (Elzinga-Hearn variant) | exact | $O(n^2)$, Eq. (17) | steps 1-6 p.360-361; circles grow monotonically, finite termination [p.361] |
| Incremental (Dang Van) | no: converges within tolerances $e_r$, $e_\tau$; constant $0<\kappa<1$ | $O(n)$ observed | steps 1-8 p.361-362; Weber et al. found convergence "could not be ensured" if $R_{j+1}-R_j<\|\tau_m^{(j+1)}-\tau_m^{(j)}\|$ |
| `fminimax` (SQP) | no: optimiser tolerances | | |
| Randomised (de Berg et al.; Welzl-type) | exact | expected $O(n)$ | steps 1-4 p.362-363; recommended [p.367-368] |

Tie handling: none needed (the MCC is unique). Numerical "contains" test uses $\le$ (P98 step 3);
an implementation needs a tolerance [INFERRED].

### 2.3 Numerical examples (reproduction tests) [STATED p.364-366]

Settings [STATED p.364]: Matlab 6.5; IA with $\kappa=0.05$; IA and optimiser started at the time-mean
of $\tau_u,\tau_v$; tolerances chosen to reach the PCA values "using six significant figures".

**Path 1** (from ref [15]), Eq. (18): $\tau_u=100\sin\omega t$, $\tau_v=100\sin(2\omega t-\pi/4)$;
four contact points; $\tau_{u,m}=0$ by symmetry. Table 1 ($n$ points):

| n | $\tau_a$ paper | computed | $\|\tau_m\|$ paper | computed |
|---|---|---|---|---|
| 30 | 124.737 | 124.73763 | 18.0570 | 18.05706 |
| 60 | 124.879 | 124.87861 | 17.8393 | 17.83935 |
| 120 | 124.983 | 124.98345 | 17.6776 | 17.67767 |
| 240 | 124.983 | 124.98345 | 17.6776 | 17.67767 |

[CHECK] with $t_i=iT/n$, $i=0..n-1$ (equivalently `linspace(0,T,n+1)`; `linspace(0,T,n)` does not
reproduce: $|\tau_m|$ off by 0.58 at n = 30). Largest difference $6\times10^{-4}$ in $\tau_a$,
i.e. one unit of the 6th significant figure (n = 30 and the $\tau_m$ entries look truncated,
n = 60 rounded): within the stated six-figure tolerance. Continuous limit [CHECK, 2e6 samples]:
$\tau_a = 125.000$, $\tau_m = 17.6777 \approx 12.5\sqrt2$ (numerical, closed form not claimed).

**Path 2**, Weber et al. 10-point path, Table 2 (exact vertices):
$(\tau_u,\tau_v)$ = (14, 15), (11, 81/4), (7, 11+5√3), (5, 15), (6, 6), (7, 11−5√3), (11, 7/4),
(15, 9), (21, 10), (22, 11). Table 3, n = 10: $\tau_a=10$, centre (12, 11).
[CHECK] exact: three vertices at distance 10 from (12, 11): (7, 11±5√3) and (22, 11).
Denser paths (n = 20, 40, 80, 160) by "cubic spline interpolation ... with periodic end conditions"
[STATED p.365]; the parametrisation is not stated. [CHECK] Uniform parameter in the vertex index
(knots 0..10, samples $q_i = 10i/n$) reproduces Table 3 to all printed digits
(e.g. n = 20: 10.3454 / 12.4503 / 10.8670; n = 160: 10.3850 vs 10.3851 printed, others exact).
Chord-length parametrisation does not (10.06 vs 10.35). Fig. 10 plots the path centred on the
MCC centre [INFERRED: vertices (22, 11) and (7, 19.66) appear at (10, 0) and (−5, 8.66)].

**Path 3**, Eq. (19): $\tau_u=100\sin\omega t+50\cos2\omega t+50$,
$\tau_v=100\sin(2\omega t-\pi/3)+50\sin\omega t$. Table 4:

| n | $\tau_a$ | $\tau_{u,m}$ | $\tau_{v,m}$ | computed |
|---|---|---|---|---|
| 30 | 139.370 | 39.3432 | 23.8853 | 139.3702, 39.3432, 23.8853 |
| 60 | 139.847 | 39.2287 | 23.4603 | 139.8476, 39.2287, 23.4603 |
| 120 | 140.058 | 39.3420 | 23.6898 | 140.0582, 39.3420, 23.6898 |
| 240 | 140.074 | 39.3240 | 23.6808 | 140.0744, 39.3240, 23.6808 |

[CHECK] exact to the printed digits with the same sampling. Continuous limit 140.081 at
(39.320, 23.676).

These three tables are good reproduction tests for an exact polygon MCC routine (they test the
algorithm on non-symmetric, multi-contact, non-convex, self-intersecting closed paths: Path 1 is a
figure-of-eight-like curve, Fig. 7). They do not test any fatigue criterion.

### 2.4 Repository status for BP05

No general MCC (2-D or 5-D) solver exists [checked]. The repo's harmonic closed forms are exact for
one harmonic; BP05's Path 1 and Path 3 are two-harmonic paths, out of the importer's scope today.

---

## 3. Mamiya & Araújo (2002), Mech Res Commun 29:141-151 (MA02)

### 3.1 Criterion form and quantities [STATED p.141-146]

$$\tau_{eq}+\kappa\,p_{\max}\le\lambda\qquad(1)$$
$\tau_{eq}$ "equivalent shear stress amplitude", $p_{\max}$ maximum hydrostatic stress over the
history; $\kappa,\lambda$ material parameters. **The paper does not state how $\kappa,\lambda$ are
calibrated** [STATED by absence; checked every page].

Definitions it reviews [STATED p.141-143]:
- Crossland: $\tau_{eq}$ = radius of the minimum hypersphere containing the deviatoric path,
  written as $\tau_{eq}=\sqrt{J_{2,a}}:=\max_t\sqrt{\tfrac12\mathbf X(t)\cdot\mathbf X(t)}$ (Eq. 5),
  "essentially the radius of the circumscribing hypersphere".
- Deperrois: $\tau_{eq}=\frac{\sqrt2}{2}\sqrt{\sum_{i=1}^5 D_i^2}$ (Eq. 2), $D_5$ longest chord of
  the deviatoric path, then project on the orthogonal subspace and repeat. Criticised (Papadopoulos
  et al. 1997) for non-unique longest chords making the orthogonal subspace ill posed [STATED p.142].
- Bin Li et al.: biaxial case, MCC radius $R_a$ (Dang Van et al. 1989 approach), then a
  circumscribed ellipse with major semi-axis $R_a$ and minor $R_b$: $\tau_{eq}=\sqrt{R_a^2+R_b^2}$
  (Eq. 3).
- Minimum circumscribed ellipsoid: $\tau_{eq}=\sqrt{\sum_{i=1}^5\lambda_i^2}$, $\lambda_i$ semi-axes
  of the circumscribing ellipsoid chosen to minimise $\tau_{eq}$ (Eq. 6).

Microscopic deviatoric stress [STATED p.142 Eq. 4]: $\mathbf X=\mathbf S-\mathrm{dev}(\boldsymbol\rho)$,
$\boldsymbol\rho$ the stabilised residual stress after shakedown (Dang Van et al. 1989). Only the
convex hull of the path $\Delta$ is assumed to matter [STATED p.142-143].

### 3.2 Prismatic hull definition [STATED p.143-146]

Orthonormal basis of the deviatoric space, Eq. (8), and components, Eq. (9):
$$x_1=\sqrt{\tfrac32}X_{xx},\; x_2=\tfrac1{\sqrt2}(X_{yy}-X_{zz}),\; x_3=\sqrt2X_{xy},\; x_4=\sqrt2X_{xz},\; x_5=\sqrt2X_{yz}.$$
**Misprint** [CHECK]: Eq. (9) prints $x_2=\frac1{\sqrt2}(X_{yy}(t)-X_{yy}(t))$ (identically zero);
the basis $\mathbf N_2=\mathrm{diag}(0,1/\sqrt2,-1/\sqrt2)$ of Eq. (8) gives $X_{yy}-X_{zz}$.

Proposition 1 (Eq. 11) [STATED p.144-146]: for an ellipsoid centred at the origin and **any**
orthonormal basis, the circumscribing rectangular prism with faces normal to the basis satisfies
$\sum\lambda_i^2=\sum a_i^2$ ($a_i$ distances centre-faces). Hence, "whenever the ellipsoid is a good
approximation for the convex hull", [STATED p.146]
$$\tau_{eq}:=\Big(\sum_{i=1}^5 a_i^2\Big)^{1/2}\quad(22,28),\qquad a_i:=\max_t|x_i(t)|\quad(23,27).$$
Procedure [STATED p.146, bullets, Eqs. 24-28]: $\mathbf S(t)$; $\mathrm{dev}(\boldsymbol\rho)$ "as
proposed by Dang Van et al. (1989)"; $\mathbf X(t)=\mathbf S(t)-\mathrm{dev}(\boldsymbol\rho)$;
components in an "arbitrarily chosen" basis; $a_i=\max_t|x_i(t)|$; $\tau_{eq}$.

Points to note:
- **Norm**: the $x_i$ are Frobenius coordinates ($\|\mathbf x\|^2=\mathbf X:\mathbf X$), so
  $\tau_{eq}$ of Eq. (28) is $\sqrt2$ times a $\sqrt{J_2}$-type value (pure torsion $\tau$:
  $\tau_{eq}=\sqrt2\tau$), whereas Eq. (5) uses $\sqrt{\tfrac12\mathbf X:\mathbf X}$ [CHECK,
  algebra]. The error index (Eq. 29) is invariant to this factor if $\kappa,\lambda$ are calibrated
  with the same norm [INFERRED].
- **Centre**: $a_i=\max|x_i|$ is measured from the Dang Van residual-stress shift, **not** from the
  component mid-range. The 2005 GAM paper (in the repo, `goncalves_araujo_mamiya.py`) instead uses
  $a_i=(\max-\min)/2$ (A.17). For a centrally symmetric path both agree [INFERRED].
- **Basis dependence**: Proposition 1 holds for ellipsoids. For a polygon (e.g. the Gates
  triangle) $\sum a_i^2$ depends on the basis, and MA02 gives no rule to choose it [STATED: the basis
  is "arbitrarily chosen"; INFERRED consequence]. A11 (p.1095) says that for more general paths "a
  rotation of the Hull may be necessary around up to five stress axes, requiring an optimizing
  algorithm" and refers to Mamiya, Araújo & Castro (2009) IJF 31:1144-1153 (prismatic hull), not
  supplied.
- **Scope**: "application of our criterion is restricted to cases where the shape of the convex
  hull circumscribing the microscopic loading path in dev³ approximates well from an ellipsoid"
  [STATED p.149].

### 3.3 Reproduction of Tables 1-5 [CHECK]

Single-harmonic, zero-mean-centred deviatoric path: $a_i=\sqrt{p_i^2+q_i^2}$, hence
$\tau_{eq}/\sqrt2=\sqrt{J_2(\mathbf S_{\sin})+J_2(\mathbf S_{\cos})}$ = the repo's
`sqrt_j2_amplitude(rule="mce")`; for bending-torsion $=\sqrt{\sigma_a^2/3+\tau_a^2}$ whatever the
phase. With the **[INFERRED] Crossland-type calibration** $\lambda=t_{-1}$, $\kappa=3t_{-1}/f_{-1}-\sqrt3$
(in $\sqrt{J_2}$ units; fully reversed torsion and bending), $p_{\max}=\sigma_m/3+\sigma_a/3$:

| Table | rows | max \|I(computed) − I^d(paper)\| | rows exact to 0.01 |
|---|---|---|---|
| 1 hard steel (f = 313.9, t = 196.2) | 10 | 0.17 | all rows at β = 0°, 90° |
| 2 34Cr4 (410, 256) | 12 | 0.09 | all except β = 60°, 120° (0.08-0.09) |
| 3 42CrMo4 (398, 260) | 9 | 0.00 | all (β = 0, 90, 180) |
| 4 30NCD16 (660, 410) | 10 | 0.10 | all except β = 60° (0.10) |
| 5 25CrMo4 (361, 228), triaxial | 8 | 0.21 | β/γ = 0, 90, 180 |

The deviations appear only at phases 30°, 60°, 120° (and γ = 60° in Table 5), are small, and are
positive in Tables 1, 2, 4. Unexplained [INFERRED candidate causes: the authors' time
discretisation and/or the Dang Van incremental centre]; the formula is phase-independent and the
β = 45° row of Table 4 matches exactly. The Crossland column $I^a$ (MCC) reproduces at 0° and 90°;
Table 2 row β = 120° prints −5.1 where symmetry with β = 60° (identical amplitudes 315/158) requires
−12.3 (possible misprint in the Crossland column; the "our model" column is symmetric, −0.19
both). Table 5 phase convention assumed: $\sigma_y\propto\sin(\omega t-\beta)$,
$\tau\propto\sin(\omega t-\gamma)$ [INFERRED; reproduces the β, γ = 0/90/180 rows exactly].

Consequence: MA02 Tables 1-4 are an independent published reproduction target for the repo's
**CROSSLAND with `--j2-amplitude mce`** (harmonic, already supported), subject to the calibration
being confirmed as Crossland's. This was not asked but is cheap.

### 3.4 Repository status for MA02

- Harmonic: equal to `sqrt_j2_amplitude(rule="mce")` [CHECK, algebra above]; the repo cites
  Papuga et al. (2021) Eq. 57 for that rule.
- The MA02 criterion itself (with $p_{\max}$) is not registered as a separate model [checked:
  `registry.py` has GAM (2005), not MA02]; it coincides with CROSSLAND + MCE for harmonic loading
  under the inferred calibration.
- General paths: not implemented; the definition is basis-dependent and out of the authors' stated
  scope for non-ellipsoidal hulls.

---

## 4. Araújo et al. (2011), IJF 33:1092-1100 (A11)

### 4.1 Definitions [STATED p.1093-1096]

- Traction $\mathbf t=\mathbf T\mathbf n$ (Eq. 1), normal $\sigma(t)=(\mathbf T(t)\mathbf n\cdot\mathbf n)\mathbf n$
  (Eq. 2), shear $\boldsymbol\tau(t)=\mathbf T(t)\mathbf n-\boldsymbol\sigma(t)$ (Eq. 3).
- MCC: Eqs. (4)-(5), same min-max as P98 Eq. (8) (same arg-min reading). Computed in A11 with an
  **incremental** method (expansion factor $\chi=0.05$, convergence $c_f=10^{-6}$) [STATED p.1094,
  1098]: not the exact algorithm.
- Remark on non-convex paths [STATED p.1093]: for "a non-convex polygonal stress path ... there will
  be a minimum circle bounding such a path, which does not circumscribe it"; "Minimum Bounding
  Circle" would be more appropriate; the MCC name is kept. (Terminology only; the quantity is the
  same minimum enclosing circle.)
- Drawback of MCC [STATED p.1094, Fig. 2, Fig. 12a]: a proportional and a non-proportional path
  may have the same MCC.
- **Maximum Rectangular Hull (MRH)** [STATED p.1094, Eqs. 6-8, Fig. 3]:
  $$a_i(\varphi)=\tfrac12\Big[\max_t\tau_i(\varphi,t)-\min_t\tau_i(\varphi,t)\Big],\ i=1,2\quad(6)$$
  $$\tau_a(\varphi)=\sqrt{a_1^2(\varphi)+a_2^2(\varphi)}\quad(7),\qquad
  \tau_a=\max_\varphi\sqrt{a_1^2(\varphi)+a_2^2(\varphi)}\quad(8)$$
  $\tau_i(\varphi,t)$ = components of $\boldsymbol\tau$ in in-plane axes rotated by $\varphi$.
  Motivation: only states on the convex hull of $\Psi$ matter; the MRH replaces the convex hull
  [STATED p.1094-1095, Fig. 4]. The **maximum** (not minimum) hull is chosen because the minimum
  hull cannot distinguish a circle from the circumscribed square (Fig. 12) [STATED p.1099-1100].
- No mean shear stress is defined with MRH [STATED by absence]; the MWCM used only needs $\tau_a$
  and $\sigma_{n,\max}$.
- Harmonic reduction [STATED p.1095-1096]: "for isofrequency sinusoidal combined loadings ...
  rectangular hulls with any arbitrary orientation provide the same $\tau_a$ as proved in [27]"
  (MA02). [CHECK] an ellipse with semi-axes 3, 1 rotated by 0.3 rad gives 3.162278 for every
  $\varphi$ = $\sqrt{3^2+1^2}$. **So MRH = repo `rss` = $\sqrt{a^2+b^2}$ on one harmonic.**
- Closed forms [STATED Fig. 12 p.1099; CHECK]: circle radius $a$: MRH = $\sqrt2a$ (MCC = $a$);
  square of side $2a$: minimum rectangular hull $\sqrt2a$ (same as circle), MRH $2a$, "41 % larger".
- Algorithm [STATED p.1098-1099]: hull rotated in steps $\Delta\varphi=10^\circ$ ("ten rotations");
  "It can be shown that no more than five rotations of the Hull are necessary to obtain convergence
  towards the MRH". [INFERRED] No proof is given; 10° steps are not exact on polygons. On a polygon
  $a_i(\varphi)$ are piecewise sinusoidal (support function of the convex hull), so an exact
  maximum is attainable from the hull vertices by a 1-D piecewise search, but the paper does not
  give one. On test 12 below, 10° steps give 158.13 against 158.29 (0.1 %) [CHECK].
- Defined for arbitrary (multi-frequency) paths: the A11 data include frequency ratios
  $\lambda_{xy}=0.25$ to 8 [STATED Table 1].

### 4.2 Critical plane rule of A11 [STATED p.1097, Eqs. 14-16]

1. $\tau_a^{\max}=\max_{\varphi,\theta}\tau_a(\varphi,\theta)$ (Eq. 14);
2. candidates: $\tau_a^{\max}-tol\le\tau_a(\varphi,\theta)\le\tau_a^{\max}$ (Eq. 15), with text
   "where $\tau_a$ reaches at least 99 % of its maximum value $\tau_a^{\max}$ (the adopted
   tolerance, tol)";
3. critical plane: candidate with the largest $\sigma_{n,\max}$ (Eq. 16).
Grid $\Delta\varphi=\Delta\theta=1^\circ$ [STATED p.1098]. Motivating examples [STATED p.1097]:
$\sigma_x=242\sin\omega t$, $\tau_{xy}=121\sin(2\omega t-\pi/2)$ (four planes with the same $\tau_a$,
Fig. 6), and $\sigma_x=\sigma_y=250+205\sin\omega t$, $\tau_{xy}=96\sin\omega t$ (Fig. 7).

Criterion used: MWCM, $\tau_a+\kappa\,\sigma_{n,\max}/\tau_a\le\lambda$ (Eq. 9), $\kappa=t_{-1}-f_{-1}/2$,
$\lambda=t_{-1}$ (Eq. 10), $\rho_{\lim}=f_{-1}/(2t_{-1}-f_{-1})$ (Eq. 12), error index
$EI=(\tau_a+\kappa\sigma_{n,\max}/\tau_a-\lambda)/\lambda\cdot100$ (Eq. 13) [STATED p.1096].

### 4.3 Data (Table 1, p.1096)

21 tests, 6 steels, $\sigma_x=\sigma_{xa}\cdot$(wave), $\tau_{xy}=\tau_{xya}\cdot$(wave), frequency
ratio $\lambda_{xy}$ (τ to σ) and phase $\beta_{xy}$; fully reversed; limit at $2\times10^6$ cycles.
The waveform equations are not written; sinusoidal is stated generically ("synchronous and
asynchronous sinusoidal combined loadings" p.1098, Fig. 8). [INFERRED] $\sigma_x=\sigma_{xa}\sin\omega t$,
$\tau_{xy}=\tau_{xya}\sin(\lambda_{xy}\omega t-\beta_{xy})$.
Note: hard steel $f_{-1}=319.9$ MPa in A11 vs 313.9 MPa in MA02 Table 1 for the same Nishihara &
Kawamoto data (possible misprint in one of the two; not resolvable from these papers).

### 4.4 Reproduction attempt [CHECK]

Scripts: `check_araujo2011.py`, `run_araujo_all.py` (plane tables `araujo_planes_NN.npy`),
`analyse_araujo.py <tol>`; output `out_araujo2011.txt`. Assumptions [INFERRED]: waveforms of 4.3;
720 samples per σ-cycle over the common period; 1° grid on both spherical angles; exact MCC
(Welzl on the hull of the samples) instead of A11's incremental method; MRH maximised on a 0.25°
grid ("MRH") and with A11's 10° steps ("MRH10"). Reference values: Fig. 9 and Fig. 10 read from
the plots (±3 MPa, ±0.5-1.5 points), and the two EI pairs stated in the text (p.1098): test 12
MCC 28.4 / MRH −2.9, test 13 MCC 26 / MRH −2.2.

**(a) $\tau_a^{\max}$ (Fig. 9): reproduced for all 21 tests** within the reading accuracy, for both
MCC and MRH (e.g. test 8: 129.0 / 161.2 vs ≈129 / 161; test 12: 126.9 / 158.3 vs ≈127 / 157; test 14:
303.0 / 353.5 vs ≈303 / 352; test 21: 137.3 / 170.7 vs ≈137 / 170). The MRH ≥ MCC property stated
on p.1098 holds on every test. 10°-step MRH is lower by at most 0.5 MPa. This is the robust part.

**(b) EI on the critical plane (Fig. 10, text): sensitive to the plane rule, not robustly
reproducible.**

| tol (relative, Eq. 15) | outcome |
|---|---|
| 0.01 (the stated "99 %") | does **not** reproduce: test 1 (proportional) gives +0.92 vs −0.7; test 12 MRH +3.5 vs stated −2.9; test 13 MRH +2.5 vs −2.2 |
| 0 (max-τa plane, exact ties to max σn,max) | reproduces tests 1-10 within ≈0.7 points (MCC and MRH, e.g. 4: 7.88 vs 8.0; 8: 2.70 / 0.54 vs 2.7 / 0.5; 10: −2.36 / −0.67 vs −2.3 / −0.7), test 12 **28.44 / −2.87 vs stated 28.4 / −2.9**, tests 14, 15, 18-21 within ≈1 point; fails test 13 MCC (−19.4 vs 26) and test 11 MCC (−17.4 vs ≈−6) |
| 0.001 | test 13 MCC 26.23 (stated 26.0) but MRH −1.29 (stated −2.2); test 12 MRH −0.94 |

[INFERRED] The printed results correspond to a much tighter band than 1 % (close to the max-τa
plane); on flat MCC landscapes (tests 11, 13) the choice among near-ties flips σn,max between ≈85
and ≈300 MPa, so EI is ill-conditioned with respect to grid, sampling, MCC solver tolerance and
tol. Not a usable reproduction target beyond test 12 (and tests 1-10 as figure readings).

**(c) Tests 16-17 (39NiCrMo3) contradict their own table constants** [CHECK]: with the printed
$f_{-1}=585$, $t_{-1}=405$ MPa and $\tau_a\approx178$-$226$ MPa (which do match Fig. 9), EI must
be strongly negative (−40 to −12 for any tol), while Fig. 10 shows +15 / +6.5 and +12 / +8. The
printed constants are identical to those of 30NCD16 (tests 14-15) in the row above: probable
copy error in Table 1 (true constants not recoverable from the paper). Separately, A11 gives
30NCD16 $f_{-1}=585$, $t_{-1}=405$ while MA02 Table 4 gives 660 / 410 for 30NCD16 (both papers list Froustey & Lasserre 1989 among their sources; which values are right is not
resolvable from these two papers).

### 4.5 Repository status for A11

- MRH on one harmonic = `rss` (`SHEAR_RULES["rss"]`, `mce_harmonic`) [CHECK]. No general-path MRH.
- The A11 critical-plane rule (99 % band + max $\sigma_{n,\max}$) is not the repo's MWCM rule (max
  $\tau_a$ plane, ties to larger damage) [checked `mwcm.py` docstring]; it is A11's own variant.
- The repo's MWCM uses `longest_chord` and its docstring says $\tau_a$ "denotes the radius of the
  smallest circle enclosing the shear path (p.66), which yields the longest-chord shear rule". That
  identity holds only for centrally symmetric paths (Section 1.3, Example 3).

---

## 5. Which definitions are exact on polygonal paths

| Definition | Source | Defined on general closed path? | Exact from polygon vertices? | Unique? | Harmonic value | Repo today |
|---|---|---|---|---|---|---|
| $\sigma_{n,a},\sigma_{n,m}$ (half range / mid range) | P98 Eq. 6, BP05 Eqs. 4-5 | yes | yes (linear functional) | yes | $\sqrt{s^2+c^2}$, mean | harmonic only |
| Longest Projection | P98 (Grubisic) | yes | yes (diameter) | amplitude yes, mean no | semi-major axis, mean 0 | no (rejected) |
| Longest Chord | P98, BP05 (Lemaitre-Chaboche) | yes | yes (vertex pair) | amplitude yes, **mean no** | semi-major axis | `longest_chord`, harmonic only |
| MCC | P98, BP05, A11 | yes ("any periodic path") | yes (MCC of vertices) | yes (amplitude and mean) | semi-major axis | via `longest_chord`/`mcc_harmonic`, harmonic only |
| MRH | A11 | yes (incl. multi-frequency) | yes in principle (hull widths); paper uses 10° steps | amplitude yes (max value); no mean defined | $\sqrt{a^2+b^2}$ | `rss`/`mce_harmonic`, harmonic only |
| Prismatic hull, 5-D, $a_i=\max\|x_i\|$ | MA02 | stated for paths whose hull ≈ ellipsoid | basis-dependent; needs Dang Van centre | no for general paths | $\sqrt2\sqrt{J_2(S_s)+J_2(S_c)}$ | = `sqrt_j2_amplitude("mce")`·√2, harmonic only |
| MCC hypersphere (Crossland as written in MA02 Eq. 5) | MA02 (cites) | yes | yes (min ball of vertices) [INFERRED] | yes | semi-major axis | `sqrt_j2_amplitude("mcc")`, harmonic only |

General caveat [INFERRED]: MCC, LC, MRH and the prismatic hull depend only on the convex hull of the
visited set. On a period containing several loops (sub-cycles), they return the envelope of the
whole period and say nothing about the smaller loops. None of the four papers discusses
sub-cycles or counting; P98, BP05 treat "one period" of "a periodic load"; MA02 and A11 address
fatigue limits (constant-amplitude periodic loads). Using them on multi-loop periods is a
counting decision outside these papers (Q4).

---

## 6. Questions for the maintainer

**QA1. `longest_chord` on polygons: chord or circle?** In the harmonic code, `longest_chord`
serves both methods whose source uses the longest chord / max-minus-min range (FS, LI, LIU2021, ...)
and methods whose source uses the MCC (MWCM docstring: "radius of the smallest circle"). On a
non-centrally-symmetric polygon (Gates triangle) they differ, up to $2/\sqrt3$ (P98 example 3).
Options: (a) split the rule into `longest_chord` and `mcc` before the polygon branch, assigning each
method from its own source (more work; correct); (b) keep one rule and use MCC for all (changes the
FS/LI family on triangles); (c) keep one rule = longest chord (MWCM then departs from its source on
triangles). Recommendation: (a). Every method currently on `longest_chord` would need its source
re-checked for which of the two it means.

**QA2. Mean shear stress on polygons.** P98/BP05 define $\tau_m$ only through the MCC centre; the
longest chord mean is non-unique (P98 Figs 3b, 12b). For methods that read a mean shear (and for the
two load steps written by `prepare_planes`), should the polygon branch place the shear endpoints
around the MCC centre (unique) even when the amplitude is the longest chord? Options: (a) MCC centre
always (unique, P98's definition); (b) midpoint of a longest chord with a deterministic tie rule
(not in any source); (c) raise `LoadingScopeError` when the longest chord is not unique.

**QA3. `rss` methods on polygons (Q2).** A11's MRH is a published general-path quantity that
reduces exactly to `rss` on one harmonic. Options: (a) map `rss` to MRH on polygons, declared as a
repository choice (consistent on harmonics, but MRH is A11's construct, not the source of the
individual `rss` methods); (b) skip `rss` methods on polygons (decided Q2 default) unless a
method's own source defines a general-path rule; (c) offer MRH only as an explicit
`--shear-amplitude-algorithm` option. Note MRH's maximisation is numerical in A11 (10° steps); an
exact polygon algorithm would be a repository addition.

**QA4. MCE for $\sqrt{J_{2,a}}$ (Q3).** MA02 supports MCE = prismatic hull only for ellipsoid-like
hulls and leaves the basis arbitrary; on a polygon the value is basis-dependent. This confirms the
"skip" decision for `--j2-amplitude mce`. If a general version is ever wanted, the source is
Mamiya, Araújo & Castro (2009) IJF 31:1144-1153 (not supplied). Request it?

**QA5. A11 critical-plane rule.** A11's 99 % band + max $\sigma_{n,\max}$ rule is sensitive to the
grid and to the tolerance, and the printed EI values are not reproduced with the stated 99 % band
but with a near-zero band (Section 4.4). Should it be implemented as a separate MWCM variant
(A11's), or only used as evidence for the MRH amplitude (Fig. 9 values)?

**QA6. Reproduction tests to add (proposed).** (i) P98 examples 1-3 (exact, with a strict
`xfail` on the two Table 2 $\tau_l$ signs, reason: contradicts Eq. 20 and Fig. 9b);
(ii) BP05 Tables 1, 3, 4 with $t_i=iT/n$ and the uniform-index periodic spline (tolerance one unit
of the 6th significant figure, stated six-figure accuracy); (iii) MA02 Tables 1-4 through
CROSSLAND + MCE, only if the maintainer accepts the inferred Crossland calibration (not stated in
MA02), with strict `xfail`s on the phase-30/60/120 rows if they stay unexplained. Confirm (iii)?

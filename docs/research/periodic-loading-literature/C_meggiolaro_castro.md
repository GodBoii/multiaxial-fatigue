# Meggiolaro & Castro 2012, Parts I and II: extraction dossier

Sources (read in full, text and page images):

- **[MC-I]** Meggiolaro M.A., Castro J.T.P. (2012) An improved multiaxial rainflow algorithm for
  non-proportional stress or strain histories – Part I: Enclosing surface methods. Int J Fatigue
  42:217-226. doi:10.1016/j.ijfatigue.2011.10.014
- **[MC-II]** Same authors, Part II: The Modified Wang-Brown method. Int J Fatigue 42:194-206.
  doi:10.1016/j.ijfatigue.2011.10.012

Tags: **[STATED p.X Eq.Y]** = in the paper; **[INFERRED]** = my derivation or reading;
**[M&C-on-WB]** = M&C's description of Wang & Brown 1996, not the WB original (handled by
another agent). The ratio symbol in the paper is λ (the text layer renders it as "k").

Scripts (all run with the repo venv, `python -I`):
`C_checks/part1_enclosing.py`,
`C_checks/part2_mwb.py`,
`C_checks/run_sec7_startA.py`,
`C_checks/moi_halfcycles.py`,
`C_checks/collinear_test.py`.
Page renders: `C_checks/img/`.

---

## 1. Space and metric (Part I §2; Part II §5)

### 1.1 Mises quantities [STATED MC-I p.219 Eqs. 1-7]

$$\sigma_{Mises}=\tfrac{3}{\sqrt2}\tau_{Mises}=\tfrac{1}{\sqrt2}\sqrt{(\sigma_x-\sigma_y)^2+(\sigma_y-\sigma_z)^2+(\sigma_x-\sigma_z)^2+6(\tau_{xy}^2+\tau_{yz}^2+\tau_{xz}^2)}\quad(1)$$

The **range** is the Mises function of the component *changes*, not the change of the Mises value
("relative Mises stress" $\sigma_{RMises}$) [STATED p.219 Eq. 2]:

$$\Delta\sigma_{Mises}=\sigma_{RMises}=\tfrac{1}{\sqrt2}\sqrt{(\Delta\sigma_x-\Delta\sigma_y)^2+(\Delta\sigma_x-\Delta\sigma_z)^2+(\Delta\sigma_y-\Delta\sigma_z)^2+6(\Delta\tau_{xy}^2+\Delta\tau_{xz}^2+\Delta\tau_{yz}^2)}\quad(2)$$

Strain analogue with effective Poisson ratio $\bar\nu=(0.5\varepsilon_{pl}+\nu_{el}\varepsilon_{el})/(\varepsilon_{pl}+\varepsilon_{el})$
[STATED p.219 Eqs. 3-4]:
$\Delta\varepsilon_{Mises}=\sqrt{(\Delta\varepsilon_x-\Delta\varepsilon_y)^2+\dots+1.5(\Delta\gamma_{xy}^2+\Delta\gamma_{xz}^2+\Delta\gamma_{yz}^2)}\,/\,[\sqrt2(1+\bar\nu)]$.

Octahedral vs plane shear [STATED p.219 Eq. 6]:
$\tau_a=\tfrac{\sqrt6}{4}\Delta\tau_{Mises}=\tfrac{\sqrt3}{6}\Delta\sigma_{Mises}$,
$\gamma_a=\tfrac{\sqrt3}{6}\Delta\gamma_{Mises}=\tfrac{1+\bar\nu}{\sqrt3}\Delta\varepsilon_{Mises}$.
Linear elastic [STATED Eq. 7]: $\Delta\sigma_{Mises}=E\,\Delta\varepsilon_{Mises}=\tfrac{3}{\sqrt2}\Delta\tau_{Mises}=\tfrac{3E}{2\sqrt2(1+\nu_{el})}\Delta\gamma_{Mises}$.

### 1.2 Reduced 5D deviatoric space (Papadopoulos et al. 1997 transform) [STATED MC-I p.219 Eq. 8; MC-II p.202 Eq. 10]

$$S_1=\sigma_x-\tfrac{\sigma_y}{2}-\tfrac{\sigma_z}{2}=\tfrac32 S_x,\quad S_2=\tfrac{\sigma_y-\sigma_z}{2}\sqrt3,\quad S_3=\tau_{xy}\sqrt3,\ S_4=\tau_{xz}\sqrt3,\ S_5=\tau_{yz}\sqrt3$$

Strain space $E_{5\varepsilon}$ [STATED MC-I Eq. 9; MC-II Eq. 11]:
$e_1=\tfrac{2\varepsilon_x-\varepsilon_y-\varepsilon_z}{2(1+\bar\nu)}$, $e_2=\tfrac{\varepsilon_y-\varepsilon_z}{2(1+\bar\nu)}\sqrt3$,
$e_{3,4,5}=\tfrac{\gamma_{xy,xz,yz}\sqrt3}{2(1+\bar\nu)}$.
"the norms of S′ and e′ are equal to the Mises equivalent stress σMises and strain εMises" [STATED p.219].
Hence the Euclidean distance between two points **is** the relative Mises stress/strain (Eq. 2)
[STATED MC-II p.202: "the distance between two points is already the relative Mises strain (or stress)"].

Consequence for the repository [INFERRED]: in this space a ball of diameter $d$ gives
$\Delta\sigma_{Mises}=d$ and $\tau_a=d/(2\sqrt3)$ (Eq. 10 below), i.e. $\sqrt{J_{2,a}}=R/\sqrt3$
with $R$ the ball radius in $S'$ units. Any implementation in $(\sigma,\tau)$ must use
$(S_1,S_3)=(\sigma_x,\sqrt3\,\tau_{xy})$ for tension-torsion [STATED MC-I p.218 "σx × τxy√3 diagram";
p.218 strain diagram "εx × γxy/√3"]. Note the two different shear scalings: $\sqrt3$ on stress and
$\sqrt3/[2(1+\bar\nu)]$ on engineering shear strain. [INFERRED: the strain factor equals $1/\sqrt3$
only for ν̄ = 0.5, consistent with the p.218 "γ/√3" diagram for plastic-dominated strains; for
ν̄ = 0.4 it is 0.6186, Part II Eq. 16.]

### 1.3 Dimension caveat [STATED]

- Enclosing surfaces in 3D-5D: "this practice can lead to significant errors, since each enclosing
  surface will reflect an effective range calculated on different planes at different points in
  time" (MC-I p.218-219). Recommended: project onto Case A/B candidate planes (Bannantine-Socie),
  so the search is in the 2D diagram $\tau_B\times\tau_{B2}$ or $\gamma_B\times\gamma_{B2}$.
- MOI "should only be applied to 2D histories" (MC-I p.222).
- MWB counting is formulated in $E_5$ or any sub-space (MC-II p.202), but rule 8 (critical
  plane) recommends counting the 2D Case B shear path per plane (MC-II p.203).

---

## 2. Part I: range definitions

General definition [STATED MC-I p.220]: λ = (Mises range of the method) / L, with
**L = longest chord** = "the maximum Euclidean distance in the transformed space between any two
points along the history path".

| Method | Definition | Range | Source |
|---|---|---|---|
| **MB** (Minimum Ball; Dang Van) | smallest circle/sphere/hypersphere enclosing the path in $E_{5\sigma}$/$E_{5\varepsilon}$ or a 2D-4D sub-space; centre = backstress estimate | $\Delta\sigma_{Mises}=d$ (diameter) | [STATED p.220 Eq. 10] |
| **MCE** (Minimum Circumscribed Ellipsoid; Freitas et al. 2000) | ellipsoid enclosing the path "with its longest semi-axis a1 equal to the radius of the minimum ball, and with the smallest possible values for the remaining semi-axes" | $2F$, $F=\sqrt{\sum_{i=1}^{dim}a_i^2}$ | [STATED p.220 Eq. 11] |
| **MVE** (Löwner-John) | minimum-volume (2D: minimum-area) enclosing ellipsoid | $2F$ (F-norm, not volume) | [STATED p.220, p.222] |
| **MFE** (Minimum F-norm Ellipsoid; Gonçalves 2005, Zouain 2006) | enclosing ellipsoid minimising $F$ | $2F$ | [STATED p.220] |
| **MPH** (Maximum Prismatic Hull; Gonçalves 2005, Mamiya 2009) | for every orientation, the smallest enclosing rectangular prism (sides $2a_i$); choose the orientation with the **highest F-norm** | $2F$, $a_i$ = half side | [STATED p.220] |
| **MVPH** | among the minimum prisms, the one with **maximum volume**; range still from its F-norm | $2F$ | [STATED p.220] |
| **MPHLC** (proposed) | 4 steps, see 2.1 | $2F$ | [STATED p.221] |
| **MPHCC** (proposed) | as MPHLC, but all "container chords" are candidate side directions, max F | $2F$ | [STATED p.221] |
| MinPH / MinVPH | min-F / min-volume prism: shown only as a counter-example (λ = 1 for the rectangle) | – | [STATED p.223] |
| **MOI** (proposed, not an enclosure) | path as homogeneous unit-mass wire; mean = perimeter centroid; range from polar moment of inertia | Eq. 15 | [STATED p.221-222] |

Equations [STATED p.220 Eq. 10]:

$$\Delta\sigma_{Mises}=\frac{3\,\Delta\tau_{Mises}}{\sqrt2}=\Delta\tau_{max}\sqrt3=(2\tau_a)\sqrt3=|\Delta S'|=d\equiv L\,\lambda_{MB}$$
$$\Delta\varepsilon_{Mises}=\frac{3\,\Delta\gamma_{Mises}}{2\sqrt2(1+\bar\nu)}=\frac{\Delta\gamma_{max}\sqrt3}{2(1+\bar\nu)}=\frac{(2\gamma_a)\sqrt3}{2(1+\bar\nu)}=|\Delta e'|=d\equiv L\,\lambda_{MB}$$

$$\Delta\sigma_{Mises}\ \text{or}\ \Delta\varepsilon_{Mises}=2\sqrt{\textstyle\sum_{i=1}^{dim}a_i^2}\equiv 2F,\qquad 2\le dim\le5\quad(11)$$

### 2.1 MPHLC algorithm [STATED MC-I p.221, verbatim structure]

1. longest side $2a_1$ along the longest chord L;
2. project the history onto the sub-space orthogonal to all sides already defined ($dim-m$ dims);
3. next side along the longest chord in the projected sub-space; repeat 2 until all sides found;
4. "if multiple solutions for the rectangular prism are found, the one with maximum F-norm is
   chosen" (answer to Papadopoulos's non-uniqueness criticism).

[INFERRED] The extent of the path along a longest-chord direction equals L (a point projecting
beyond an end would create a longer chord), so $a_1=L/2$; the side lengths are the projected
extents (widths), as the code does.

MPHCC [STATED p.221]: "all chords that contain the orthogonal projection of the entire history onto
them (called here 'container chords') are considered as candidate directions"; max F among
solutions. "every longest chord LC is a 'container chord' CC, but not every CC is a LC."
[INFERRED] For a polygon a container chord need not join two vertices: if the supporting
features in a direction are parallel edges (rectangle sides), any parallel chord between them
qualifies; my code adds edge-normal directions for that case.

### 2.2 MOI [STATED MC-I p.221-222 Eqs. 12-16]

$$X_c=\frac1p\oint X\,dp,\quad Y_c=\frac1p\oint Y\,dp,\quad p=\oint dp\quad(12)$$
$$I^O_{XX}=\frac1p\oint Y^2dp,\quad I^O_{YY}=\frac1p\oint X^2dp,\quad I^O_{XY}=-\frac1p\oint XY\,dp\quad(13)$$
$$I_{XX}=I^O_{XX}-Y_c^2,\quad I_{YY}=I^O_{YY}-X_c^2,\quad I_{XY}=I^O_{XY}+X_cY_c\quad(14)$$
$$\frac{\Delta\sigma_{Mises}}{2}\ \text{or}\ \frac{\Delta\varepsilon_{Mises}}{2}=\sqrt{3I_{ZZ}}=\sqrt{3(I_{XX}+I_{YY})}\quad(15)$$

Polygon form, side i of length $\Delta p_i$, midpoint $(X_{ci},Y_{ci})$, angle $\psi_i$ [STATED p.222 Eq. 16]:
$$p=\sum\Delta p_i,\ X_c=\tfrac1p\sum X_{ci}\Delta p_i,\ Y_c=\tfrac1p\sum Y_{ci}\Delta p_i$$
$$I^O_{XX}=\tfrac1p\sum\Big(\tfrac{\Delta p_i^2}{12}\sin^2\psi_i+Y_{ci}^2\Big)\Delta p_i,\quad I^O_{YY}=\tfrac1p\sum\Big(\tfrac{\Delta p_i^2}{12}\cos^2\psi_i+X_{ci}^2\Big)\Delta p_i,\quad I^O_{XY}=-\tfrac1p\sum\Big(\tfrac{\Delta p_i^2}{12}\sin\psi_i\cos\psi_i+X_{ci}Y_{ci}\Big)\Delta p_i$$

Calibration of √3 [STATED p.222]: a proportional segment of length L, "perimeter 2L and unit
mass", must give range L (wire MOI $mL^2/12$). Mean component = perimeter centroid [STATED p.221].
Orientation-invariant since $I_{XX}+I_{YY}$ is invariant [STATED p.222].
[INFERRED] $I_{XY}$ is computed but unused by Eq. 15.

### 2.3 Authors' pros/cons and counterexamples (exact geometry)

- MB: only method with a physical (shakedown) basis [STATED p.221]; but "the same Mises ranges for a
  NP 90° out-of-phase circular path and a proportional path defined by a diameter" (λ_MB = 1 for both)
  [STATED p.220]. 2D bounds $1\le\lambda_{MB}\le 2/\sqrt3$, equilateral triangle the maximum [STATED p.220].
- MCE: very elongated (almost proportional) rectangle → circle → λ = √2 instead of ≈1; same for
  almost-proportional triangle [STATED p.220, p.224].
- MVE: "tends to find ellipses with lower aspect ratios than expected" (p.220) and elsewhere "overly
  elongated ellipses" with λ_MVE > 2 in extreme nearly proportional cases (p.224). [Internal tension, see §5.]
- MFE: "the only recommended ellipsoid hull" (conclusion 2, p.225); numerically intensive (Zouain).
- MPH/MVPH: MPH search in 5D needs 10 orientation angles (15° steps) [STATED p.223]; MVPH can
  underestimate λ by up to 10% for nearly proportional paths [STATED p.224].
- MPHLC/MPHCC: deterministic, "several orders of magnitude faster" in high dim [STATED p.223].
- **All enclosures**: depend only on the convex hull: square ABCD vs hourglass ABDC or ADBC give the
  same enclosure [STATED p.221]. Cross/star paths (Fig. 7 Cases 1-4) get λ_MPH = √2 like a circle
  [STATED p.225].
- **Single-cycle requirement**: "each portion of the considered path should not involve more than 1
  cycle ... a multiaxial rainflow algorithm should be applied ... and then an enclosing surface
  method should be applied for the path of each rainflow-counted reversal" [STATED p.221].
- Bounds [STATED p.223-224]: $1\le\lambda_{MPHLC}\le\lambda_{MPHCC}\le\lambda_{MPH}\le\sqrt{dim}$,
  $1\le\lambda_{MVPH}\le\lambda_{MPH}\le\sqrt{dim}$; $\lambda_{MFE}\ge\lambda_{MPH}$, median
  λ_MPH/λ_MFE = 0.93 (COV 4.3%) from 3×10⁶ 2D Monte Carlo paths (Table 1, p.224).

### 2.4 Polygon applicability [INFERRED unless marked]

| Method | Exact from vertices only? | Needs segments/order? | Notes |
|---|---|---|---|
| L (longest chord) | yes (max of distance is at vertices) | no | exact |
| MB | yes; convex hull = hull of vertices ([STATED p.221/p.223] "convex hull ... same enclosing surface") | no | Welzl exact in 5D |
| MCE | yes (convex) | no | centre/orientation of the ellipse not fully specified (Q-C7) |
| MVE | yes | no | Khachiyan iteration, exact to tolerance |
| MFE | yes | no | non-convex-in-orientation optimisation; multi-start |
| MPH, MVPH | yes | no | orientation search; 2D 1-parameter, 5D 10-parameter |
| MPHLC | yes (longest chords are vertex pairs; projections of vertices) | no | tie rule step 4 stated |
| MPHCC | not only vertex pairs: edge-parallel chords can be container chords | needs hull edges | definition of candidate set needs a rule (Q-C6) |
| MOI | **no**: path-dependent (hourglass ≠ square; repeated segments weigh twice) | **yes**, ordered segments; 2D only | traversal multiplicity matters |
| MWB count | needs ordered vertices | yes | any dimension of $E_5$ |

All methods are well defined for a closed polygon. For a **convex single loop** the enclosures are
those of the polygon; for non-convex/multi-loop polygons the enclosures still exist but the authors
say the path must first be rainflow-counted (p.221).

---

## 3. Part II: Wang-Brown and Modified Wang-Brown

### 3.1 Wang-Brown as described by M&C [M&C-on-WB, MC-II p.198-199]

Relative Mises strain w.r.t. the initial point i of the current count [STATED Eq. 2, j > i].
Three rules [STATED p.198-199]:
1. first count starts at the point with the largest $\varepsilon_{Mises}$ of the history;
2. each count starts sequentially at each peak or valley **of a strain component**; $\varepsilon_{RMises}$
   of the subsequent history computed w.r.t. the initial point;
3. a count ends on reaching (a) the largest $\varepsilon_{RMises}$ w.r.t. the initial point, or
   (b) "any path used in a previous count".
Ranges: "any stress or strain range must be computed considering the maximum and minimum values
along the entire path between two reversions" [STATED p.199]; along rainflow arcs (not real path)
the component extremes are taken at real points only (p.199, E-A discussion).

### 3.2 MWB rules [STATED MC-II p.202-203, rules 1-8]

1. Among the $n(n-1)/2$ point pairs, find the one(s) forming the longest chord in the 5D (or
   sub-space) and choose among them the point with greatest distance from the origin = $P_1$;
   relabel the rest $P_2..P_n$ in original order.
2. Counts start sequentially at $P_1,\dots,P_n$ (every point, not only reversals; non-reversals must
   not be filtered, p.198).
3. A count ends at (a) the point $P_j$ ($j>i$) farthest from $P_i$, or (b) "any finite segment (not
   just a point or a finite number of points) from a previous count".
4. "the count is defined by the traveled path portions closest to the straight segment $P_i$–$P_j$
   in an Euclidean sense (to avoid long 'detours')".
5. Every full cycle ("two half-cycles with identical extreme points"): MOI (or an enclosing method)
   gives the equivalent range and mean or maximum from the full cycle; then damage.
6. After counting, repeat 5 for half-cycles that did not close.
7. Damage accumulation, e.g. Miner.
8. Critical plane: repeat 1-7 per candidate plane, choose max accumulated damage; only Case B planes
   need the multiaxial count (Case A: uniaxial count, Langlais et al.).

Justification for rule 1 [STATED p.202]: WB's rule 1 fails if $P_1$ is not on the longest chord;
the largest relative Mises can be underestimated by up to $1-\sqrt2/2=29.3\%$ (no proof or path given).

### 3.3 Computational algorithm [STATED MC-II p.203-204, Eqs. 12-15, Fig. 15]

State: $\alpha_i$ per segment $P_iP_{i+1}$ ($P_{n+1}\equiv P_1$, periodic), initialised $-1$ ("not
counted"); $\alpha_i\in[0,1]$ means portion $P'_iP_{i+1}$ already counted, $P'_i=P_i+\alpha_i(P_{i+1}-P_i)$,
$\alpha_i=|P'_i-P_i|/|P_{i+1}-P_i|$ (Eq. 12). $\alpha_i=0$: whole segment counted.
Any $\alpha=1.0$ is reset to $-1$ (a single point must not stop a count, rule 3b).

For $i=1..n$:

1. If $\alpha_i\ge0$: count stops at $P_i+\alpha_i(P_{i+1}-P_i)$; set $\alpha_i=0$; next i.
2. Else $\alpha_i=0$ (whole segment $P_iP_{i+1}$ counted); $j=k=i$.
3. $j\leftarrow j+1$. If $j>n$: count stops at $P_{k+1}$ (the farthest point). Next i.
4. If $|P_{j+1}-P_i|\ge|P_{k+1}-P_i|$ (**≥**, ties continue the count, cf. p.205): compute the
   intersection $P'_j$ on $P_jP_{j+1}$ at distance $p=|P_{k+1}-P_i|$ from $P_i$ by Stewart's theorem
   on triangle $P_i P_j P_{j+1}$ (Eq. 13):
   $$b^2(1-\alpha)a+c^2\alpha a-p^2a=\alpha a(1-\alpha)a\cdot a$$
   $$a^2\alpha^2+(c^2-b^2-a^2)\alpha+(b^2-p^2)=0\quad(14)$$
   $$\alpha=\frac{(a^2+b^2-c^2)\pm\sqrt{(a^2+b^2-c^2)^2-4a^2(b^2-p^2)}}{2a^2}\quad(15)$$
   $a=|P_{j+1}-P_j|$, $b=|P_j-P_i|$, $c=|P_{j+1}-P_i|$, $p=|P_{k+1}-P_i|$; take the **smallest root
   in [0,1]**.
   - Segment previously counted ($\alpha_j=\alpha_j^*\ge0$): (i) $\alpha<\alpha_j^*$: portion
     $[\alpha,\alpha_j^*]$ counted, count **stops at $\alpha_j^*$**, store $\alpha_j=\alpha$;
     (ii) $\alpha\ge\alpha_j^*$: intersection invalid, count stops at $P_{k+1}$ (text p.203 writes
     "$P_{i+1}$" for the first step and "$P_{j+1}$" in the general step, i.e. the current farthest point).
   - Not counted before: store $\alpha_j=\alpha$ (reset to −1 if =1.0), segment $P'_jP_{j+1}$ counted;
     $k\leftarrow j$; go to 3.
   - Otherwise (condition false): go to 3 (the sub-loop $P_{k+1}\dots P_j$ is left for later counts).
5. At the end all $\alpha_i=0$ [STATED p.204].

Linearity: "the stresses and strains at a point $P'_i$ ... can be linearly calculated from αi" [STATED
p.203]; curved paths must be refined into polygons [STATED p.203]. The jump from $P_{k+1}$ to $P'_j$
is not a traversed path (in WB it is an arc of constant relative Mises, p.199-200) [INFERRED from
Fig. 17 and §4].

Ordering for damage: half-cycles ordered by their last point, like the sequential rainflow [STATED p.205].

---

## 4. Numerical examples and reproduction status

### 4.1 MC-I closed forms and Fig. 5 [`part1_enclosing.py`]

| Path | Quantity | Paper | Computed | Status |
|---|---|---|---|---|
| equilateral triangle, side L | λ_MB | 2/√3 = 1.155 (p.220) | 1.1547 | match |
| | λ_MCE = λ_MVE = λ_MFE | 2√2/√3 = 1.633 (p.220) | 1.6330 (all three) | match |
| | λ_MPH | 0.5+√3/2 = 1.366 (p.224) | 1.3660 | match |
| | λ_MPHLC, λ_MOI | not stated | 1.3229, 1.4142 | – |
| square / circle | λ_MFE, λ_MPH | √2 (p.224) | 1.4142 | match |
| | λ_MB | 1 | 1.0000 | match |
| proportional segment | λ_MOI | 1 (p.222) | 1.0000 (open or back-and-forth) | match |
| cross (Fig. 7 Cases 1-4, whole block) | λ_MOI | 1 (p.224) | 1.0000 | match |
| | λ_MPH | √2 (p.225) | 1.4142 | match |
| **Fig. 5 rectangle** (aspect not stated) | MB 1.0, MCE 1.414, MVE 1.413, MFE 1.295, MPH=MVPH 1.295, MPHLC=MPHCC 1.207, MOI 1.295 | p.222-223 | with B/A = 0.390 (inferred from λ_MPH): MB 1.0000, MCE 1.4142, MVE 1.4142, MFE 1.2950, MPH=MVPH 1.2950, MPHLC=MPHCC 1.2076, MOI 1.2950 | match (all to 3 d.p.; MVE see below) |

Closed forms derived and verified numerically [INFERRED] for a rectangle with half-sides A ≥ B:
λ_MFE = λ_MPH = λ_MVPH = λ_MOI = (A+B)/√(A²+B²); λ_MPHLC = √(1+4A²B²/(A²+B²)²);
λ_MVE = λ_MCE = √2 for **every** rectangle (minimum-area ellipse has semi-axes √2A, √2B). The paper's
1.413 for MVE is a numerical rounding of √2 = 1.4142.
These identities also explain Table 2: Cases 10, 11, 12 (square, rectangle, rotated square) have
MOI life = MPH life (329, 1073, 689), as the closed form requires.

Not reproducible: Table 1 (Monte Carlo statistics, random draws not given); Table 2 lives (Itoh/Kida
1997 strain amplitudes of Fig. 7 not given in the paper; Eq. 17 constants are given:
ε = σ/E + (σ/1754)^{1/0.276}; (σmaxΔε/2)max = 757²/E (2N)^{2b} + 30.5 (2N)^{b+c}, E = 197 000 MPa,
b = −0.0886, c = −0.303 [STATED p.224 Eq. 17]).

### 4.2 MC-II §2 biaxial proportional example [`part2_mwb.py`] (p.196-197)

$(\sigma_x,\sigma_y)=\{(0,0),(300,-300),(-100,-360),(400,120),(0,0)\}$ MPa, E = 200 GPa, ν = 1/3,
100 blocks of 2 cycles.

| Quantity | Paper | Computed |
|---|---|---|
| εx ×10³ (Eq. 1) | {0, 2, 0.1, 1.8, 0} | identical |
| εy ×10³ | {0, −2, −1.63, −0.067, 0} | {0, −2, −1.6333, −0.0667, 0} |
| σx at D′ | 258 MPa | 257.89 |
| SWT σmaxΔε/2 forward x: AB, BCC′E / DC′, CD | 0.3 / 0.34 | 0.300 / 0.340 |
| reverse x: EDD′B, DC, CD′, BA | 0.4, 0.34, 0.22, 0.3 | 0.400, 0.340, 0.219, 0.300 |
| y: BCDE; stress rainflow CD, DEABC | 0.12; 0.094 | 0.120; 0.0940 |

Status: match. (Uniaxial counting; the conclusion "forward and reverse counts can differ" is an
argument, not an algorithm.)

### 4.3 MC-II §4 [M&C-on-WB] tension-torsion example (p.199-200)

Block $(\varepsilon_x,\gamma_{xy})=\{(2,1)\to(-1,2)\to(2,-2)\to(-2,-2)\to(2,2)\to(-2,0)\}\%$ = C, D, E,
F, A, B; ν_el = 0.3, ε_el ≅ ε_pl ⇒ ν̄ = 0.4; Eq. 3: $\varepsilon_{Mises}=\sqrt{\varepsilon^2+3[\gamma/(2+2\bar\nu)]^2}$.

| Quantity | Paper | Computed |
|---|---|---|
| ε_RMises(B\|A); α; B′ | 4.19%; 0.844; (−1.378, −2) | 4.1870; 0.8444; (−1.3776, −2) |
| ε_RMises(C\|B); α; C′ | 4.05%; 0.961; (1.883, −1.844) | 4.0475; 0.9611; (1.8834, −1.8445) |
| ε_RMises(D\|C); α; D′ | 3.06%; 0.609; (−0.437, −2) | 3.0631; 0.6092; (−0.4370, −2) |
| ranges (Δε, Δγ): A-B-B′-F (4,4); B-C-C′-E-A (4,4); C-D-D′-B′ (3.378,4); D-C′ (2.883,3.844); E-D′ (2.437,0); F-A (4,4) | p.199-200 | Δε checks 3.378, 2.883, 2.437; Δγ 3.845 | match (3rd d.p. rounding on 3.844) |

### 4.4 MC-II §7 MWB example (p.204-205) [`run_sec7_startA.py`]

Projection Eq. 16: $(e_1,e_3)=(\varepsilon_x,\ 0.6186\,\gamma_{xy})$; computed factor √3/2.8 = 0.618590.

| Quantity | Paper | Computed (start at A) |
|---|---|---|
| longest chord F–A; norms | 4.7035%; 2.3517% | 4.7035; 2.3517 |
| count P1: a, b, c, p; α5 roots | 4.0, 2.4744, 4.7035, 4.1870; ±0.8444 | identical; [−0.8444, 0.8444] |
| P′5 | (−1.3776, −1.2372) | (−1.3776, −1.2372) |
| count P2: a, b, c, p; α4 roots | 3.8888, 1.5908, 4.1870, 4.0475; 0.9611, −0.9530 | identical; [−0.9530, 0.9611] |
| P′4 | (1.8834, −1.1410) | (1.8834, −1.1410) |
| count P2 reaches P7 ≡ P1 by tie ≥; α6 = 1.0 → reset −1 | p.205 | α6 = 1.0000 → −1 |
| count P3: a, b, c, p; α5 | 4.0, 1.8558, 4.4095, 3.0631; ±0.6092; 0.6092 < 0.8444 → stop at P′5 | identical |
| P″5 | (−0.4370, −1.2372) | (−0.4370, −1.2372) |
| counts | P1–P2–P′5–P6; P2–P3–P′4–P5–P′6; P3–P4–P″5–P′5; P4–P′4; P5–P″5; P6–P1; full cycle P1–P2–P′5–P6–P7 | identical; final α all 0 |

Status: **full match**, implementing the flowchart literally. Same half-cycles as §4 WB [STATED p.205].
Robustness [INFERRED]: inserting a collinear vertex anywhere (t = 0.25, 0.5 on each of the 6 segments)
leaves the set of non-zero counts unchanged (`collinear_test.py`).

### 4.5 MC-II Fig. 12 triangle (p.202)

Vertices (e1, e3) = (0.8, 0), (0, 0.6), (0, −0.5) %. Paper: WB start at (0.8, 0) (largest norm)
→ "two half-cycles with ε_RMises = 1.0%"; MWB start at (0, 0.6) → "both half-cycles 1.1%".

Computed with the MWB machinery: MWB start (0, 0.6) gives two half-cycles of 1.1 (+ one zero-length
count) in **both** traversal directions — match. Starting at (0.8, 0) with MWB rules 2-3 gives
{1.0, 1.0} only for the order (0.8,0)→(0,−0.5)→(0,0.6), and {1.0, 1.1, 0.943} for the opposite
order. The figure's direction is [INFERRED] the first one; WB's own rules 2-3 (reversal points only,
"any path" stop) are not identical to MWB's, so this is a consistency check, not a WB reproduction.
29.3% bound: no path given, not reproduced.

---

## 5. Internal inconsistencies / suspected misprints (with evidence)

1. **MCE 2D bound** [MC-I p.220]: "any 2D path results in 1.0 ≤ λ_MCE ≤ √2, with the maximum ...
   for circular and square paths" and "in general ... 1.0 ≤ λ_MCE ≤ √dim"; the same page states the
   equilateral triangle gives λ_MCE = 1.633 and "1.0 ≤ λMCE ≤ 1.633". Computed triangle: 1.6330. The
   √2 / √dim bound is wrong; 2√2/√3 is the 2D one.
2. **MVE**: p.220 says MVE "solves the issue with rectangular paths" (the elongated-rectangle MCE
   failure). Closed form: MVE gives λ = √2 for every rectangle, however elongated (confirmed
   numerically, and Fig. 5 itself reports 1.413). The claim is false for rectangles; p.224 then says
   the opposite (MVE overestimates nearly proportional paths).
3. Abstract says "15 different multiaxial histories"; text (p.217) and Table 2 have 13 (Cases 0-12).
4. MPHLC 1.207 vs computed 1.2076 at B/A = 0.390: rounding/truncation or B/A ≈ 0.389 (gives
   MPHLC 1.2070, MPH 1.2946); within the 3-digit precision of the figure. Not a misprint.
5. MC-II p.203 stopping point in case (ii) written "Pi+1" (first step) / "Pj+1" (general step);
   with Fig. 15 this is the current farthest point $P_{k+1}$ [INFERRED reconciliation].

---

## 6. Observations relevant to multifat [INFERRED]

- MOI of a circle: λ_MOI = √3 = 1.732 (wire radius R: Izz = R², range 2√3R, L = 2R), versus
  MB 1, MCE/MFE/MPH √2. An MOI route would change the 90° out-of-phase sinusoid amplitude by
  √3 relative to the MCC/MB route already in the repository. Not stated by M&C.
- Equilateral triangle (Gates "Tri"-like geometry in deviatoric space): MB 1.155, MPH 1.366,
  MOI 1.414, MFE 1.633: method choice spreads the range by 41% (the paper itself proposes it as a
  discriminant experiment, p.224).
- MOI of a counted half-cycle depends on how the rainflow jumps are treated (see Q-C2):
  `moi_halfcycles.py` gives for the §7 counts (e-space %, chord / open polyline incl. jumps /
  closed / traversed pieces only): A-B-E′-F 4.70 / 5.05 / 5.00 / 4.88; B-C-D′-E-A 4.19 / 4.79 / 4.98 /
  4.28; C-D-E″-E′ 3.85 / 4.31 / 4.33 / 4.67; full cycle 5.00 / 5.00 / 4.85. Up to ~15% spread.
- MWB with the tie alternative (P1 = F instead of A, both at distance 2.3517): the count from B ends
  at E (B–C–D′–E) instead of A (B–C–D′–E–A), because |E−B| = |A−B| = 4.1870. Ranges equal, path
  content differs → MOI differs. Rule 1 needs a tie rule.
- The design-note claim that MB of the polygon = MB of its vertices agrees with M&C (enclosures
  depend only on the convex hull, p.221, p.223).

---

## 7. Questions for the maintainer

- **Q-C1 Space/metric.** Count and measure in $E_{5\sigma}$ (stress, elastic, our HCF criteria) or
  $E_{5\varepsilon}$ (needs ν̄; ν̄ = ν_el for elastic)? Options: (a) stress space for stress
  criteria, strain space only for strain criteria (FS, SWT, BM); (b) one space for all. Consequence:
  in elastic proportional-to-E cases the counts coincide only if ν̄ = ν_el; otherwise the event
  extremes can differ.
- **Q-C2 Path of a counted half-cycle for MOI.** M&C apply MOI to "P2–P3–P′4–P5–P′6" but never say
  whether the jumps P3→P′4, P5→P′6 (not traversed; arcs in WB) carry mass, nor whether an open
  half-cycle is closed. Options: (a) open polyline including jumps as straight chords; (b) closed
  polygon; (c) only traversed pieces; (d) skip MOI and use an enclosure (MB/MPH), which depends only
  on the hull of the extreme points. Consequence: up to ~15% on the range in the paper's own example.
- **Q-C3 Rule 1 ties.** Several points tie for "longest chord, greatest norm" (the paper's own
  example). Options: first in original order; latest; both and keep max damage. Consequence: different
  half-cycle paths (shown above).
- **Q-C4 Rule 4** ("traveled path portions closest to the straight segment") is not
  operationalised in Sec. 6 or Fig. 15. Options: (a) follow the flowchart only (reproduces §7);
  (b) define a rule. Recommendation: (a), documented as a repository choice.
- **Q-C5 Periodic weighting.** For a periodic polygon, MWB counts one block with $P_{n+1}=P_1$; full
  cycles = paired half-cycles; leftover half-cycles (§7: four of them) — count each as 0.5 cycle per
  period? M&C (rule 6) only say "calculate the damage contribution of the half-cycles that did not
  close". Consequence: factor 2 on their damage.
- **Q-C6 MPHCC candidate set** for polygons (vertex-pair chords only, or also edge-parallel chords)?
- **Q-C7 MCE** centre/orientation not specified by M&C (only "a1 = MB radius, smallest remaining
  semi-axes"); original Freitas 2000 needed before implementing. Given decision Q3 (skip MCE on
  polygons), recommend not implementing.
- **Q-C8 Equivalent amplitude of a counted event for each criterion.** M&C give Mises ranges (λ·L);
  repository criteria use plane shear amplitudes (MCC or longest chord) and $\sqrt{J_{2,a}}$ (MCC).
  Which rule per counted event: keep each criterion's own rule (MCC/longest chord) on the counted
  sub-path, or adopt MOI? MOI departs from every criterion's source definition and changes the
  circle case by √3/√2 vs MCE, √3 vs MB.
- **Q-C9 Dimension.** M&C restrict enclosures and MOI to 2D (Case B plane), counting per candidate
  plane (rule 8). Do we count the 5D deviatoric path for invariant criteria (a use M&C warn against
  for ranges) or only per plane?
- **Q-C10 Floating ties** in "≥" (rule continuing on equal distance, essential in §7) and α = 1.0
  resets need a tolerance; propose relative 1e-12 of the path scale, documented.

# Dossier G: Susmel 2010 (MVM algorithm), Wang & Susmel 2016 (FIS 37), Bannantine & Socie 1992

Extracted 18 December 2026 from the original PDFs (library copies, not in the repository).
`[STATED p.X Eq.Y]` = read in the paper (journal page numbers); `[INFERRED]` = our reasoning or
computation. Scripts and outputs: `G_checks/` next to this file (run with the repository venv,
`/home/user/multiaxial-fatigue/.venv/bin/python <script>` from `G_checks/`):

- `susmel2010_checks.py` (+ `.out`): Eq. 13 against Eq. 11, Appendix A derivatives, the Eq. 15
  misprint, single-harmonic equivalence of MVM with the repository `mcc`/`longest_chord` rule and of
  Eq. 21 with `rss` (uses `multifat.models.utils.shear_amplitude`).
- `polygon_variance.py` (+ `.out`): closed-form variance/covariance of a piecewise-linear periodic
  path with vertex times; MVM against chord/MCC on triangle and triangular-wave paths; timing
  dependence.
- `tables_wang2016_bs1992.py` (+ `.out`): arithmetic of Wang & Susmel Table 2 and Bannantine &
  Socie Tables 2–3.

Repository baselines read for the comparison (harmonic loading only):
`cp_methods/mwcm.py` (Susmel–Lazzarin 2002, HCF, $\rho=\sigma_{n,\max}/\tau_a$, `np_shear_rule = "mcc"`,
plane of max $\tau_a$, ties to larger damage); `cp_methods/mmccm.py` (Wang & Susmel 2016 IJF 83,
CA Eqs 1–8, `longest_chord`, ties to larger damage = largest ρ, native life); `cp_methods/fs.py`
(Fatemi–Socie 1988 Eq. 8, DP $=\Delta\gamma/2\,(1+k\,\sigma_{n}^{\max}/\sigma_y)$, `longest_chord`,
$\sigma_{\max}$ clipped at 0, monotonic $S_y$, master curve); `cp_methods/swt.py` (SWT 1970,
DP $=\sigma_{\max}\Delta\varepsilon/2$ per plane, metric = max normal-strain range, `_ext` = max DP,
$\sigma_{\max}$ clipped at 0, master curve).

---

## Part 1. Susmel L. (2010), IJF 32:1875–1883, doi:10.1016/j.ijfatigue.2010.05.004

"A simple and efficient numerical algorithm to determine the orientation of the critical plane in
multiaxial fatigue problems" (Technical note).

### 1.1 What it is, and which repository criterion it touches

- A **plane-finding algorithm only** (Maximum Variance Method, MVM). It defines no damage
  parameter, no ratio ρ, no life law and no counting procedure of its own [STATED p.1881: after the
  plane is found, "the amplitude and mean value ... can then be calculated by directly using one of
  the classical definitions", or by Eq. 20].
- It is the algorithm cited by Susmel & Tovo 2011 (dossier E) for MWCM under VA loading, and by
  Wang & Susmel 2016 for FS and MMCCM (Part 2). It therefore touches **MWCM** and **MMCCM** (and
  FS via Wang & Susmel).
- The author himself limits the scope: "More work needs to be done in this area to safely use the
  MVM in conjunction with the available critical plane based criteria to address those situations
  involving three-dimensional variable amplitude load histories" [STATED p.1882, Conclusion 3].
  No numerical example, table or experiment is given [STATED p.1881–1882: "we decided not to show
  ... any explicit comparisons"].

### 1.2 Definitions and equations [STATED p.1878–1879]

Variance and covariance over the history $[0,T]$ (Eqs 2–4):
$$
\mathrm{Var}[\sigma_i(t)]=\frac1T\int_0^T[\sigma_i(t)-\sigma_{i,m}]^2dt,\qquad
\mathrm{CoVar}[\sigma_i,\sigma_j]=\frac1T\int_0^T[\sigma_i(t)-\sigma_{i,m}][\sigma_j(t)-\sigma_{j,m}]dt .
$$
Plane and direction (Eqs 6–7), with $\theta$ the angle of $\mathbf n$ from $z$, $\varphi$ the
azimuth of its projection, $\alpha$ the angle of $\mathbf q$ from axis $a$ in the plane:
$$
\mathbf n=\begin{bmatrix}\sin\theta\cos\varphi\\ \sin\theta\sin\varphi\\ \cos\theta\end{bmatrix},\;
\mathbf a=\begin{bmatrix}\sin\varphi\\ -\cos\varphi\\ 0\end{bmatrix},\;
\mathbf b=\begin{bmatrix}\cos\theta\cos\varphi\\ \cos\theta\sin\varphi\\ -\sin\theta\end{bmatrix},\;
\mathbf q=\cos\alpha\,\mathbf a+\sin\alpha\,\mathbf b .
$$
Resolved shear (Eqs 9–12): $\tau_q(t)=\mathbf q^T[\sigma(t)]\mathbf n=\mathbf d\cdot\mathbf s(t)$ with
$\mathbf s=[\sigma_x,\sigma_y,\sigma_z,\sigma_{xy},\sigma_{xz},\sigma_{yz}]$ (tensor shear components) and
$\mathbf d=[n_xq_x,\;n_yq_y,\;n_zq_z,\;n_xq_y+n_yq_x,\;n_xq_z+n_zq_x,\;n_yq_z+n_zq_y]$, written in angles
in Eq. 13. Variance (Eqs 14–18):
$$
\mathrm{Var}[\tau_q(t)]=\sum_i\sum_j d_i d_j\,\mathrm{Cov}[s_i,s_j]=\mathbf d^T[C]\,\mathbf d ,
$$
$[C]$ the 6×6 variance–covariance matrix of $\mathbf s(t)$ (Eq. 15).

Critical plane: the plane containing the direction $\mathbf q$ of maximum
$\mathrm{Var}[\tau_q]$, over $(\varphi,\theta,\alpha)$ [STATED p.1878 Sec. 3 and p.1879].
Amplitude options on that plane [STATED p.1881]:
$$
\tau_a=\sqrt{2\,\mathrm{Var}[\tau_q(t)]_{\max}}\quad(\text{Eq. 20}),\qquad\text{or a "classical definition" on the MV plane.}
$$
Ellipse variant, recommended by the author only for fatigue limits, not for finite life or VA
[STATED p.1882]:
$$
\tau_a=\sqrt{2\,\big|\mathrm{Var}[\tau_q](\varphi,\theta,\alpha)+\mathrm{Var}[\tau_q](\varphi,\theta,\alpha+90^\circ)\big|_{\max}}\quad(\text{Eq. 21}).
$$
Counting: only a remark that, since $\tau_q$ is a scalar, "classical cycle counting methods (like,
for instance, the Rain-Flow Method) could successfully be used as they stand" [STATED p.1882]. No
mean-stress or normal-stress quantity is defined.

### 1.3 Search algorithm (Fig. 4, p.1880; p.1881) [STATED]

1. Build $[C]$ once from the history (cost independent of history length afterwards).
2. Module 1: grid $\varphi,\theta,\alpha = 0\ldots180^\circ$ in steps $\gamma$; for each $(\varphi,\theta)$
   the $\alpha$ points that raise the running maximum are recorded ($\mathrm{Var}_{\max}$ reset to 0
   at each new $(\varphi,\theta)$).
3. Module 2: gradient ascent from every recorded point,
   $[\varphi,\theta,\alpha]_{n+1}=[\varphi,\theta,\alpha]_n+\kappa\,\nabla\mathrm{Var}[\tau_q]$ (Eq. 19),
   with the analytical derivatives of Appendix A (Eqs A.1–A.8), until
   $|\nabla\mathrm{Var}|<\mathrm{ConVal}$.
4. Sort all local maxima; list the global maxima.
   Constants: $\gamma<\pi/12$, $\kappa<10^{-6}\,\mathrm{MPa^{-1}}$, $\mathrm{ConVal}<10^{-4}$ MPa [STATED p.1881].
5. Ties: "there always exist at least two material planes experiencing the maximum variance"
   [STATED p.1881]. **No tie rule is given in this paper.** [INFERRED: the pair is structural:
   $\mathbf q^T\sigma\mathbf n=\mathbf n^T\sigma\mathbf q$, so plane $\mathbf n$ along $\mathbf q$ and plane
   $\mathbf q$ along $\mathbf n$ always tie; they differ in normal stress. Susmel & Tovo 2011 p.1060
   adds the largest-$\bar\rho_{eff}$ rule, dossier E.]

### 1.4 Checks and inconsistencies (`susmel2010_checks.out`)

| Check | Result |
|---|---|
| Eq. 13 (as printed) against Eq. 11 with Eqs 6–7, 2000 random angles | max diff 3.3e-16; $\mathbf d\cdot\mathbf s=\mathbf q^T\sigma\mathbf n$ to 1.1e-15 |
| Appendix A derivatives (as printed, read from the page images) against finite differences | max diff 3.0e-10: all 17 non-zero derivatives correct |
| Eq. 15 / A.2 / A.4 / the three ∂M matrices: entry (6,5) printed $C_{xy,yz}$, should be $C_{xz,yz}$ (matrix printed non-symmetric) | **misprint** [INFERRED from Eq. 14 symmetry]. With the printed matrix $\mathbf d^TC\mathbf d$ uses $(C_{xz,yz}+C_{xy,yz})/2$; on one random harmonic $\sqrt{2\mathrm{Var}_{\max}}$ 326.94 vs 326.65 |
| p.1878: "when the considered signal is sinusoidal, its variance is equal to its amplitude" | slip: Var = amplitude²/2 (Eq. 20 is consistent with the latter) |
| p.1881: "similar to ... the Longest Projection Method (Fig. 2b)" | should be Fig. 2c–d (minor) |
| Units: κ in MPa⁻¹ and ConVal in MPa | the gradient of a variance is in MPa², so κ should be MPa⁻² and ConVal MPa² (minor) |

### 1.5 Single harmonic: MVM against the repository `mcc` / `longest_chord` rule

[INFERRED, proved then checked] On a plane whose shear path is the ellipse
$\boldsymbol\tau(t)=\mathbf m+\mathbf u\sin\omega t+\mathbf v\cos\omega t$ with semi-axes $a\ge b$, the
resolved shear along a direction at angle $\psi$ from the major axis has
$\mathrm{Var}=\tfrac12(a^2\cos^2\psi+b^2\sin^2\psi)$, so $\max_\psi\sqrt{2\mathrm{Var}}=a$ = half the
longest chord = MCC radius, and the time mean equals the ellipse centre. Hence
$\max_{\mathbf n,\mathbf q}\sqrt{2\mathrm{Var}}=\max_{\mathbf n}a(\mathbf n)$: **same amplitude and same plane
set (including the conjugate tie) as the repository's `mcc`/`longest_chord` plane of maximum
$\tau_a$.** Numerically, 25 random 3D harmonic tensors: relative difference 3.7e-16, plane (or its
conjugate) identical to 0.000°. This agrees with the author's statement that for sinusoidal
biaxial histories MVM "locates the same critical planes" [STATED p.1881].

Also [INFERRED, checked]: Eq. 21 equals the repository `rss` rule on one harmonic
($\mathrm{Var}_\alpha+\mathrm{Var}_{\alpha+90^\circ}=(a^2+b^2)/2$ for any α), max relative difference
2.6e-16. So Eq. 21 is a variance-based generalisation of `rss`, which the author recommends only
for fatigue limits [STATED p.1882].

### 1.6 Polygonal periodic path: vertices only or time needed?

- **Time is needed.** Var and Cov are time averages (Eqs 2–4). Same vertices with different
  vertex times give different planes and amplitudes (below).
- [INFERRED] With vertex times $t_k$ and linear interpolation in time on each segment
  ($h_k=t_{k+1}-t_k$, $T=\sum h_k$, closed path), the integrals are exact per segment:
  $$
  \int_{t_k}^{t_{k+1}}x\,dt=\frac{h_k}{2}(x_k+x_{k+1}),\qquad
  \int_{t_k}^{t_{k+1}}x\,y\,dt=\frac{h_k}{6}\big(2x_ky_k+x_ky_{k+1}+x_{k+1}y_k+2x_{k+1}y_{k+1}\big),
  $$
  $$
  \bar x=\frac1T\sum_k\frac{h_k}{2}(x_k+x_{k+1}),\qquad
  \mathrm{Cov}[x,y]=\frac1T\sum_k\frac{h_k}{6}\big(2x_ky_k+x_ky_{k+1}+x_{k+1}y_k+2x_{k+1}y_{k+1}\big)-\bar x\,\bar y .
  $$
  Checked against dense sampling (2·10⁵ points) on 20 random 6-component polygons with random
  times: max relative difference 1.2e-9 (sampling error).
- Examples (`polygon_variance.out`, $\sigma_{xx},\tau_{xy}$ paths, $\sigma_a=100$ MPa, max over
  all planes):

| Path (vertex times) | $\sqrt{2\mathrm{Var}_{\max}}$ | max half chord | max MCC radius |
|---|---|---|---|
| Gates-type triangle $(-\sigma_a,0)\to(\sigma_a,\tau_a)\to(\sigma_a,-\tau_a)$, $\tau_a/\sigma_a=0.5$, equal thirds | 47.14 | 55.90 | 56.70 |
| same, $\tau_a/\sigma_a=1$ | 81.65 | 100.00 | 100.00 |
| same, $\tau_a/\sigma_a=2$ | 163.30 | 200.00 | 200.00 |
| triangular waves, 90° (diamond), $\tau_a=100$ | 81.65 | 100.00 | 100.00 |
| triangular waves, in phase (segment), $\tau_a=100$ | 91.29 | 111.80 | 111.80 |
| triangle $\tau_a/\sigma_a=1$, times 0, 2, 2.5, 3 | 73.95 (plane rotated 3.5°) | 100.00 | 100.00 |
| triangle $\tau_a/\sigma_a=1$, times 0, 0.5, 2.5, 3 | 81.65 | 100.00 | 100.00 |

  The ratio $\sqrt{2/3}=0.8165$ of a triangular wave appears whenever the resolved shear is a
  linear ramp at constant rate. **Eq. 20 on a polygon is not the chord or MCC amplitude**, and
  depends on the vertex times. The Gates timing "equal thirds" is our assumption.

### 1.7 Repository fit

- MWCM (repo) selects the plane of max MCC $\tau_a$; on harmonics MVM gives the same plane and
  amplitude (Sec. 1.5), so the repo is consistent with MVM there. On a polygon the MV plane
  (time-weighted) and the max-MCC plane can differ, and Eq. 20 differs from MCC.
- Susmel 2010 alone does not define MWCM on non-harmonic paths (no ρ, no normal-stress quantity,
  no life law, no counting, Conclusion 3). The full VA MWCM is Susmel & Tovo 2011 (dossier E).

---

## Part 2. Wang Y., Susmel L. (2016), Frattura ed Integrità Strutturale 37:241–248, doi:10.3221/IGF-ESIS.37.32

"Estimation of fatigue lifetime for selected metallic materials under multiaxial variable amplitude
loading". Six pages, no numerical tables of results.

### 2.1 Criteria and comparison with the repository

- **FS** [STATED p.242 Eq.1]:
  $$\frac{\Delta\gamma}{2}\Big(1+k\frac{\sigma_{n,\max}}{\sigma_y}\Big)=\frac{\tau'_f}{G}(2N_f)^{b_0}+\gamma'_f(2N_f)^{c_0},$$
  $\Delta\gamma/2$ "the shear strain amplitude relative to the critical plane", $\sigma_y$ "the
  material yield strength". Same damage parameter as the repo FS (k = `k_FS`); the repo uses the
  shared master curve instead of the right-hand side, monotonic $S_y$, and clips
  $\sigma_{\max}$ at 0 (repo choices). Table 1 gives $k$ = 1 (S45C), 0.6 (1050 QT), 0.15 (304L)
  [STATED p.243].
- **MMCCM** [STATED p.242 Eqs 2–3]:
  $$\rho=\frac{\sigma_{n,m}+\sigma_{n,a}}{\tau_a}=\frac{\sigma_{n,\max}}{\tau_a},\qquad
  \gamma_a=\frac{\tau'_f(\rho)}{G}(2N_f)^{b(\rho)}+\gamma'_f(\rho)(2N_f)^{c(\rho)} .$$
  Identical to the repo's Eqs 1–2; the ρ-dependence of the four constants is deferred to
  Refs [7,8] [STATED p.242] (the repo takes it from Ref. [8], Wang & Susmel 2016 IJF 83).
- **Constant estimates** when missing [STATED p.243]: $\tau'_f=\sigma'_f/\sqrt3$,
  $\gamma'_f=\sqrt3\,\varepsilon'_f$, $b_0=b$, $c_0=c$. Stresses from strain histories with the
  Jiang–Sehitoglu plasticity model, $K'_{NP}=1.25K'$, $n'_{NP}=n'$ [STATED p.243]. The repo is
  elastic.

### 2.2 The VA procedures [STATED p.242–243]

- Procedure A: FS + **Maximum Damage Method** (MDM: the critical plane is the plane of maximum
  damage) + BS counting + Miner.
- Procedure B: FS + **MVM** + BS counting + Miner.
- Procedure C: MMCCM + MVM + classical rain-flow + Miner.

MVM is described as "the variance of the resolved shear stain/stress" [STATED p.242], without
saying which. [INFERRED: for linear isotropic elasticity the resolved tensor shear strain is
$\mathbf q^T\varepsilon\mathbf n=\frac{1+\nu}{E}\mathbf q^T\sigma\mathbf n=\tau_q/2G$ because
$\mathbf q\cdot\mathbf n=0$, so the elastic MV plane is the same for stress and strain; with
plasticity it is not.]

BS counting as restated [STATED p.243]: a major channel (shear strain history for shear-governed
materials, normal strain history for Mode-I) is rain-flow counted; "the normal stress signal is the
auxiliary channel for FS criterion". Fig. 1 (p.243) shows one $\gamma(t)$ on the critical plane, the
counted cycles and, per cycle, $\sigma_{n,\max}$ circled within the cycle's time span:

| Cycle | $\gamma_a$ | $\sigma_{n,\max}$ (MPa) |
|---|---|---|
| 1 | 0.0011292 | 339 |
| 1 | 0.0011292 | 347 |
| 1 | 0.0116354 | 654 |

[INFERRED from Fig. 1] Each counted cycle gets the maximum of the auxiliary normal stress over the
cycle's duration; FS damage is then evaluated per cycle and summed (Miner). Not stated:

- how the cycle's duration is delimited;
- half cycles;
- the life equation used per cycle (presumably Eq. 1 or 3);
- for Procedure C, which scalar is rain-flow counted ($\tau_{MV}$ or $\gamma_{MV}$) and whether ρ is
  computed per cycle or once per history;
- the tie rule on the MV conjugate planes;
- the life in blocks (Figs 5–7 plot $N_b$ "Blocks").

### 2.3 Vertices or time

- Procedures B and C: **time needed** (MVM plane, Part 1).
- Procedure A: [INFERRED] vertex-only. Rain-flow on a linear functional of a piecewise-linear
  path has its reversals at vertices. The auxiliary normal stress is linear on each segment, so its
  maximum over a cycle is at a vertex or at an interpolated cycle end point. Both need the path
  parameter, not time.

### 2.4 Reproducible content

- Table 2 bold values follow the p.243 estimates (`tables_wang2016_bs1992.out`):
  - 1050 QT: $\sigma'_f/\sqrt3=777.1$ (777), $\sqrt3\varepsilon'_f=3.481$ (3.48);
  - 304L: 743.0 (743), 0.211 (0.211);
  - $b_0=b$, $c_0=c$.

  S45C values are measured (not bold). **Reproduced.**
- Crack angles (Figs 3–4) and lives (Figs 5–7): only graphical. The histories (Fig. 2 paths AV,
  TV, PV, AT, E1, E2, R01, R02, FR, PI) come from Kim et al. 1999 and Shamsaei et al. 2011 and
  are not given numerically. The stresses need the Jiang–Sehitoglu model. **Not reproducible
  from this paper.**
- Fig. 1 table: the history is drawn, not tabulated. **Not reproducible** (digitising only).

---

## Part 3. Bannantine J.A., Socie D.F. (1992), ASTM STP 1122:249–275, doi:10.1520/stp24163s

"A Multiaxial Fatigue Life Estimation Technique". Socie is a co-author of FS, so this is the FS
authors' own VA extension (the shear model). The tensile model is SWT applied to multiaxial
loading by these authors, not by Smith, Watson and Topper.

### 3.1 Damage models and comparison with the repository

Tensile model, SWT [STATED p.251 Eq.1]:
$$\frac{\Delta\varepsilon_1}{2}\sigma_1=\frac{\sigma_f'^2}{E}(2N_f)^{2b}+\varepsilon'_f\sigma'_f(2N_f)^{b+c},$$
with "$\Delta\varepsilon_1/2$ the maximum principal strain amplitude, $\sigma_1$ the maximum stress
on this plane".

Shear model, "similar to that proposed by Fatemi and Socie" [STATED p.251 Eq.2]:
$$\gamma\Big(1+K\frac{\sigma_n}{\sigma_y}\Big)=\frac{\tau'_f}{G}(2N_f)^{b}+\gamma'_f(2N_f)^{c},\qquad K=1 .$$
- "γ is the maximum shear strain amplitude, $\sigma_n$ is the **mean** stress normal to the plane of
  maximum shear strain amplitude" [STATED p.251].
- This departs from FS 1988 and from the repo FS, where the term is $\sigma_n^{\max}$; Wang &
  Susmel 2016 Eq. 1 also use $\sigma_{n,\max}$.
- The exponents are printed $b, c$, not torsional $b_0, c_0$.
- Engineering or tensor γ is not stated [INFERRED: engineering, given the $\tau'_f/G$ and
  $\gamma'_f$ terms].

Repo comparison: same damage-parameter forms, with these differences:

- repo life is the master curve, not Eqs 1–2;
- repo is elastic, against a "two-surface model with a fixed limit or bounding surface", von Mises
  with Mroz kinematic hardening, needing only $K'$, $n'$, $E$ [STATED p.253];
- repo clips $\sigma_{\max}$ at 0;
- FS normal stress: max (repo) against mean (Eq. 2 definition).

### 3.2 The VA method in steps [STATED p.252–255, Fig. 1]

1. **Input**: measured or estimated strain histories $\varepsilon_x,\varepsilon_y,\gamma_{xy}$ at a free
   surface (plane stress, $z$ = surface normal) [STATED p.252–254].
2. **Editing**: peaks identified on all channels, small cycles edited out per channel, peaks kept in
   time sequence with the other channels' simultaneous values [STATED p.253]. Editing level 0.0002
   for the bending tests [STATED p.260].
3. **Stresses** $\sigma_x,\sigma_y,\tau_{xy}$ and $\varepsilon_z$ from the cyclic plasticity model, the
   history being a repeating block assumed cyclically stable [STATED p.253].
4. **Rotate** stresses and strains to each candidate plane [STATED p.253]. Plane set [STATED
   p.254–255]:
   - tensile model: $\theta=90^\circ$, $\varphi=0\ldots180^\circ$ step 10°;
   - shear model: $\theta=45^\circ$, $\varphi=0\ldots180^\circ$, for both $\varepsilon_{1'3'}$ and
     $\varepsilon_{2'3'}$, and $\theta=90^\circ$ for $\varepsilon_{1'3'}$ only ($\varepsilon_{2'3'}=0$ by plane
     stress).

   The shear is resolved along the two **fixed** local axes $x'$, $y'$ of Fig. 2a, not along a
   chord or a maximum-variance direction. "Consequently, the damage associated with each shearing
   strain must be calculated and summed individually" [STATED p.255].
5. **Counting**: rain-flow (Downing & Socie 1982, Ref. 22) on the normal strain of the plane
   (tensile model) or on the shear strain (shear model) [STATED p.254]. Half cycles and the
   periodic closure are not described [the repeating-block assumption, p.253, and Ref. 22 suggest
   the rearranged periodic history: INFERRED].
6. **Per-cycle parameters** [STATED p.254]:
   - tensile model: "the product $(\Delta\varepsilon/2)\sigma$, where σ is the peak tensile stress
     occurring during the current cycle of strain on this plane";
   - shear model: "the product of $\gamma(1+\sigma_n/\sigma_y)$ for the current cycle of strain acting on
     the plane". Which $\sigma_n$ of the cycle (peak, as for the tensile model, or mean, as in the
     Eq. 2 definition) is not stated.
7. **Life per cycle** $N_{fi}$ from Eq. 1 or Eq. 2 with the material constants; **Miner**
   $D=\sum_{i=1}^{n}1/N_{fi}$ per block [STATED p.254, Fig. 1].
8. **Critical plane = the plane of maximum D** [STATED p.253–254]. This explicitly replaces the CA
   definition (max range of tensile, or shear, strain). The example given is one tension cycle
   followed by many small torsion cycles [STATED p.254]. Life in blocks is "determined using the
   damage associated with this plane" [STATED p.254]; [INFERRED: $N=1/D$ blocks].

Mean-stress treatment: only through the σ term of Eqs 1–2 (peak stress per cycle for SWT).

### 3.3 Vertices or time

[INFERRED] **Vertex-only (rate-independent).**

- Rain-flow uses only the reversal sequence of a per-plane scalar, which is linear on each segment
  of a polygonal path, so reversals are at vertices.
- The peak stress within a cycle is at a vertex or at an interpolated cycle end point.
- Times are not needed; the path parameter is. The plasticity model is also rate-independent but
  needs the path between vertices.

### 3.4 Data and reproduction

- Material SAE 1045 normalised. **No strain-life or cyclic constants are given in the paper**
  (deferred to the thesis, Ref. 21). Histories are only plotted (Figs 9, 13). **Lives cannot be
  reproduced from this paper.**
- Table 1 (p.258), lives in blocks, initiation / final failure:

| Test | Initiation | Final failure |
|---|---|---|
| PB2 | 544 | 759 |
| PB4 | 678 | 1180 |
| PL2 | 221 | 411 |
| PL3 | 185 | 331 |
| NP4 (46 %) | 3715 | 4176+ |
| NP6 (51 %) | 1675 | 1937 |
| NP5, NP3 (55 %) | 983, 1003 | 1110, 1003 |

- Table 2 (p.272), predicted with the shear model: 770, 770, 109, 109, 12 453, 7 048, 3 309,
  3 309 blocks. The ratio check (`tables_wang2016_bs1992.out`) reproduces every printed
  $N_{pred}/N_{exp}$ except **NP4: 12 453/3715 = 3.35, printed 3.6**. The 3.6 matches the
  **text value 13 453** of p.268 (3.62); p.272 text and Tables 2–3 say 12 453. The predicted life
  is inconsistent within the paper.
- Further inconsistencies:
  - Table 2 labels the 55 % test with 983 blocks "NP6", but Table 1 gives NP5;
  - p.261 says 773 blocks for bending, the tables 770;
  - p.272 text gives a uniaxial NP4 life of 52 650, Table 3 52 654;
  - Fig. 14 labels the predicted plane $\varphi=45^\circ$, the text (p.268) $\varphi=50^\circ$, and only
    50° is on the stated 10° grid;
  - p.261 discusses $\theta=90^\circ$, $\varphi=45^\circ/135^\circ$ planes, which are also off that grid.
- Text ratios reproduced:
  - 4912/2714 = 1.81 ("almost twice");
  - 4912/773 = 6.35 ("over six times");
  - 52 650/3715 = 14.2 ("factor of 14").
- Table 3 (p.274), uniaxial SWT estimates: 4 912 (bending), 456 (proportional), 52 654, 29 700 and
  19 323 (NP 46/51/55 %).

### 3.5 Repository fit

- **FS**: the source authors define a VA procedure: per-plane rain-flow on the resolved shear strain
  along fixed axes, a per-cycle FS parameter, Miner, and the max-damage plane. Two of its elements
  differ from the repo's CA FS:
  - the normal stress (mean in the Eq. 2 definition, against max);
  - the per-plane shear along two fixed axes with damages "summed individually", against the
    longest chord.

  On one harmonic, a full search over planes *and* in-plane directions of the resolved-shear
  half-range gives the major semi-axis, as the chord does [INFERRED, Sec. 1.5]. B&S's fixed $x'$,
  $y'$ on a 10° grid do not do that search.
- **SWT**: B&S give a VA extension: per-plane rain-flow on the normal strain, peak tensile stress per
  cycle, Miner, max-damage plane. For "very short histories made up of repeating cycles" they state
  the CA definition used before: the plane of max tensile-strain range, which is the repo's `""`
  variant. The VA definition is max damage, closer to `SWT_ext` [STATED p.254]. It is a VA
  extension by the FS authors, not by Smith, Watson and Topper.

---

## Open questions for the maintainer

**Q-G1 (MWCM on non-harmonic paths).** Susmel 2010 gives only the plane (MVM) and two amplitude
options. It defines no ρ, no counting and no life, and its Conclusion 3 says the VA use is not yet
established. Options:

- (a) take MWCM-VA from Susmel & Tovo 2011 (dossier E, Q E2) and use 2010 only as its plane
  algorithm;
- (b) on convex single-loop polygons, keep the repo's max-MCC plane and MCC $\tau_a$, as a declared
  repository choice;
- (c) skip MWCM on non-harmonic paths.

(a) makes MWCM time-dependent: $\sqrt{2\mathrm{Var}}$ is 0.816 × MCC on triangular waves, so lower
$\tau_a$ and longer lives. (b) has no source for polygons. (c) loses Kim and Gates for MWCM.

**Q-G2 (amplitude on the MV plane).** If MVM is used: $\tau_a$ by Eq. 20, $\sqrt{2\mathrm{Var}}$, or by
a "classical definition" (MCC or chord) on the MV plane, which the author allows on p.1881? They
coincide on harmonics (checked to 1e-16) and differ by 16–26 % on the polygons above (ratio 0.74–0.84).

**Q-G3 (vertex times).** MVM needs time. Confirm that, with the optional `Paths` time column,
the variance is computed by the exact per-segment formulas of Sec. 1.6, linear in time between
vertices. Confirm also that no rate convention is invented when times are absent
(`LoadingScopeError`). The Gates "equal thirds" timing is an assumption: is it given in Gates &
Fatemi 2017?

**Q-G4 (MV tie rule).** The conjugate planes always tie. Susmel 2010 and Wang & Susmel 2016 give no
rule; Susmel & Tovo 2011 takes the largest $\bar\rho_{eff}$. Options:

- largest ρ (a source exists for MWCM);
- largest damage (the current repo convention, equivalent for MMCCM);
- report both.

**Q-G5 (FS on non-harmonic paths).** The source extension is Bannantine & Socie 1992. Follow it
literally, or as Wang & Susmel restate it? Three points need a decision:

- (i) shear resolved along two fixed in-plane axes, with damages "summed individually" (sum the two
  directions' Miner damages, or treat each direction as a separate candidate?), against a single
  direction: the MV direction (Wang & Susmel Procedure B) or the max-damage direction (Procedure A);
- (ii) the per-cycle normal stress: mean (B&S Eq. 2 definition) or peak within the cycle (FS 1988,
  B&S tensile model, Wang & Susmel Fig. 1);
- (iii) the restricted surface plane set (θ = 45°, 90°, 10° steps) against the repo's 522-plane
  search.

The repo search is a superset: [INFERRED] it can only raise D.

**Q-G6 (life law with counting).** B&S and Wang & Susmel compute $N_{fi}$ per cycle from strain-life
Eqs 1–2 or 3, with plasticity. Should the repo use its master curve $DP=AN^b$ per counted cycle
(a repository choice), or require the strain-life constants? The B&S constants for SAE 1045 are not
in the paper.

**Q-G7 (SWT on non-harmonic paths).** Accept B&S 1992 as the VA source for SWT? It is a third-party
extension; dossier E rates SWT "B". If accepted:

- the critical plane becomes max D, so `""` and `_ext` coincide on counted histories;
- what is the per-cycle peak stress when σ ≤ 0? B&S say nothing; the repo clips at 0.

**Q-G8 (MMCCM-VA).** Wang & Susmel 2016 FIS does not define:

- the counted scalar;
- ρ under VA (per cycle or once);
- the critical damage.

The 2017 review (dossier E) says rain-flow on $\gamma_{MV}$, ρ with m = 1 and an experimental
$D_{cr}$. Does the repo source (Wang & Susmel 2016 IJF 83) state this in its VA section? It should be
checked before implementing.

**Q-G9 (elastic vs plastic).** All three papers' VA results use plasticity models (Mroz two-surface;
Jiang–Sehitoglu with $K'_{NP}=1.25K'$). The repo is elastic. Keep elastic as a declared choice? With
plasticity, the stress- and strain-variance planes differ.

**Q-G10 (strict xfails).** Candidates:

- Susmel 2010 Eq. 15 (6,5) misprint, documentation only;
- B&S Table 2 NP4 ratio 3.6 against 12 453/3715 = 3.35 (text 13 453);
- Table 2 label NP6 for the 983-block test.

None is a method table that the repo can reproduce, so xfails would only test arithmetic. Keep
them as documentation?

# Dossier F1: authors' own rules for non-harmonic / variable-amplitude loading (MOREL, CARSPA, RFB, SIH)

Extracted 18 December 2026 from the originals (uploads). Tags: `[STATED p.X Eq.Y]` = read in the
paper; `[INFERRED]` = my reasoning or computation. Page numbers are journal/book pages. Scripts in
`F_checks/` (run with the repo venv, `python -I`):
`morel2000_xc18.py`, `carpinteri2003_reduction.py`, `cs2003_startphase.py`, `weber1999_checks.py`,
`potter2000_imdh.py`.

Summary table

| Paper | Repo criterion | Same criterion as repo? | Own VA / non-harmonic rule? | Vertex-only on a periodic polygon? |
|---|---|---|---|---|
| Morel 2000, IJF 22:101-119 | MOREL | Sec. 3 = Morel 1998 CA model (same equations as repo) | Yes (Sec. 4), but a mesoplasticity accumulation, not rainflow+Miner | CA part: only "synchronous sinusoidal" defined. VA plane: hardening constants (vertex-defined) or $T_{\sigma rms}$ (time needed) |
| Carpinteri, Spagnoli, Vantadori 2003, FFEMS 26:515-522 | CARSPA | Yes (2001 CA criterion, Eq. 6) | Yes: rainflow on N(t), C reduction, Eq. 9, nonlinear rule Eqs. 10-12 | Amplitudes yes; critical plane (time-averaged Euler angles) needs times |
| Weber, Carmet, Kenmeugne, Robert 1999, ESIS 25:218-231 | RFB (its "Global Approach") | GA = Fogue 1987 form = RFB form, extended to finite life; validation uses a *different* criterion (CPA, Robert 1992) | Yes: rainflow on $\sigma_{hh}(t)$ of a fixed counting plane, cycle extraction, Miner or Lemaitre-Chaboche | Yes for the GA amplitudes (MCC radius, extrema); counting plane not fixed by a rule |
| Pötter, Yousefi, Zenner 2000, ASTM STP 1387:157-172 | (SIH expected) | **No**: IMDH (Esderts 1995), linear per-plane equivalent stress | Per-plane Miner; cycle definition explicitly not developed | n/a |
| Ahmadi & Zenner 2006, IJF 28:954-962 | (SIH expected) | **No**: microcrack-growth simulation (mCracksim) | Simulation, not a criterion | n/a |

Note: the PDF of paper 3 lists authors Weber, Carmet, Kenmeugne, Robert (the "Weber, Clement,
Kenmeugne, Robert 1997" Sheffield paper is its ref. 14, not this one).

---

## 1. Morel 2000 (MOREL)

### 1.1 Base equations vs repository

Sec. 3 restates the CA model of ref. [13] (= Morel 1998, the repo source) [STATED p.103-105]:

- loading Eq. (4): $\Sigma_{ij}(t)=\Sigma_{ijm}+\Sigma_{ija}\sin(\omega t-\beta_{ij})$ — "synchronous
  sinusoidal constant amplitude loading" [STATED p.103 Eq.4].
- Eq. (7) $\max_{\theta,\varphi} T_s + \alpha P_{max}\le\beta$; Eq. (9)
  $T_s=\sqrt{\int_0^{2\pi}T_a^2(\theta,\varphi,\psi)\,d\psi}$; Eq. (10)
  $\alpha=\sqrt\pi\,(t-s/2)/(s/3)$, $\beta=\sqrt\pi\,t$; Eq. (11) $T_\Sigma=\max T_s$.
- $C_A$ "defined as half of the longest chord of the closed curve" (for the elliptic path) [STATED p.104].
- Eq. (13) $T_{\Sigma lim}=\dfrac{-\alpha P_m+\beta}{\alpha+T_\Sigma/P_a}\,\dfrac{T_\Sigma}{P_a}$; Eq. (14)
  $\tau_{lim}=T_{\Sigma lim}/H$; Eq. (15) $H=T_\Sigma/C_A$, $\sqrt\pi\le H\le\sqrt{2\pi}$ [STATED p.105].
- Eq. (16) $N_i=p\ln\frac{C_A}{C_A-\tau_{lim}}+q\frac{\tau_{lim}}{C_A-\tau_{lim}}-\frac{r}{C_A}$ [STATED p.105].

Agreement: identical to the repo docstring (repo Eqs. 9-11, 33, 35, 37, 38 of 1998) [INFERRED by
comparison]. Appendix A/C give the physical meaning: $p=\frac{c+\mu}{4}(\frac1g+\frac1h)$,
$q=\frac{c+\mu}{4}\frac1l$, $r=\frac{c+\mu}{4g}\tau_y^{(0)}$ [STATED p.117 Eq.C1]. The repo fits p, q, r
on design tests; the paper fits them on one S-N curve by least squares (Appendix A, p.115) — same
spirit, objective not identical (repo choice already declared).

### 1.2 Variable-amplitude method, as stated

Sec. 4.1 (p.105-106): damage variable = accumulated plastic mesostrain $\Gamma$ on a glide direction;
the yield limit is a filter:

$$\Gamma_{i\to i+1}\propto\Omega_{i\to i+1},\qquad \Omega_{i\to i+1}=|T_{i+1}-T_i|-2\tau_y^{(i)}\quad\text{[STATED p.105 Eqs.17-18]}$$

with three-phase isotropic hardening (Eq. 6: hardening $\dot\tau_y=g\dot\Gamma$, saturation, softening
$-h$) and linear kinematic hardening; Appendix B (p.115-117, Eqs. B1-B20) works the sequence
extremum by extremum, e.g. $\Gamma_{3\to4}=(\lVert T_4-T_3\rVert-2\tau_y^{(3)})/(c+\mu+g)$,
$\tau_y^{(4)}=\tau_y^{(3)}+g\Gamma_{3\to4}$. The author calls this "a new counting method" linked to the
damage rule, as opposed to rainflow + Miner [STATED p.106, p.112-113].

Sec. 4.2 blocks of sinusoids (p.106-108):
- similar loadings (same means, phases, amplitudes scaled): one $\tau_{lim}$ and one critical plane;
- nonsimilar blocks: one $\tau_{lim}$ and one critical plane per block; two options: (i) accumulate on
  each plane separately (lower bound), (ii) linear sum across planes
  $\sum_i\Gamma^{(i)}/\Gamma_R^{(i)}=1$ [STATED p.108 Eq.21/27]; (ii) recommended when blocks are
  "equally applied" and each reaches saturation [STATED p.108].

Sec. 4.3 "any variable loading" (p.109-110), steps:
1. Critical plane: the plane maximising $\sum_\psi\Gamma_\psi$ (plastic strain summed over all
   directions ψ of the plane), computed with the first hardening phase only (parameter g), the
   sequence repeated until ~$10^6$ reversals [STATED p.110]. Alternative, "more time saving, but its
   efficiency is still to be proved": maximise
   $T_{\sigma rms}(\theta,\varphi)=\sqrt{\int_0^{2\Pi}T_{rms}^2(\theta,\varphi,\psi)\,d\psi}$, $T_{rms}$ =
   standard deviation of the resolved shear [STATED p.110 Eq.22].
2. On each direction ψ of the critical plane, the resolved shear history T(t) and P(t); "for each
   cycle of this shear history (for example extracted by a Rainflow counting method)" compute $T_a$,
   $P_a$, $P_m$ [STATED p.110].
3. Per cycle $\tau_{lim}=\dfrac{-\alpha P_m+\beta}{\alpha+H T_a/P_a}\dfrac{T_a}{P_a}$ [STATED p.110 Eq.23];
   when the phase shift is not defined, use the conservative $H=\sqrt{2\pi}$ [STATED p.110].
4. Saturation yield limit $=(\tau_{lim})_{mean}$ over the sequence [STATED p.110].
5. Damage per direction from the hardening rules (Sec. 4.1); life = number of sequences of the
   direction with the highest damage [STATED p.110]; optionally linear sum over several critical
   planes for distinct manoeuvres, $\sum_i\Gamma^{(i)}/\Gamma_R^{(i)}=1$ [STATED p.110 Eq.24].
6. Material data: two endurance limits, one S-N curve, one two-step test (Appendix C) to separate
   $(c+\mu)/g$, $(c+\mu)/h$, $(c+\mu)/l$, $\tau_y^{(0)}$ [STATED p.110, p.117-118].

Simplification used for the only validation (Sec. 4.5): saturation only, $\Gamma=\Gamma_R\Rightarrow
N_i=q\,\tau_{lim}/(C_A-\tau_{lim})$, $q=\frac{c+\mu}{4}\frac1l$ [STATED p.111 Eqs.25-26]; damage linear.

Mean stress: through $P_m$ in Eq. (23); $\lVert T_m\rVert$ appears only in a neglected term (A18, A20)
[STATED p.114-115].

Note vs. the Carpinteri 2017 review account (E_reviews.md): the review says "rain-flow on T(t) …
damage per reversal from a D-N curve, then Miner". The original uses rainflow only (optionally) to
define cycles for $\tau_{lim}$; damage itself is the hardening-rule accumulation, linear only in
saturation [STATED p.105-106, p.110-112].

### 1.3 Vertex-only?

- CA route (Eqs. 7-16): the source defines it for synchronous sinusoids only [STATED p.103 Eq.4].
  On a periodic polygon every ingredient is vertex-computable ($T_a(\psi)$ = half range of a linear
  functional; $C_A$ = half the longest chord; $P_{max}$ vertex max) [INFERRED], but using it is an
  extension beyond the source.
- VA route, plane by $\max\sum_\psi\Gamma_\psi$ and accumulation Eq. 18: functions of the extrema
  of T(t) only, so vertex-defined [INFERRED]; but needs $g$, $\tau_y^{(0)}$, $c+\mu$ that no repo
  dataset has.
- VA route, plane by $T_{\sigma rms}$: a standard deviation over time → needs vertex times
  [INFERRED].

### 1.4 Numerical example: XC18 blocks (Sec. 4.5, p.111-112; data from Lasserre & Froustey [15])

Data [STATED p.111-112]: f = 310, t = 179 MPa; bending 350 MPa → N = 1.65e5; torsion 200 MPa →
N = 1.73e5; q = 20 800; block sequence $10^4$ bending / $10^4$ in-phase bending+torsion / $10^4$
torsion, experiment N = 1.73e5; printed $\tau_{lim}$ = 155 / 157 / 179 MPa; $N_{pred}\approx1.5\times10^5$
"five successive applications of the sequence".

Reproduction (`morel2000_xc18.py`):
- $\tau_{lim}^{bending}=155.0$, $\tau_{lim}^{torsion}=179.0$: exact.
- q: 21 290 (bending point), 20 296 (torsion point), mean 20 793 → printed 20 800 is the mean of the
  two points [INFERRED].
- Combined block: **text says (Σa, Ta) = (350, 144) MPa, Fig. 10b says Sa = 250, Ta = 144** (p.112).
  - (350,144): computed $\tau_{lim}$ = 159.9 (printed 157); N = 9.4e4 (3.1 sequences). Not the paper.
  - (250,144): computed $\tau_{lim}$ = 162.5; **N = 1.49e5, 4.96 sequences** → reproduces "≈1.5e5, five
    applications".
  - With the printed 157 and (250,144): N = 1.35e5 (4.5 sequences); 157 is obtained only with
    Sa = 613 MPa [INFERRED]. Conclusion: Fig. 10b amplitudes are the right ones; the printed
    "350 MPa" in the text and the printed $\tau_{lim}^{bend+tors}$ = 157 are suspected misprints.
- One plane only: each block alone contributes ≈ 1/3 of the damage (0.062/0.083/0.056 per sequence),
  consistent with "one-third of the damage" [STATED p.112].
- Other inconsistency: Fig. 7 (p.109) shows N = 1.9e5 and a second bending block at 300 MPa for the
  350/200 sequence, the text (p.107-108) says 1.7e5 [STATED, unexplained].

Usable as a repo test only for the saturation-only life law (Eq. 25) with block-wise linear sum
(Eq. 27); it does not exercise the VA plane or the hardening filter.

---

## 2. Carpinteri, Spagnoli, Vantadori 2003 (CARSPA)

### 2.1 Base equations vs repository

- δ: $\delta=\frac32\left[1-(\tau_{af}/\sigma_{af})^2\right]45^\circ$ [STATED p.516 Eq.1] = repo Eq. 24.
- Weight function from $\sigma_{af}$ and $m_\sigma$ ("$m_\sigma=1/m$", m the negative slope) [STATED
  p.516]; details deferred to refs 8-10 (Carpinteri et al. 1999, 2000). The 2003 text names **two**
  parameters for the weight function; the repo's threshold $c$ (Eq. 23 of the 1999 paper) is not
  mentioned there — in 2003, $c$ appears only in the damage rule Eqs. 11-12 [STATED p.516, p.519].
- $\sigma_{eq,a}=\sqrt{N_{max}^2+(\sigma_{af}/\tau_{af})^2C_a^2}$ [STATED p.517 Eq.6] = repo Eq. 25-27.
- **$C_a$ by Papadopoulos's MCC**: $C_m=\min_{C'}\{\max_{0\le t\le T}\lVert C(t)-C'\rVert\}$,
  $C_a=\max_t\lVert C(t)-C_m\rVert$ [STATED p.517 Eq.7], stated for "multiaxial constant amplitude
  cyclic loading" where N and C are periodic [STATED p.517]; on sinusoids, the major semi-axis.
  → Under the d150 split, CARSPA's own rule on polygons is **MCC** (repo computes the major
  semi-axis, equal on one harmonic).

### 2.2 Random-loading method, as stated (p.517-520)

1. Critical plane: weighted mean principal directions + δ (as CA) [STATED p.516].
2. Sample N(t), C(t) at a rate above the highest load frequency [STATED p.517].
3. Reduce $N_i$ to its peak/valley sequence $N_j^*$ [STATED p.517-518].
4. Between successive extrema of N at $i$ and $i+K$, retain $C_{i+\bar k}$ maximising the two-point
   amplitude from the latest retained vector $C_{\bar i}$:
   $C_a^{(\bar i,i+k)}=\sqrt{(C_{v,i+k}-C_{v,m})^2+(C_{u,i+k}-C_{u,m})^2}$ with the two-point mean
   (Eq. 8a) [STATED p.518 Eqs.8a-8b, worked on Figs. 4-5].
5. Rainflow (ASTM E1049) on $N_j^*$; for reversal z: $N^*_{max,z}$ = max of $N^*$ in the reversal,
   $C^*_{a,z}$ = Eq. 8b between the $C^*$ at the two instants bounding the reversal [STATED p.519, Fig.6].
6. $\sigma_{eq,a,z}=\sqrt{N^{*2}_{max,z}+(\sigma_{af}/\tau_{af})^2C^{*2}_{a,z}}$ [STATED p.519 Eq.9].
7. Damage (Cacko 1992, ref. 19):
   $$D(T_0)=\sum_{z=1}^{Z}(D_z)^q,\quad D_z=\begin{cases}\dfrac{1}{2N_0}\left(\dfrac{\sigma_{eq,a,z}}{\sigma_{af}}\right)^{m_\sigma}&\sigma_{eq,a,z}\ge c\,\sigma_{af}\\0&\text{else}\end{cases},\quad q=1+\frac{0.25}{(1-c)\sigma_{af}}(\sigma_{eq,a,z}-\sigma_{af})$$
   [STATED p.519 Eqs.10-12; Eq. 11 printed as $1/[2N_0(\sigma_{af}/\sigma_{eq})^{m_\sigma}]$]; q = 1 is Miner.
8. $T_{cal}=T_0/D(T_0)$ [STATED p.520 Eq.13].

Mean stress: only through $N_{max}$ (no mean shear) [STATED p.517, p.519].

### 2.3 Vertex-only?

- $N_{max}$, MCC of C: vertex-exact on a polygon [INFERRED].
- Step 4 on a polygon: the distance from a fixed point is convex along each segment, so the
  maximiser is a vertex; with all polygon vertices kept, the reduction is vertex-defined [INFERRED].
- Critical plane: a weighted **time** average of Euler angles over instants $t_k$ [STATED p.516 via
  refs 8-10; repo Eq. 22] → needs vertex times (or fixed principal directions) [INFERRED].

### 2.4 Checks (`carpinteri2003_reduction.py`, `cs2003_startphase.py`) [INFERRED]

- On an in-phase harmonic the VA route gives $C^*_a$ = MCC on both reversals (consistent with Eq. 7).
- On an out-of-phase harmonic (N = sin ωt, C on an ellipse with semi-axes 1 and 0.5, 90°) one reversal
  gets 1.0 (= MCC) and the other 0.04-0.87 **depending on where the period starts**. The VA route
  therefore does not reduce to the CA Eq. 7 on non-proportional periodic loading, and is
  start-dependent.
- On a triangular shear path (MCC 1.155, half longest chord 1.0) the VA route gives 1.0.
- Damage rule: for constant amplitude above the limit, $D_z^q$ with q > 1 gives fewer damage than the
  S-N curve: at $1.2\sigma_{af}$, $1.57\times10^6$ reversals vs $4.28\times10^5$ from Eq. 11 with q = 1;
  at $1.5\sigma_{af}$, $7.1\times10^5$ vs $4.8\times10^4$. So Eq. 10 as printed does not return the
  calibration S-N curve at constant amplitude [INFERRED; Cacko 1992 not held to check the intended form].

### 2.5 Data

10HNAP: Rm 566, Re 418 MPa, E 215 GPa, ν 0.29; $\sigma_{af}$ = 252.3 MPa at $N_0=1.282\times10^6$,
$m_\sigma$ = 9.82, $\tau_{af}$ = 182.0 MPa, c = 0.5 [STATED p.520]. Random proportional bending-torsion,
35 specimens (α = π/8, π/4), sampled at 266.67 Hz, block 184.32 s [STATED p.520]. Example α = π/4:
$T_{exp}$ = 115 009 s, 7850 cycles (15 700 reversals), $T_{cal}$ = 121 050 s, i.e.
$D(T_0)=1.523\times10^{-3}$ per block [STATED p.520; INFERRED arithmetic]. Fig. 9: lives only as a
scatter plot. **Not reproducible**: the recorded histories are not published.

---

## 3. Weber, Carmet, Kenmeugne, Robert 1999 (RFB)

### 3.1 Which criterion

Two criteria are presented [STATED p.222-224]:
- **Global Approach (GA), Fogue 1987**:
  $E_h=\frac{1}{\sigma_{-1}(N)}[a(N)\tau_{ha}+b(N)\sigma_{hha}+d(N)\sigma_{hhm}]$ [Eq.2],
  $E_{GA}=\sqrt{\frac1S\int_SE_h^2dS}$, $S=4\pi$ [Eq.3]; a, b, d "determined by stating that the
  criterion is checked (E = 1)" for $\sigma_{-1}(N)$, $\tau_{-1}(N)$, $\sigma_0(N)$ [STATED p.222]
  (no closed form printed). $\tau_{ha}$ = **radius of the surrounding circle** of the shear path
  (Fig. 6) [STATED p.222].
  → Same functional form as repo RFB (1994 Eqs. 8, 15-25), extended from fatigue limits to N-cycle
  strengths. Difference: repo text says $\tau_{h,a}$ = "largest half-projection of the shear path onto
  a line" (= half the longest chord for a general path [INFERRED]); Weber 1999 says MCC radius. Equal
  on one harmonic and on centrally symmetric paths, not on a triangle (ratio 2/√3).
- **Critical Plane Approach (CPA), Robert 1992**: $E_h(t)=\lVert\tau_{ha}(t)\rVert+\alpha(N)\sigma_{hha}(t)
  +\beta(N)\sigma_{hhm}$ [Eq.4], $E_h=\max_tE_h(t)/\theta(N)$ [Eq.5], $E_{CPA}=\max_hE_h$ [Eq.6], with
  $\tau_{ha}(t)$ the "alternate" shear vector about the centre M' (Fig. 7). α, β, θ not given. This
  is **not** the repo RFB; it is the criterion used in the validation ("fixed principal stress
  directions → CPA most suitable") [STATED p.228].

### 3.2 VA method, as stated

1. Counting variable: $V(t)=\sigma_{hh}(t)$, normal stress on one fixed physical plane (angles $\varphi_0$,
   $\gamma_0$) [STATED p.221]; validity: $\sigma_{hh}$ must not stay constant while the tensor varies
   [STATED p.221]. The octahedral-shear counting variable was rejected (Kenmeugne 1996) [STATED p.220-221].
2. Rainflow by AFNOR A03-406 [STATED p.220].
3. Each counted cycle → the stress states over its time interval are "extracted" as a multiaxial
   cycle (Fig. 5) [STATED p.221].
4. Life $N_k$ of each cycle from $E(\sigma_{ij}(t),\sigma_{-1}(N),\tau_{-1}(N),\sigma_0(N))=1$, solved
   implicitly [STATED p.222 Eq.1].
5. Damage: Miner $d_k=1/N_k$, $D=\sum d_k$, $N=1/D$ sequences [STATED p.225 Eqs.7-9]; or Lemaitre-Chaboche
   adapted via an equivalent uniaxial cycle $\sigma_{-1}(N_k)$ [STATED p.225], Eqs. 10-15:
   $\delta D=[1-(1-D)^{\beta+1}]^{\alpha}\left[\frac{\sigma_a}{M_0(1-b\sigma_m)(1-D)}\right]^\beta\delta N$,
   $\alpha=1-a\left\langle\frac{\sigma_a-\sigma_A(\sigma_m)}{R_m-\sigma_a-\sigma_m}\right\rangle$,
   $\sigma_A=\sigma_{-1}(1-b\sigma_m)$, $N_f=\frac{1}{aK(\beta+1)}\left[\frac{M_0(1-b\sigma_m)}{\sigma_a}\right]^\beta$
   with $1-\alpha=aK$, algorithm Fig. 11 [STATED p.225-227].
6. Counting plane: $\varphi_0=\pi/\sqrt7$, $\gamma_0=\pi/\sqrt{19}$ rad (68.0°, 41.3°), chosen by a
   parametric study as close to the most conservative; a general rule is "work currently underway"
   (suggestion: the most damaged plane from plane-per-plane accumulation) [STATED p.230].

### 3.3 Vertex-only?

$\sigma_{hh}$ is linear → extrema at vertices; the GA amplitudes per extracted cycle (MCC radius,
normal extrema) are vertex-exact [INFERRED]. No time needed. For a convex single-loop periodic
polygon, any counting plane with non-constant $\sigma_{hh}$ gives one cycle spanning the whole period,
so the VA procedure reduces to the CA criterion applied to the whole period [INFERRED]. The
counting-plane choice matters only for multi-loop paths (phase 2). Ambiguity: which stress states
form a rainflow cycle whose two halves are not contiguous in time (Fig. 5 shows a contiguous
interval only) [INFERRED].

### 3.4 Data and checks (`weber1999_checks.py`)

10HNAP (same steel as Carpinteri 2003): Table 2: σe 418, Rm 566 MPa, ν 0.29, E 215 000 MPa
[STATED p.228]. Fig. 13 S-N curves: $\log\sigma_{-1}=3.023-\log N/9.82$;
$\tau_{-1}=559.748-\log N/0.01672$; $\sigma_0=921.476-\log N/0.01203$; knees printed 1 280 000 and
2 069 880 [STATED p.228]. L&C: β = 4.509, $aM_0^{-\beta}=2.714\times10^{-17}$ [STATED p.228].
- $\sigma_{-1}(1.28\times10^6)$ = 251.8 MPa and $\tau_{-1}(2.07\times10^6)$ = 182.0 MPa match Carpinteri
  2003's 252.3 / 182.0 [INFERRED]. $\tau/\sigma$ = 0.76-0.80 is inside the RFB range.
- Eq. 15 (σm = 0, $\sigma_A$ = 251.8) vs the Basquin curve: N ratios 1.39 (280 MPa), 1.09, 0.98, 1.02,
  1.00, 0.79 (500 MPa) → the printed L&C constants are consistent with Fig. 13 in 300-450 MPa.
- Table 3 (p.229), 10 cruciform random biaxial tests (177 000-190 413 events): exp/pred Miner
  0.61-9.54, mean 2.50 (printed 0.6-9.5, mean 2.4); L&C 0.96-14.05, mean 4.06 (printed 1.0-14.0, 4.0).
  The table is internally consistent; the lives are **not reproducible** (histories unpublished;
  CPA constants α(N), β(N), θ(N) not given).

---

## 4. Pötter, Yousefi, Zenner 2000 (expected: SIH)

Not SIH. Method [STATED p.159-160]:
- per intersection plane φ: $\sigma_{eq,\varphi a}=c_\tau\tau_{\varphi a}+c_\sigma\sigma_{\varphi a}$ (Eq. 1;
  Nøkleby-type linear form), $c_\tau, c_\sigma$ from uniaxial CA lives, values not printed;
- per-plane linear (Miner) damage sum $D_\varphi$; CP: $D=D_{\varphi,max}$; IMDH (Esderts 1995 thesis,
  ref. 16): $D=\frac1\pi\int_0^\pi D_\varphi d\varphi$ [Eq.2]; IQDH: $D=\sqrt{\frac1\pi\int_0^\pi D_\varphi^2d\varphi}$
  [Eq.3]; $L=H/\sum D$ [Eq.4];
- "the definition of load cycles at multiaxial stress time functions is very difficult to describe
  and has not been developed satisfactorily" [STATED p.160] → **no counting rule**.
- Data: Table 2 S-N (30CrNiMo8 smooth: bending 550 MPa, N_D 3.0e5, k = -8.0; torsion 370, 2.2e6,
  -24.6; 42CrMo4 notched: 330/2.5e5/-4.4, 225/2.0e6/-10.8); Tables 3-4 VA S-N lines (σa at 1e6 and k)
  [STATED p.166-167]. Figures only for predictions.
- Inferred CA check (`potter2000_imdh.py`, plane stress, φ in-surface, amplitudes by phasor
  magnitude): τf/σf = 0.575, τa/σa = 0.5, 90°: CP $N_{90}/N_0$ = 2.6, IMDH 1.27, IQDH 1.71; figures read
  CP ≈ 2.45-3.0, IMDH ≈ 1.25-1.45, IQDH ≈ 1.2. CP/IMDH agree in trend; IQDH does not (my IQDH
  normalisation is a guess). The figures disagree among themselves at the same nominal point (Fig. 4
  ≈ 3.0/1.45, Fig. 5 ≈ 2.8/1.3, Fig. 6 ≈ 2.45/1.25), and Fig. 4-6 print "$\tau_f/\sigma_f=\sqrt3$" for 1/√3
  [STATED figures; INFERRED misprint]. Not a reproduction.

## 5. Ahmadi & Zenner 2006 (expected: SIH)

Not SIH, not a stress criterion: Monte-Carlo microcrack growth on 2-D hexagonal grains, stage I
$da/dN=A(\Delta\tau_u)^\alpha(d-a)$ [Eq.1], stage II $da/dN=B(\Delta\sigma_u)^\beta a-C$ [Eq.2], final crack
500 µm, five parameters identified by software from S-N curves [STATED p.955-956]. No counting rule
for a criterion; Table 2 gives damage-sum statistics (69 DABEF series) for Miner variants [STATED p.960].
Not usable for SIH.

**Conclusion for SIH**: neither Zenner-group paper defines SIH for non-harmonic loading [STATED by
absence; both read in full]. Under Q2, SIH is skipped on non-harmonic paths unless the maintainer
supplies a Liu/Zenner source that does (e.g. Liu & Zenner 1993, or the Esderts 1995 / Pötter 2000
theses for IMDH, a different criterion).

---

## 6. Questions for the maintainer

- **Q-F1 (MOREL on periodic polygons).** Morel defines the CA model only for synchronous sinusoids
  (Eq. 4); his general route (Sec. 4.3) needs hardening constants ($g$, $\tau_y^{(0)}$, $c+\mu$, two-step
  test) or the $T_{\sigma rms}$ plane (needs times, "efficiency still to be proved"), and $H=\sqrt{2\pi}$.
  Options: (a) skip MOREL on non-harmonic paths (strict reading of Q2); (b) apply Eqs. 7-16 to a
  periodic polygon ($T_a(\psi)$ half range, $C_A$ half longest chord, both vertex-exact) as a declared
  extension; (c) Sec. 4.3 with the Sec. 4.5 saturation-only law, $T_{\sigma rms}$ plane (needs times) and
  $H=\sqrt{2\pi}$ — on a harmonic it would not return the CA numbers ($H$ fixed instead of computed),
  so two different MOREL values for the same test. Recommendation: (a), or (b) only if declared.
- **Q-F2 (Morel XC18 test).** Use Fig. 10b amplitudes (250, 144) as the reproduction (N = 1.49e5,
  4.96 sequences, matches "≈1.5e5, five sequences") and record the text's 350 MPa and $\tau_{lim}$ = 157
  as strict xfails? It tests only the saturation-only life law with a block-wise linear sum, not
  the repo's fitted p, q, r.
- **Q-F3 (CARSPA amplitude rule).** The 2003 paper states MCC (Eq. 7, Papadopoulos 1998) for periodic
  loading. Move CARSPA to the `mcc` rule for polygons (no change on harmonics)? The 2001 Eqs. 9-13
  should be checked too before deciding.
- **Q-F4 (CARSPA plane on polygons).** The weighted Euler-angle average is a time average. With the
  decided optional time column: run CARSPA only on polygons with vertex times (and on any polygon
  whose principal directions are fixed), otherwise `LoadingScopeError`? Alternative: sample uniformly
  in the path parameter (a declared departure that changes the plane on non-proportional paths).
- **Q-F5 (CARSPA random route, phase 2).** As printed, the reduction is start-dependent and does not
  return Eq. 7 on out-of-phase harmonics, and Eq. 10 ($\sum D_z^q$) does not return the S-N curve at
  constant amplitude. Options: implement as printed with these properties documented; implement
  with Miner (q = 1, the paper's stated special case); or wait for Cačko 1992 to confirm Eq. 10.
- **Q-F6 (RFB amplitude rule).** Weber 1999 (co-author Robert) defines $\tau_{ha}$ as the MCC radius;
  the repo's 1994 reading is the largest half-projection (half the longest chord on a general path).
  Which rule on polygons? Please check the 1994 paper's wording against this; the numbers differ by up
  to 2/√3 on triangles.
- **Q-F7 (RFB under VA).** Adopt Weber 1999's counting (rainflow on $\sigma_{hh}$ of one counting plane,
  Miner) as RFB's own VA rule? It needs a counting-plane rule the paper leaves open (fixed 68.0°/41.3°
  for their tests; "most conservative" plane suggested). On convex single loops (phase 1) the plane
  does not matter, so phase 1 needs only Q-F6. Lemaitre-Chaboche needs $a M_0^{-\beta}$, β, b — not in any
  workbook.
- **Q-F8 (SIH).** Confirm SIH is skipped on non-harmonic paths: Pötter 2000 and Ahmadi 2006 do not
  define it. Should Liu & Zenner 1993 / Zenner et al. 2000 Sec. 6 or the Esderts 1995 thesis be
  requested? (IMDH would be a new method, not SIH.)
- **Q-F9 (E_reviews correction).** Correct E_reviews.md: Morel 2000 is not "rainflow + D-N + Miner"
  (hardening-rule accumulation; rainflow optional for $\tau_{lim}$); the CS 2003 nonlinear rule is printed
  in the paper (Eqs. 10-12); RFB/Weber: the review's critical-plane damage indicator is Robert's CPA,
  not the RFB integral form.

# Dossier E: Susmel & Tovo 2011 (MWCM under VA loading) and the Carpinteri–Spagnoli–Vantadori 2017 review

Date of extraction: 18 December 2026. Repository read only (`/home/user/multiaxial-fatigue`, 54 registered models).
Tags: **[STATED p.X Eq.Y]** = printed in the paper at that page/equation; **[INFERRED]** = my deduction or
computation, not printed. Pages are the journal page numbers (Susmel–Tovo: pdf page 1 = p.1053;
Carpinteri: pdf page 1 = p.1007). Text extracted with `pdftotext`; equations and Table 6 were checked
against page renders.

Scripts (run with `python3 -I <script>`), all in `E_checks/`:

- `susmel_tovo_table6.py`: Eqs (23)–(28) on Table 6, plus a full maximum-variance (MVM) reconstruction.
- `scan_inplane.py`: the tie set of the maximum-variance plane for the tests where $\sigma_{x,a} = 2\tau_{xy,a}$.
- `susmel_tovo_tables_1_4.py`: Tables 1–4 arithmetic (constants, $\rho_{lim}$, S460N calibration, $D_{exp}$ averages).
- `waveform_variance.py`: the $\sqrt{2\,\mathrm{Var}}$ amplitude versus half-range, and its dependence on timing.
- `crossref_q.py` and `crossref/results.json`: DOI lookups (api.crossref.org, generic User-Agent, no personal data).

---

## Part 1. Susmel L., Tovo R. (2011)

"Estimating fatigue damage under variable amplitude multiaxial fatigue loading",
*Fatigue Fract. Engng Mater. Struct.* 34, 1053–1077, doi:10.1111/j.1460-2695.2011.01594.x [STATED p.1053].

### 1.1 Constant-amplitude starting point: MWCM as restated in this paper

- **Critical plane under CA loading** is the plane of maximum shear stress amplitude $\tau_a$. The paper
  uses "the classical definitions (see Ref. [28])" for $\tau_a$, $\sigma_{n,m}$ and $\sigma_{n,a}$ and
  gives no CA shear-amplitude rule of its own [STATED p.1055–1056].
- **Stress ratio** [STATED p.1056 Eq.1], with $0 \le m \le 1$ a material "mean stress sensitivity index"
  [STATED p.1056]:
  $$\rho_{eff} = \frac{m\,\sigma_{n,m} + \sigma_{n,a}}{\tau_a}$$
  - $\rho_{eff} = 0$ in torsion and $1$ in fully reversed uniaxial loading [STATED p.1056].
  - The repository's MWCM (Susmel–Lazzarin 2002) uses $\rho = \sigma_{n,\max}/\tau_a$. That is the
    $m = 1$ case [INFERRED].
- **Modified Wöhler curves**, calibrated on the R = −1 uniaxial ($k$, $\sigma_A$) and torsion
  ($k_0$, $\tau_A$) curves at $N_{Ref}$ [STATED p.1056 Eqs 2–3]:
  $$k_\tau(\rho_{eff}) = (k-k_0)\,\rho_{eff} + k_0, \qquad
    \tau_{A,Ref}(\rho_{eff}) = \Big(\tfrac{\sigma_A}{2} - \tau_A\Big)\rho_{eff} + \tau_A,
    \qquad \rho_{eff} \le \rho_{lim}.$$
- **Cap for large ratios.** For $\rho_{eff} > \rho_{lim}$, both quantities are frozen at their
  $\rho_{lim}$ values [STATED p.1057 Eqs 4–5], with
  $$\rho_{lim} = \frac{\tau_A}{2\tau_A - \sigma_A} \qquad \text{[STATED p.1057 Eq.6]}.$$
  The repository's MWCM docstring says that the 2002 paper applies no cut-off, so this cap is new
  relative to the 2002 source.

### 1.2 VA finite-life method: numbered steps (Fig. 4, p.1061)

1. **Critical plane: maximum variance method (MVM).** The critical plane is "that material plane
   containing the direction, MV, which experiences the maximum variance of the resolved shear stress
   $\tau_{MV}(t)$" [STATED p.1057].
   - The paper defers to Refs [28, 35, 36] for the details, the last being Susmel 2010, *IJF* 32,
     1875–1883, doi:10.1016/j.ijfatigue.2010.05.004 (Crossref). It solves the problem with "an ad hoc
     implemented numerical algorithm based on the so-called gradient ascent method" [STATED p.1064].
   - The search runs over the plane normal and the in-plane direction, three angles in all [INFERRED
     from the definition].
   - **Tie rule:** "there exist, at least, two different directions which experience the maximum
     variance ... the one which has to be used ... is that experiencing the largest value of
     $\bar\rho_{eff}$" [STATED p.1060].
   - The resolved-shear variance is a quadratic form in the stress covariance matrix. Its cost "does not
     depend on the length of the assessed input load history" [STATED p.1057 and p.1072].
2. **Normal stress on the plane, over the period $[0,T]$** [STATED p.1058–1059 Eqs 7–9]:
   $$\bar\sigma_{n,m} = \frac{1}{T}\int_0^T \sigma_n(t)\,dt, \quad
     \bar\sigma_{n,a} = \sqrt{2\,\mathrm{Var}[\sigma_n(t)]}, \quad
     \mathrm{Var}[\sigma_n] = \frac{1}{T}\int_0^T [\sigma_n(t)-\bar\sigma_{n,m}]^2 dt .$$
3. **Shear along MV** [STATED p.1059–1060 Eqs 10–12]:
   $$\bar\tau_m = \frac{1}{T}\int_0^T \tau_{MV}(t)\,dt, \qquad
     \bar\tau_a = \sqrt{2\,\mathrm{Var}[\tau_{MV}(t)]}.$$
   - Eq. 10 is printed as $\bar\tau_{n,m}$, a typographical slip.
   - "If $\tau_{MV}(t)$ varies sinusoidally, then $\bar\tau_a$ is equal to the amplitude of the signal
     itself" [STATED p.1060]. The same is stated for $\sigma_n$ on p.1059.
   - $\bar\tau_m$ is computed but enters no later equation [INFERRED].
4. **VA stress ratio** [STATED p.1060 Eq.13]:
   $$\bar\rho_{eff} = \frac{m\,\bar\sigma_{n,m} + \bar\sigma_{n,a}}{\bar\tau_a}.$$
   - $m$ is estimated from a CA uniaxial curve at R > −1 [STATED p.1060].
   - In the validation set, $m = 1$ for all finite-life materials, because the mean stresses were zero
     or close to zero [STATED p.1064].
5. **Reference curve.** $k_\tau(\bar\rho_{eff})$ and $\tau_{A,Ref}(\bar\rho_{eff})$ follow Eqs 14–17
   [STATED p.1060]. These are Eqs 2–5 with $\bar\rho_{eff}$ substituted, and the same $\rho_{lim}$
   from Eq. 6.
   - The curve is $\tau_a = \tau_{A,Ref}\,(N_{Ref}/N_f)^{1/k_\tau}$ [INFERRED from Fig. 1a; the paper
     prints no explicit life equation].
6. **Counting.** Classical rain-flow [Ref. 43, Matsuishi–Endo 1968] applied to the scalar
   $\tau_{MV}(t)$ only. "Any of the available uniaxial cycle counting methods" is admissible, but
   rain-flow is recommended [STATED p.1057 and p.1060].
   - The normal stress is **not** counted. It enters only through $\bar\rho_{eff}$, once per history
     [STATED p.1060–1061, Fig. 4].
7. **Small cycles: knee point $N_{kp}$ with three options** [STATED p.1062 Fig. 5]:
   - A: constant slope $k_\tau$;
   - B: Haibach $m_\tau = 2k_\tau - 1$ beyond $N_{kp}$ [STATED p.1062 Eqs 21–22], with
     $m_\tau = 2k_\tau(\rho_{lim}) - 1$ for $\bar\rho_{eff} > \rho_{lim}$;
   - C: fatigue limit, so cycles below $\tau_{A,kp}(\bar\rho_{eff})$ are ignored.

   The paper recommends A or B for design, "the latter one being the most adopted" [STATED p.1062].
   - $N_{Ref} = N_{kp} = 2\times10^6$ in all validations [STATED p.1064, Table 2].
8. **Damage.** Palmgren–Miner [STATED p.1061 Eq.18]:
   $$D = \sum_{i=1}^{j} \frac{n_i}{N_{f,i}}.$$
9. **Critical damage and life** [STATED p.1061 Eqs 19–20]:
   $$N_b = \frac{D_{cr}(\bar\rho_{eff})}{D}, \qquad D_{cr}(\bar\rho_{eff}) = d_1\,\bar\rho_{eff} + d_2 .$$
   - $d_1$ and $d_2$ are "material fatigue properties to be determined experimentally". Pure Miner is
     $d_1 = 0$, $d_2 = 1$ [STATED p.1062].
   - Conclusions [STATED p.1075]:
     - $D_{cr} < 0.25$ for long VA histories when it cannot be measured;
     - $D_{cr} < 0.85$ for very short blocks.

### 1.3 VA high-cycle (fatigue-limit) branch

Inputs come from the same MV plane and channels, but amplitudes are taken from extremes rather than
variances, to capture "the most damaging event" [STATED p.1063]:
$$\tilde\tau_a = \tfrac12\Big[\max_t \tau_{MV} - \min_t \tau_{MV}\Big]\ \text{(Eq.23)},\quad
  \tilde\sigma_{n,a} = \tfrac12\Big[\max_t \sigma_n - \min_t \sigma_n\Big]\ \text{(Eq.24)},\quad
  \tilde\sigma_{n,m} = \tfrac12\Big[\max_t \sigma_n + \min_t \sigma_n\Big]\ \text{(Eq.25)}$$
[STATED p.1063–1064].

The ratio and the limit condition are [STATED p.1064 Eqs 26–28]:
$$\tilde\rho_{eff} = \frac{m\tilde\sigma_{n,m}+\tilde\sigma_{n,a}}{\tilde\tau_a},\qquad
  \tilde\tau_{a,eq} = \tilde\tau_a + \Big(\tau_0 - \frac{\sigma_0}{2}\Big)\tilde\rho_{eff} \le \tau_0,\qquad
  \tilde\rho_{eff}\to\rho_{lim} = \frac{\tau_0}{2\tau_0-\sigma_0}\ \text{if}\ \tilde\rho_{eff}>\rho_{lim}.$$

- $\sigma_0$ and $\tau_0$ are fatigue limits. Endurance limits $\sigma_A$, $\tau_A$ replace them when no
  limit exists [STATED p.1063].
- The error index is $(\tilde\tau_{a,eq}-\tau_0)/\tau_0$ [STATED p.1070].

**Consequences for the polygon design note [INFERRED].**

- (a) In the HCF branch (Eqs 23–25), $\tilde\tau_a$, $\tilde\sigma_{n,a}$ and $\tilde\sigma_{n,m}$ are
  extremes of *linear* functionals of the stress. On a polygonal path they are exact from the vertices.
- (b) The **critical plane (MV direction) is defined by a time variance**, and so are the finite-life
  quantities of Eqs 7–12. They depend on the *time parametrisation* of the path, not only on its
  vertices.
  - `waveform_variance.py` shows this for one channel:

    | Waveform | Half-range | $\sqrt{2\mathrm{Var}}$ |
    | --- | --- | --- |
    | sine | 100 | 100 |
    | triangle | 100 | 81.65 |
    | square | 100 | 141.4 |

  - With the same three vertices but a different dwell, $\sqrt{2\mathrm{Var}}$ is 64.9 and the
    time-mean $-35$, against 81.65 and 0.
  - The design note says "Time between vertices does not enter". That holds for this method only if the
    `Paths` sheet records segment durations (or a declared rate convention) and the variance is
    integrated segment by segment. Otherwise MWCM-VA must be skipped.
- (c) In finite life, $\bar\rho_{eff}$ uses variance-based amplitudes while damage uses rain-flow
  amplitudes. For a triangular wave the two differ by a factor 0.816. This is the method as published,
  not a bug, but it makes the finite-life branch waveform-dependent even for in-phase loading.

### 1.4 Data and reproduction tests

**Table 1 (p.1064): static properties and CA calibration curves.** Reference values are net-section
amplitudes extrapolated at $2\times10^6$ cycles.

| Material | Ref. | $\sigma_y$ | $\sigma_{UTS}$ | Loading | R | k | $\sigma_A$ | $\tau_A$ | $T_\sigma$ | $T_\tau$ | $K_t$ | $K_{t,t}$ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 39NiCrMo3 | [52] | 625 | 856 | Axial / Torsion | −1 | 11.5 / 22.9 | 350.6 | 267.0 | 1.099 | 1.091 | 1 | 1 |
| 35NCD16 | [53,54] | 930 | 1070 | Axial / Torsion | −1 | 9.5 / 14.1 | 392.9 | 337.4 | 1.241 | 1.119 | 1 | 1 |
| SAE 1045 (notched) | [56,57] | 380 | 621 | Bending / Torsion | −1 | 6.3 / 12.5 | 188.6 | 156.6 | 1.216 | 1.150 | 1.42 | 1.23 |
| S460N (notched) | [58,59] | 500 | 643 | In-phase / 90° OOP | −1 | 8.8 / 7.8 | 107.3 / 110.6 | 93.7 / 96.6 | 1.431 | – | 2.2 | 1.56 |

**Table 2 (p.1065): MWCM constants.** $a = k-k_0$, $b = k_0$, $\alpha = \sigma_A/2-\tau_A$,
$\beta = \tau_A$, $m = 1$, $N_{Ref} = N_{kp} = 2\times10^6$.

| Material | a | b | α | β | $\rho_{lim}$ | $d_1$ | $d_2$ |
|---|---|---|---|---|---|---|---|
| 39NiCrMo3 | −11.4 | 22.9 | −91.7 | 267 | 1.456 | 0 | 1 |
| 35NCD16 | −4.6 | 14.1 | −140.9 | 337.4 | 1.197 | 0.18 | 0.09 |
| SAE 1045 | −6.2 | 12.5 | −62.3 | 156.6 | 1.257 | 0 | 0.2 |
| S460N | −1.5 | 9.6 | −17.5 | 116.7 | 3.325 | 0 | 0.2 |

`susmel_tovo_tables_1_4.py` reproduces every value from Table 1:

- With Eqs 2, 3 and 6, all four constants and $\rho_{lim}$ match. The only difference is a rounding,
  α = −140.95 against the printed −140.9.
- S460N was calibrated on the in-phase and 90° out-of-phase curves, not on uniaxial and torsion
  [STATED p.1069]. With $m = 1$:
  - in phase: $\tau_a = 107.97$, $\rho = 0.497$;
  - 90° out of phase: $\tau_a = 96.6$, $\rho = 1.145$.

  These match the $\rho$ values printed in Fig. 10a [STATED p.1070]. A linear fit gives a = −1.54,
  b = 9.57, α = −17.55, β = 116.69, and $\rho_{lim} = -\beta/(2\alpha) = 3.325$, matching Table 2.
- These are good unit tests of the calibration route, including calibration from two
  non-standard curves.

**Table 3 (p.1069): 35NCD16, CARLOS-f1/f2 (Morel thesis [53,54]).** $D_{exp}$ is given for three
small-cycle options. The averages are reproduced:

| Loading | Const. k | 2k−1 | FL |
| --- | --- | --- | --- |
| axial | 0.308 | 0.283 | 0.265 |
| torsion | 0.095 | 0.089 | 0.084 |

- The $D_{cr}$ line through the 2k−1 averages, at $\bar\rho_{eff} = 1.06$ and 0, gives $d_1 = 0.183$
  and $d_2 = 0.089$, against the printed 0.18 and 0.09.
- Table 3 rows (σmax/σmin or τmax/τmin, $N_b$, $D_{exp}$):
  - CARLOS-f1 axial: 677/−673; $N_b$ = 126, 99, 82.
  - CARLOS-f2 axial: 677/−673 with $N_b$ = 170; 743/−730 with $N_b$ = 37, 37.
  - CARLOS-f1 torsion: 474.5/−500.5; $N_b$ = 174, 125, 102.
  - CARLOS-f2 torsion: 474.5/−500.5 with $N_b$ = 155; 511/−539 with $N_b$ = 47, 64, 89.
- The spectra themselves are not printed. **The lives cannot be reproduced** without CARLOS lateral and
  Morel's filtering (CARLOS-f1 has 13 568 extrema, CARLOS-f2 46 656) [STATED p.1065].

**Table 4 (p.1069): SAE 1045 notched shaft, "Ag Tractor Bending" history (rebuilt from a Markov matrix
[57]).**

- Bending (±Mb, N·m / $N_b$):
  - 2400 / 11, 11;
  - 2000 / 17, 18;
  - 1800 / 127.
- Torsion (±Mt, N·m / $N_b$):
  - 3200 / 11, 15;
  - 2900 / 26, 23;
  - 2600 / 42, 45.
- The averages are reproduced: bending 0.234, 0.192 and 0.156; torsion 0.210, 0.201 and 0.195.
- The history is not printed, so the lives are not reproducible.

**Figs 7–10 (finite life).** Estimated against experimental blocks, as plots only; no tabulated
predicted lives. Printed $\bar\rho_{eff}$ values:

- 35NCD16 [STATED p.1065 and Fig. 8a p.1067]: axial 1.06, torsion 0, in-phase biaxial 0.762.
- SAE 1045: the text says bending **0.993** (p.1066), Fig. 9a says **0.933** (p.1068). This
  **internal inconsistency** is unresolved.
- SAE 1045 torsion is 0 and in-phase biaxial 0.763.
- S460N in phase 0.497, 90° out of phase 1.145 (Fig. 10a).
- 39NiCrMo3 different-frequency tests: $D_{cr} = 1$ [STATED p.1065].

**Table 5 (p.1070): HCF materials.**

| Material | Ref. | $\sigma_y$ | $\sigma_{UTS}$ | $\sigma_0$ | $\tau_0$ | $\rho_{lim}$ | m |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 25CrMo4 | [60–62] | 660 | – | 340 | 228 | 1.97 | 1.00 |
| 39NiCrMo3 | [52] | 625 | 856 | 367.5 | 265 | 1.63 | 1.00 |
| 34Cr4 (a) | [62,63] | 700 | 795 | 415 | 259 | 2.51 | 0.36 |
| 34Cr4 (b) | [62,63] | 550 | – | 343 | 204 | 3.14 | 0.36 |
| GGG60 | [62,63] | 516 | – | 275 | 249 | 1.12 | 1.00 |
| St35 | [62] | 390 | – | 230 | 130 | 4.33 | 0.29 |
| 30NCD16 | [64] | 1020 | 1880 | 585 | 405 | 1.80 | 1.00 |

- The column assignment for rows with one strength value is from the page layout [INFERRED].
- $\rho_{lim}$ recomputed from Eq. 28 matches every row.

**Table 6 (p.1071): HCF VA short blocks, sinusoids of different frequencies.**

- Notation: λ = $f_x/f_{xy}$; Λ = $f_x/f_y$ [STATED nomenclature p.1054]. All columns not listed are 0.
- Inputs per test:
  - Tests 1–4 (25CrMo4, Figs 11a–d): σx,a / τxy,a / δx,xy / λ are 210/105/0°/0.25, 220/110/0°/2,
    242/121/90°/2 and 196/98/0°/8.
  - Test 5 (25CrMo4, Fig. 11e): σx,a "296/206", τxy,a 102.
  - Test 6 (25CrMo4, Fig. 11f): σx,a 179, τxy,a "165/116".
  - Tests 7–8 (39NiCrMo3, Figs 7a/7b): 259.5/149.8 at λ 0.5, and 266/153.6 at λ 0.33.
  - Test 9 (34Cr4 a): 263/132, λ 4.
  - Tests 10–11 (GGG60): 186/93 at λ 0.25, and 185/93 at λ 4.
  - Tests 12–13 (30NCD16): 285/285 at λ 0.25, and 290/290 at λ 4.
  - Tests 14–16 (biaxial σx = σy, Λ = 2): 34Cr4 (b) 200 ± with mean 244, δx,y 0°; St35 130 with mean
    143, δx,y 0°; St35 140 with mean 154, δx,y 90°.
- Printed outputs ($\tilde\tau_a$ / $\tilde\sigma_{n,a}$ / $\tilde\sigma_{n,m}$ / $\tilde\rho_{eff}$ /
  $\tilde\tau_{a,eq}$ / Error %):

  | Test | Outputs |
  | --- | --- |
  | 1 | 137.1 / 237.5 / 0 / 1.732 / 237.6 / 4.2 |
  | 2 | 130.2 / 245 / 0 / 1.881 / 239.3 / 5.0 |
  | 3 | 143.9 / 269.7 / 0 / 1.874 / 252.6 / 10.8 |
  | 4 | 132.3 / 230.9 / 0 / 1.746 / 233.6 / 2.4 |
  | 5 | 137.52 / 202.45 / 0 / 1.472 / 222.9 / −2.2 |
  | 6 | 158.43 / 143.04 / 0 / 0.903 / 210.8 / −7.5 |
  | 7 | 150 / 259.5 / 0 / 1.730 / 290.6 / 9.6 |
  | 8 | 153.6 / 266 / 0 / 1.732 / 294.3 / 11.1 |
  | 9 | 132 / 263 / 0 / 1.992 / 234.6 / −9.4 |
  | 10 | 121.47 / 210.4 / 0 / 1.732 / 246.0 / −1.2 |
  | 11 | 93 / 185 / 0 / 1.989 / 217.5 / −12.7 |
  | 12 | 285 / 285 / 0 / 1.000 / 397.5 / −1.9 |
  | 13 | 290 / 290 / 0 / 1.000 / 402.5 / −0.6 |
  | 14 | 176.01 / 176.01 / 244 / 1.499 / 224.7 / 10.2 |
  | 15 | 114.4 / 114.4 / 143 / 1.362 / 134.8 / 3.7 |
  | 16 | 123.21 / 123.21 / 154 / 1.362 / 143.6 / 10.5 |

**Reproduction results** (`susmel_tovo_table6.py`):

- **Part A: Eqs 26–28 applied to the tabulated plane quantities.**
  - Tests 1–6 and 9–16 reproduce ρ, $\tilde\tau_{a,eq}$ and Error to the printed digits. Test 4 gives
    233.5 against 233.6.
  - GGG60 (tests 10–11) needs the $\rho_{lim} = 1.117$ cap, so the cap is applied there.
  - **Tests 7–8 (39NiCrMo3) do not cap.** The printed $\tilde\tau_{a,eq}$ = 290.6 and 294.3 need the
    uncapped ρ = 1.730 and 1.732, although $\rho_{lim}$ = 1.631 (Table 5, Eq. 28).
    - With the cap, the values are 282.5 / +6.6 % and 286.1 / +8.0 %.
    - **The table contradicts its own Eq. 28: a strict xfail candidate.**
- **Part B: full MVM from the sinusoidal inputs** (3-angle grid; ties resolved to the largest ρ as
  stated on p.1060).
  - Tests 7, 8, 9, 11, 12, 13, 14 and 15 reproduce the plane quantities. Test 7 gives $\tilde\tau_a$ =
    149.8 against the printed 150.
  - **Tests 1, 2, 3, 4 and 10 have $\sigma_{x,a} = 2\tau_{xy,a}$ exactly.** The resolved-shear variance
    is then *constant* over the whole family of planes containing z [INFERRED analytically:
    $\mathrm{Var}(\theta) = \frac{\sigma_{x,a}^2}{8}\sin^2 2\theta + \frac{\tau_{xy,a}^2}{2}\cos^2 2\theta$
    with uncorrelated channels].
    - The printed values are one member of that continuum: θ = 30° for tests 1 and 10, θ ≈ 15° for
      tests 2, 3 and 4 (`scan_inplane.py`).
    - The stated rule, the largest $\bar\rho$ among maximum-variance directions, instead gives
      ρ = 2.0 (θ = 0), or 2.036 off-plane for tests 2 and 3.
    - The resulting errors are −3.9, −1.2, +3.6, −7.0 and −12.7 %, against the printed
      4.2, 5.0, 10.8, 2.4 and −1.2 %.
    - **The printed numbers depend on where the gradient-ascent algorithm stopped. They are not
      reproducible from the stated rule:** strict xfail, or keep them as a tie-sensitivity
      demonstration.
  - Tests 9 and 11 sit only 0.4 % from that degeneracy (263 against 264, 185 against 186). They are
    sensitive to grid resolution.
- **Part C: test 16 ($\delta_{x,y} = 90°$, Λ = 2).** The printed values are reproduced only if the
  90° phase refers to the period of the *slower* channel. That makes it time-equivalent to the 0° case.
  - Using $\sin(2\omega t - 90°)$ on the fast channel gives 109.37 / 184.6 / ρ = 1.490 instead.
  - The phase convention is therefore **[INFERRED]**: Table 6 does not define it.
- **Tests 5 and 6** ("296/206", "165/116", no λ) are not defined well enough to rebuild. They need the
  original dissertations of Mielke 1980, Kaniut 1983 and Liu 1991.
- **Further inconsistency.** The text says Bernasconi's tests have "λ = fx/fxy ... equal to 1, 2 and 3"
  [STATED p.1064], while Fig. 7 and Table 6 use λ = 0.5 and 0.33. The text uses the inverse ratio.
  - The tests 7–8 footnote says the paths have the shape of Figs 7a/7b "but the amplitude values are
    lower".

**Repository fit [INFERRED].**

- Table 6 is the only part of Susmel–Tovo that gives exact numbers usable as reproduction tests.
- Its histories are **multi-frequency sinusoids, not convex single-loop polygons**. They lie outside the
  first-version polygon scope of the design note and require a sampled general periodic path.
- Usable tests:
  - Tests 9 and 11–15 as strict reproductions (11 is tie-sensitive);
  - test 16 with a declared phase convention;
  - tests 7–8 as strict xfail on $\tilde\tau_{a,eq}$ (the plane values pass);
  - tests 1–4 and 10 as tie-rule xfails.
- No Table 6 test has a polygon path. Kim 2004 and Gates 2017 would be evaluated under MWCM-VA with no
  paper-reproduction anchor.

---

## Part 2. Carpinteri A., Spagnoli A., Vantadori S. (2017)

"A review of multiaxial fatigue criteria for random variable amplitude loads", *FFEMS* 40, 1007–1036,
doi:10.1111/ffe.12619 [STATED p.1007]. **Everything in this part is the review's account, not the
originals.** The review says it makes "No comparisons with the experiments" and no comparison between
criteria [STATED p.1011].

### 2.1 Review Table 1 (p.1011)

The columns are domain, approach (SS static strength, CP critical plane, SI stress invariant, OT other,
IN incremental), fatigue limit or life, mean stress, Gaussian assumption, and damage rule
(LIN/NLIN/NA). This is the transcription:

| Review label [refs] | Dom. | Appr. | Lim/Life | Mean | Gauss | Rule |
|---|---|---|---|---|---|---|
| Macha [52] | Time | SS | Lim | NA | NA | NA |
| Macha [48,65,69] | Time | CP | Both | No | NA | LIN |
| Pitoiset [91–93,180] | Time | CP | Lim | Yes | NA | NA |
| Morel [182] | Time | CP | Life | Yes | NA | LIN |
| Cianetti [38] | Time | CP | Both | NA | NA | LIN |
| Robert [186] | Time | CP | Life | Yes | NA | LIN |
| MWCM [136] | Time | CP | Both | Yes | NA | LIN |
| MMCCM [136–139] | Time | CP | Life | Yes | NA | LIN |
| C-S [142] | Time | CP | Life | No | NA | NLIN |
| Bannantine–Socie [94] | Time | CP | Life | NA | NA | LIN |
| Wang–Brown [113–115] | Time | CP | Life | Yes | NA | LIN |
| Pitoiset [93] | Time | SI | Lim | NA | NA | NA |
| Lambert [195] | Time | SI | Lim | Yes | G | NA |
| PbP [84,133] | Time | SI | Life | Yes | NA | LIN |
| Pitoiset [91–93,180] | Time | OT | Life | NA | NA | NA |
| Meggiolaro [129,130,199] | Time | OT | Life | Yes | NA | LIN |
| Stephanov [200] | Time | IN | Life | Yes | NA | LIN |
| Ottosen [201] | Time | IN | Life | Yes | NA | NA |
| Macha [52] | Freq | SS | Lim | NA | NA | NA |
| Pitoiset [93] | Freq | CP | Lim | NA | G | NA |
| Macha [52,56] | Freq | CP | Life | No | G | LIN |
| C-S [143,187] | Freq | CP | Life | No | G | LIN |
| Sonsino [121] | Freq | CP | Life | NA | NA | LIN |
| Pitoiset [92,93] | Freq | SI | Lim | No | NA | NA |
| PbP [84] | Freq | SI | Life | NA | NA | NA |
| Pitoiset [91–93,180] | Freq | OT | Life | NA | NA | NA |
| Cianetti [38] | Freq | OT | Both | NA | NA | LIN |

Some printed cells differ from the text, for example "Na" and "MWCM [136] Mean Yes". The table is
transcribed as printed. Note that the table credits the frequency-domain C-S method to [143,187], while
the text describes it as [144].

### 2.2 Per-approach account: plane or amplitude rule, counting, and domain

These are the review's descriptions, condensed with page and equation.

- **Macha static-strength equivalent stress [52]** (time and frequency; p.1020 and p.1027).
  - Tresca, von Mises, Beltrami or Galileo equivalent stress of the irregular history.
  - Drawbacks: rotating principal directions are ignored, and the nonlinear transformation destroys the
    PDF, the zero mean and (in frequency) the bandwidth.
- **Macha critical plane [48, 52, 56, 65, 69]** (p.1020–1021 Eqs 42–45; frequency p.1028 Eq. 78).
  - Equivalent stress $\sigma_{eq}(t) = B\,C_{x'}(t) + K\,N(t)$ on a plane.
  - Plane chosen by (i) maximum damage (rain-flow plus linear rule), (ii) maximum
    $\mathrm{Var}[\sigma_{eq}] = c\,C\,c^T$, or (iii) weight-function averaging of principal directions.
  - Fatigue limit: $\max_t \sigma_{eq} = F$ (Eq. 45). Finite life: rain-flow on $\sigma_{eq}(t)$ plus
    linear accumulation.
  - Frequency domain: equivalent PSD $G_{eq} = c\,G\,c^T$ and a uniaxial spectral method.
  - The variance method is "not recommended" for components with different probability distributions
    [STATED p.1028].
- **Pitoiset modified Matake [91–93, 180]** (time p.1021 Eq. 46; frequency p.1027–1028 Eqs 76–77).
  - $E[\|C\|] + \alpha(N_m + E[N_a]) \le \beta$, with $\alpha = 2\tau_{-1}/\sigma_{-1} - 1$ and
    $\beta = \tau_{-1}$.
  - $\|C\|$ is the minimum-circumscribed-circle radius of the shear path (Papadopoulos [181]).
  - Plane maximises $E[\|C\|]$. Zero-mean stress; 50 % probability for $N_0$ repetitions of a
    finite random block.
  - Frequency domain: plane of largest shear variance, Davenport extreme-value formula.
- **Morel 2000 [182]** (time; p.1021–1022 Eqs 47–48).
  - Plane maximises $T_{\sigma rms}(\varphi,\vartheta) = \sqrt{\int_0^{2\pi} T_{rms}^2\,d\psi}$, where
    $T_{rms}$ is the standard deviation of the resolved shear stress.
  - Rain-flow on the resolved shear $T(t)$. For each reversal: $T_a$, $\sigma_{H,a}$, $\sigma_{H,m}$,
    and the mesoscopic limit $\tau_{lim,i}$ (Eq. 48, with a phase coefficient H). The mean of
    $\tau_{lim,i}$ is used.
  - Damage per reversal from a $D_i$–N curve, then Miner. Mean stress included.
  - The review does not state on which direction ψ $T(t)$ is resolved for counting.
- **Braccesi et al. 2015 [38]** (time; p.1022 Eqs 49–51). Not by the Dang Van or Papadopoulos authors.
  - Extension of the Dang Van / Papadopoulos mesoscopic approach:
    $\sqrt{\widehat{T_a^2}} + \alpha\,\sigma_{H,\max} \le \beta$, with
    $\alpha = 3\tau_{-1}/\sigma_{-1} - \sqrt3$ and $\beta = \tau_{-1}$.
  - $\widehat{T_a^2}$ is an average of $T_a^2$ over all planes and directions (Eq. 50).
  - Finite life: rain-flow on $\sigma_H(t)$, with $T_a$ read at the times of each counted reversal,
    then S-N and a linear rule.
- **Robert [186] = Weber, Carmet, Kenmeugne, Robert 1999, ESIS 25** (time; p.1022 Eqs 52–54).
  - Counting variable: normal stress N(t) on each plane, by rain-flow.
  - Per reversal, $D_{n,i} = C_{a,i} + \alpha(N)N_{a,i} + \beta(N)N_{m,i}$, then
    $D_n = \max_i D_{n,i}/\theta(N)$. Critical plane: $\max_n D_n$. Miner on that plane.
- **MWCM [136]** (time; p.1022–1023 Eq. 55).
  - Consistent with Part 1 above: MVM plane; integral mean and variance amplitudes for finite life;
    "algebraic" definitions for infinite life; rain-flow on $T_{MV}$; $D_{cr}$ depends on ρ.
- **MMCCM [137–139]** (time; p.1023).
  - Plane from maximum variance of the resolved shear strain $\gamma_{MV}$; ρ computed with m = 1.
  - Rain-flow on $\gamma_{MV}$, Miner with an experimental critical damage.
- **C-S [142] = Carpinteri–Spagnoli–Vantadori 2003** (time; p.1023–1024 Eqs 56–60).
  - Plane from averaged principal directions plus the off-angle δ (Eq. 56), valid for
    $1/\sqrt3 \le \tau_{-1}/\sigma_{-1} \le 1$.
  - Counting variable: the scalar N(t), by rain-flow on its peak-valley sequence. C(t) is reduced at the
    same instants, "preserving maximum values of the shear stress amplitude".
  - $\sigma_{eq,a,z} = \sqrt{N_{\max,z}^2 + (\sigma_{-1}/\tau_{-1})^2 C_{a,z}^2}$ (Eq. 60), with a
    **nonlinear** damage rule [153].
  - The CA versions are 2001 [187] (Eq. 57) and the simplified 2011 [188] (Eqs 58–59, with $N_{a,eq}$
    and $\sigma_u$).
  - Frequency domain [144] (p.1028–1029 Eqs 79–82): averaged directions from Davenport extremes and
    maximum variance; $S_{eq} = S_{ww} + (\sigma_{-1}/\tau_{-1})^2 S_{vw,vw}$.
- **Bannantine–Socie [94]** (time; p.1024).
  - Per plane, rain-flow on the normal *or* shear strain (by dominant crack mode). Fatemi–Socie damage
    model originally; Miner.
  - Critical plane: maximum damage.
- **Wang–Brown [113–115]** (time; p.1024–1025 Eqs 61–64).
  - Multiaxial rain-flow-like counting on an ideal (Mises) strain.
  - Per reversal: $\hat\varepsilon_{eq,i} = (\gamma_{\max} + S\varepsilon_n^*)/(1+\nu_{eff}+S(1-\nu_{eff}))$
    (Eqs 61–62). $\varepsilon_n^*$ is the normal-strain excursion within the reversal (Eq. 63).
  - Plane ties broken by the largest $\varepsilon_n^*$. Life from the Manson–Coffin law with a mean
    $N_m$ (Eq. 64); Miner.
- **Pitoiset modified Crossland [93]** (time; p.1025 Eq. 65; frequency [92,93] p.1029–1030 Eq. 83).
  - $\sqrt{J_{2,a}} + \alpha\,\mathrm{Max}[\sigma_H] \le \beta$, with
    $\sqrt{J_{2,a}} = \mathrm{Max}[(\sigma_{vm}(t)-\hat\sigma_{vm})/\sqrt3]$.
  - Zero mean; 50 % probability.
- **Lambert–Pagnacco–Khalij 2010 [195]** (time; p.1025 Eqs 66–68).
  - Probabilistic Sines criterion for Gaussian loads with non-zero mean.
  - $\sqrt{\mathfrak J_{2,a}}$ by the prismatic-hull method; Gumbel PDF; survival probability.
- **PbP [84, 133]** (time; p.1025–1026 Eqs 69–71; frequency p.1030 Eq. 84).
  - Ilyushin 5-D deviatoric space, rotated to diagonalise the covariance. Rain-flow on each of the five
    projections; $\sigma_{H,\max}$ per cycle.
  - Reference curve interpolated with $\rho_{ref}$ (Eq. 70); damage combined quadratically (Eq. 71).
- **Pitoiset multiaxial rain-flow [91–93, 180]** (Beste et al. [198]) (time p.1026; frequency p.1030).
  - Maximise damage over unit coefficient vectors c of $\sigma_{eq} = c\cdot\sigma$, with rain-flow on
    each.
- **Meggiolaro [124, 129, 130, 199]** (time; p.1026).
  - Modified Wang–Brown in a 5-D stress or strain space, with MCE/MCC/prismatic-hull/moment-of-inertia
    amplitudes.
  - Multiaxial racetrack filter [130].
- **Stephanov [200] and Ottosen [201]** (time, incremental; p.1026–1027 Eqs 72–75).
  - No cycle counting: damage accumulates along the stress trajectory.
  - Ottosen uses a moving endurance surface with $f = (\sigma_{eff} + A I_1 - \sigma_{oe})/\sigma_{oe}$,
    $d\alpha = C(s-\alpha)\,df$ and $dD = K e^{Lf} df$, with 5 constants. Variant: Brighenti et al.
    2012 [202].
- **Pitoiset equivalent von Mises PSD [91–93, 180]** (frequency; p.1030 Eqs 85–86).
  - It implies $k_\sigma = k_\tau$ and $\sigma_{-1}/\tau_{-1} = \sqrt3$ [STATED p.1030, citing
    Benasciutti].
- **Sonsino [121] = Nguyen, Bacher-Höchst, Sonsino 2011** (frequency; p.1029).
  - Brittle: maximum-normal-stress plane damage. Semi-ductile: Mises-combined plane.
  - Ductile: effective equivalent stress hypothesis, i.e. the arithmetic mean of plane damage sums.
  - Haibach slope $k' = 2k - i$. Allowable $D_{al}$ = 0.3 (unwelded) or 0.5 (welded).

### 2.3 Cross-reference to the 54 registered repository models

Classes:

- **A:** the review names a VA/random formulation by the criterion's own author(s), or a co-author.
- **B:** the review names a VA extension by third parties only. Under the maintainer's rule this does
  **not** qualify.
- **C:** the criterion is not mentioned, or mentioned without any VA formulation.

DOIs are from Crossref (`crossref/results.json`) unless the review printed one.

| Repo key | Class | Review's pointer (to obtain and read) | Notes |
|---|---|---|---|
| MWCM | **A** | Susmel & Tovo 2011, 10.1111/j.1460-2695.2011.01594.x (**in hand, Part 1**). Also Susmel 2014 IJF 67:38, 10.1016/j.ijfatigue.2013.12.001 (weldments, CA+VA). MVM: Susmel 2010, 10.1016/j.ijfatigue.2010.05.004; Susmel–Tovo–Benasciutti 2009, 10.1111/j.1460-2695.2009.01349.x | Repo implements the 2002 HCF form. The 2011 VA form adds m, a $\rho_{lim}$ cap and an MVM plane, plus the finite-life $k_\tau$ and $D_{cr}$ |
| MMCCM | **A** | Wang & Susmel 2016 IJF 83:135, 10.1016/j.ijfatigue.2015.10.005 (**already the repo's source**; the review says it covers VA). Also Wang & Susmel 2015 FIS 9:345, 10.3221/igf-esis.33.38, and 2016 FIS 10:241, 10.3221/igf-esis.37.32 | VA: $\gamma_{MV}$ variance plane, rain-flow on $\gamma_{MV}$, experimental $D_{cr}$ |
| PBP | **A** | Cristofori, Susmel, Tovo 2008, 10.1016/j.ijfatigue.2007.11.006 (repo's source; the review gives it as a time-domain VA method). Frequency: Cristofori, Benasciutti, Tovo 2011, 10.1016/j.ijfatigue.2011.01.013 | Repo is "harmonic CA scope"; the source defines VA (rain-flow per projection). Covariance depends on timing |
| CARSPA | **A** | Carpinteri, Spagnoli, Vantadori 2003, 10.1046/j.1460-2695.2003.00620.x (random, time). Frequency: 2014, 10.1016/j.ijfatigue.2014.01.008. Overview: 2013, 10.1111/ffe.12037. Simplified CA: 2011, 10.1016/j.ijfatigue.2011.01.004 | Repo is the 2001 CA form (10.1016/s0142-1123(00)00075-x). The 2003 random method uses rain-flow on N(t) and a nonlinear damage rule [153] that the review does not detail |
| MOREL | **A** | Morel 2000, IJF 22:101–119, 10.1016/s0142-1123(99)00118-8 | Repo is Morel 1998 CA. VA: $T_{rms}$ plane, rain-flow on T(t), Miner. Validation data: Morel & Ranganathan 2004, 10.1520/jai19047 |
| RFB | **A?** | Weber, Carmet, Kenmeugne, Robert 1999, ESIS 25:218–231, 10.1016/s1566-1369(99)80017-x | Robert is a co-author. The review describes a critical-plane damage indicator, not the 1994 integral form: verify it is the same criterion family |
| FS | **A** | Bannantine & Socie 1992, ASTM STP 1122:249–275, 10.1520/stp24163s | Socie is a co-author of FS. Per-plane rain-flow on strain plus FS damage plus Miner |
| OTT | **A** | Ottosen, Stenström, Ristinmaa 2008, IJF 30:996–1006, 10.1016/j.ijfatigue.2007.08.009 | Incremental: natively any history. The repo OTT is an archived proportional reduction |
| TVEIT2025 | (A) | Same Ottosen 2008 lineage | **Do not touch** (other contributor) |
| MATAKE | B | Pitoiset, Rychlik, Preumont 2001, 10.1046/j.1460-2695.2001.00394.x; Pitoiset & Preumont 2000, 10.1016/s0142-1123(00)00038-4; [91], [180] (no DOI) | Zero mean, MCC $E\|C\|$; not by Matake |
| CROSSLAND | B | Pitoiset et al. 2001 (as above); Pitoiset & Preumont 2000 | $\sqrt{J_{2,a}} = \max(\sigma_{vm} - \hat\sigma_{vm})/\sqrt3$, zero mean |
| SINES | B | Lambert, Pagnacco, Khalij 2010, 10.1016/j.ijfatigue.2009.09.007 | Probabilistic, Gaussian; not Sines' |
| DANGVAN | B | Braccesi et al. 2015, 10.1016/j.ijfatigue.2015.01.003; Morel 2000 extends the same mesoscopic approach | Not by Dang Van |
| PAPADOPOULOS | B | Braccesi 2015; Morel 2000 (Morel is not Papadopoulos). Papadopoulos 1998, 10.1046/j.1460-2695.1998.00459.x (CA shear amplitude; already uploaded) | The 1998 paper defines MCC for general CA paths, not VA counting [INFERRED from title and review] |
| SWT | B | Bannantine–Socie 1992 uses SWT as the Mode-I damage model | Not by Smith, Watson and Topper |
| MKBM | B | Wang & Brown 1996 parts 1 and 2: 10.1115/1.2806821 and 10.1115/1.2806822 (**both already uploaded**); Meggiolaro & de Castro 2012 part II, 10.1016/j.ijfatigue.2011.10.012 (**uploaded**) | Brown co-authored KBM, but MKBM is Li's modification: undefined for VA |
| SIH | C? | Zenner-group VA papers are listed in the introduction only, with no method described: Pötter, Yousefi, Zenner 2000, ASTM STP 1387:157, 10.1520/stp13503s; Ahmadi & Zenner 2006, IJF 28:954, 10.1016/j.ijfatigue.2005.09.015 | Must be read to know whether they define SIH for VA |
| EK | C | Ellyin refs [15–18] in the introduction only. The energy criteria for random loading are Łagoda & Macha 2000, 10.1520/stp13504s, and Macha & Sonsino 1999, 10.1046/j.1460-2695.1999.00220.x (third party) | No EK VA rule |
| KHALIJ | C | Lambert–Pagnacco–Khalij 2010 shares authors but is a Sines-type model | No VA rule for the Gough/Nishihara–Kawamoto form |
| BOLCHOUN | C | Bolchoun, Kaufmann, Sonsino 2015, 10.3221/igf-esis.33.30 (non-proportionality measures, introduction only) | No VA rule |
| GAM | C | Prismatic hull [28] and MRH [189] are CA amplitude definitions | No VA rule |
| GOLOS | C | Only Ellyin & Golos 1988 in the introduction | – |
| MMP, PI | C | Papuga appears only in Niesłony et al. 2012 (broad-band PSD) | – |
| FIN, MCD, MGSE_YU, MGSE_ZHU, MSWT, LIU2021, LI, GSE, GSA, NINIC, MWHS, LIU2025, ZHANGYAO, KUJAWSKI2021, BP, CAIM, SWTD, WANG2018, WANG2022, KAKUNO, MATSUBARA, PDS_SWT, PDS_FS, VHN, COIN, MMMH, MDC, SSF, VSE, LIUMAHADEVAN | C | Not mentioned in the review | Absence from a review is not proof that no VA formulation exists [INFERRED] |

Review methods with **no** repository model:

- Macha variance and damage-accumulation planes (Macha 1989, 10.1002/mawe.19890200509; Łagoda, Macha,
  Niesłony 2005, 10.1111/j.1460-2695.2005.00877.x; Macha & Niesłony 2012, 10.1016/j.ijfatigue.2011.03.001);
- Wang–Brown (uploaded);
- Meggiolaro modified Wang–Brown (uploaded);
- Stephanov 1993, 10.1016/0142-1123(93)90258-r;
- Sonsino EESH / Nguyen 2011, 10.1002/mawe.201100851;
- the Pitoiset multiaxial rain-flow;
- the Cianetti/Braccesi methods.

### 2.4 Papers still needed (the originals, to implement from source)

Listed by priority for the repository [INFERRED priority]:

1. **Morel 2000**, IJF 22:101–119, doi:10.1016/s0142-1123(99)00118-8 (MOREL, VA).
2. **Carpinteri–Spagnoli–Vantadori 2003**, FFEMS 26:515–522, doi:10.1046/j.1460-2695.2003.00620.x
   (CARSPA random). Also its nonlinear damage rule, ref [153] (Čačko 1992), whose citation is truncated
   in the extraction and must be checked in the printed list.
3. **Bannantine & Socie 1992**, ASTM STP 1122:249–275, doi:10.1520/stp24163s (FS VA).
4. **Weber, Carmet, Kenmeugne, Robert 1999**, ESIS 25:218–231, doi:10.1016/s1566-1369(99)80017-x (RFB
   lineage: check).
5. **Susmel 2010**, IJF 32:1875–1883, doi:10.1016/j.ijfatigue.2010.05.004 (MVM algorithm; the tie
   handling in practice).
6. **Wang & Susmel 2015**, FIS 9:345, doi:10.3221/igf-esis.33.38, and **2016**, FIS 10:241,
   doi:10.3221/igf-esis.37.32 (MMCCM VA validation data; open access).
7. **Cristofori, Benasciutti, Tovo 2011**, doi:10.1016/j.ijfatigue.2011.01.013 (PbP spectral; only if
   frequency-domain input is wanted).
8. **Zenner group:** Pötter, Yousefi, Zenner 2000, doi:10.1520/stp13503s, and Ahmadi & Zenner 2006,
   doi:10.1016/j.ijfatigue.2005.09.015. These decide whether SIH has an authors' VA definition.
9. **Ottosen 2008**, doi:10.1016/j.ijfatigue.2007.08.009, only if OTT is revived.
10. **For Table 6 tests 5–6 only:** Mielke 1980, Kaniut 1983 and Liu 1991 (RWTH and TU Clausthal
    dissertations; no DOI).

Already in the upload set: Wang–Brown 1996 parts 1 and 2, Meggiolaro–de Castro 2012 parts I and II,
Papadopoulos 1998, Langlais 2003, and Bernasconi–Papadopoulos 2005. Bernasconi, Foletti, Papadopoulos
2008 is doi:10.1016/j.ijfatigue.2007.10.003 (data for tests 7–8); it was not checked whether it is
uploaded.

### 2.5 Open questions for the maintainer

1. **MVM and timing.** Should a polygon carry vertex times? Without them, MWCM-VA, MMCCM-VA, PbP and
   Morel 2000 (all variance-based planes) are undefined on polygons and must be skipped.
2. **Which MWCM to offer on non-harmonic paths?**
   - The 2011 HCF branch: MVM plane, half-ranges, m, and the $\rho_{lim}$ cap.
   - Or the 2011 finite-life branch: $\sqrt{2\mathrm{Var}}$ for ρ, rain-flow on $\tau_{MV}$, Haibach
     option B, $D_{cr}(\rho)$ with $d_1$, $d_2$ that are unavailable for most materials.
   - Both differ from the repository's 2002 form, which has no cap.
3. **Table 6 as tests.** Accept strict xfails for:
   - tests 7–8 (no cap, contradicting Eq. 28);
   - tests 1–4 and 10 (a flat-variance tie, where the printed values are not reproducible from the
     stated tie rule).
   Also declare the phase convention for test 16, since its δ refers to the slower channel [INFERRED].
4. **Third-party extensions (class B).** Confirm that MATAKE, CROSSLAND, SINES, DANGVAN, PAPADOPOULOS
   and SWT are therefore skipped on non-harmonic paths.
5. **RFB versus Weber et al. 1999.** Is the 1999 chapter an extension of RFB (1994), or a different
   criterion?

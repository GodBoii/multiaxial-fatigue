# Dossier D: path / multiaxial cycle counting (Langlais 2003, Dong 2010, Anes 2014, Bibbo 2022)

Prepared 18 Dec 2026 for the arbitrary-periodic-loading design (`docs/research/arbitrary-periodic-loading.md`).
Read-only work: nothing in the repository was changed.

Tags: **[STATED p.X Eq.Y]** means the paper says it; **[INFERRED]** means my reading or my computation.
The paper's own words are kept short. Where a paper is silent, I say so and do not fill the gap.

Reproduction scripts and their outputs are in `D_checks/`:

| Script | Output | What it checks |
|---|---|---|
| `langlais2003.py` | `langlais2003.out` | Langlais Algorithms 1-3 on Fig. 2 and Fig. 3, stack states Eqs. (1)-(17) |
| `pdmr.py` | (library) | PDMR on a piecewise-linear path in N dimensions, with exact projected turning points |
| `dong2010.py` | `dong2010.out` | ASTM example (Table 2), random comparison with 1-D rainflow, Paths I and J (Table 3), Eqs. (10)-(12) and (15) |
| `dong2010_wb.py`, `dong2010_wscan.py` | `.out` | Wang-Brown example (Fig. 12, Table 4), digitised from the figure; shear-weight scan; dependence on the start vertex |
| `anes2014.py`, `anes2014_refit.py` | `.out` | Tables 5-8 from Table 4; Eq. (31) against Table 9; case 6 (434 MPa); Table 10 lives |
| `mcc.py`, `bibbo2022.py` | `bibbo2022.out` | Bibbo proposed method (Figs. 5 and 6, Eqs. (3)-(5)) and their Langlais variant (Fig. 4 with Eq. (6)) on the Table 1 signal |

Run with `/home/user/multiaxial-fatigue/.venv/bin/python <script>`, from inside `D_checks`. They need numpy and scipy.

---

## 1. Langlais, Vogel & Chase (2003) *Multiaxial cycle counting for critical plane methods*, IJF 25:641-647, doi 10.1016/S0142-1123(02)00148-2

### 1.1 Method

**Framework [STATED p.642].** The critical-plane analysis has these steps:

1. "transform the state of stress and strain to a coordinate system on the candidate plane";
2. "count cycles on that plane";
3. "assess the damage caused by each cycle using the damage model of choice";
4. "sum the damage for all cycles counted on a single plane".

These steps are repeated on every plane. "The plane sustaining the maximum amount of damage is the critical plane." The counting is therefore **per plane** on the critical plane, not in an equivalent space.

**What is counted [STATED p.643].** The method "still rainflow counts a single variable", the *counting channel*. All other quantities are *auxiliary channels*. The paper's examples:

- count the shear strain on the plane;
- carry the normal stress as an auxiliary channel;
- use the damage model $P = P(\Delta\gamma, \sigma^{max})$ (p.643, p.646).

The paper does not say how to make a scalar counting channel from the two-component shear vector on a general plane. In its examples it counts "for the plane aligned with the material coordinates" (p.646) on thin-walled tubes, where the shear is one component [STATED]. On a general plane this is a gap [INFERRED]. Bibbo 2022 (p.9 and p.13) reports that Langlais "can fail" when two shear components act.

**Base algorithm.** Algorithm 1 (p.642) is the 3-point stack rainflow of Downing and Socie. "this particular algorithm requires the history be rearranged to begin with the largest absolute peak or valley" [STATED p.642]. It uses:

$$X = |\mathrm{stk}_i(j)-\mathrm{stk}_{i-1}(j)|,\quad Y=|\mathrm{stk}_{i-1}(j)-\mathrm{stk}_{i-2}(j)|$$

with "while $X\ge Y$ ... Range $Y$ is a completed cycle; compute damage; Remove $\mathrm{stk}_{i-1}$ and $\mathrm{stk}_{i-2}$" (lines 12-16). Every $Y$ is counted as a full cycle, and no half cycles are defined [STATED by omission; the rearrangement precondition makes this consistent].

**Multiaxial modification [STATED p.643].** A point is discarded for one of two reasons:

1. it does not reverse the counting channel;
2. it closes a cycle.

Before a point is discarded, its auxiliary information is transferred. Each stack entry carries a maximum and a minimum for every auxiliary channel, both initialised to the sampled value.

- **Algorithm 2** (insert between lines 6 and 7, non-reversal) [STATED]:
  $$\mathrm{stk}_{i-2}(j^{max})=\max(\mathrm{stk}_{i-2}(j^{max}),\mathrm{stk}_{i-1}(j^{max})),\qquad \mathrm{stk}_{i-2}(j^{min})=\min(\cdot)$$
- **Algorithm 3** (insert between lines 15 and 16, cycle completed) [STATED]:
  $$\mathrm{stk}_{i-3}(j^{max})=\max(\mathrm{stk}_{i-3},\mathrm{stk}_{i-2},\mathrm{stk}_{i-1})(j^{max}),\qquad \text{and min likewise.}$$
- Principle [STATED p.643]: "the minimum and maximum of the preceding sample ... becomes the minimum and maximum of that sample and those being discarded."

**Cycle quantities.**

- The counted range is $Y$ on the counting channel.
- The cycle's auxiliary maximum is the largest $\sigma^{max}$ of the two stack entries that form the cycle [STATED p.644, steps 5 and 4: "The maximum stress for the cycle is the largest value of σmax in stk0 or stk1"].
- The minima are carried the same way. The paper never forms an auxiliary **mean** or **amplitude**. A mean of $(\max+\min)/2$ would be [INFERRED].
- Damage per cycle comes from the damage model and is summed per plane (step 4 above). The paper names neither a life law nor a Miner constant: it says only "sum the damage".

### 1.2 Scope

- Strain-life critical-plane analysis ("Based on the strain-life approach", Abstract) on stress and strain channels [STATED].
- Variable amplitude, non-proportional histories. The data are the Itoh et al. LCF tube paths [STATED p.645-646].
- Periodic and closed paths: nothing beyond the rearrangement precondition. Closing the rearranged history by appending the start point is [INFERRED].

**Polygonal or periodic history [INFERRED].** If the counting and auxiliary channels are linear in stress, as plane stress or strain components are for an elastic polygon:

- counting-channel reversals and auxiliary extrema both fall on vertices, so the vertex list is an exact input;
- on a convex single-loop polygon, after rearrangement to the largest absolute peak, there is one cycle per period, and the auxiliary extrema are the period extrema.

### 1.3 Reproductions

**Fig. 2 and Fig. 3 worked examples (pp.644-645): REPRODUCED.** See `langlais2003.out`.

- **Fig. 2.** Samples $(\varepsilon[\mu\varepsilon],\sigma[\text{MPa}])$ = (2000,245), (3000,378), (4500,294), (1500,134). The cycle 2000-4500 is counted ($\Delta\varepsilon=2500$) with $\sigma^{max}=378$. Matches step 5.
- **Fig. 3.** Samples (2000,203), (4500,294), (3500,356), (5000,254), (1500,192).
  - Small cycle $\Delta\varepsilon=1000$, $\sigma^{max}=356$.
  - Stack after Algorithm 3: stk1=(5000,254,254), stk0=(2000,356,203). This is Eqs. (13)-(14).
  - Large cycle $\Delta\varepsilon=3000$, $\sigma^{max}=356$ (Eqs. (15)-(17)).
  - A uniaxial counter would give 254 (p.645). Matches.

**Suspected misprints**, each with the evidence from the worked examples:

- **Algorithm 1, line 6** prints `(New − stk_i(j))(stk_i(j) − stk_i(j)) >= 0`. The second factor is always 0, so every point would be popped. It must be $(\mathrm{stk}_i-\mathrm{stk}_{i-1})$ [INFERRED; required to reproduce Eqs. (1)-(8)].
- **Algorithm 2** uses indices $i-2 \leftarrow (i-2, i-1)$. In the worked example (p.644 step 3), the popped top sample (sample 1) is merged into its predecessor, sample 0 ("The maximum stress of sample 0 (stk0) is assigned the maximum value of the stress at samples 0 and 1"). With the stack [stk0, stk1] there is no $\mathrm{stk}_{i-2}$. The printed indices are off by one; the example and Bibbo 2022 Fig. 4 both use $i-1 \leftarrow (i, i-1)$.
- **Eq. (7)** prints `stk1 = (ε = 1500, …)`. It should be 4500 (sample 2, Eq. (4)).
- **Step 5** prints "stk0 – stk1 – stk3". It should be stk2.
- **Eq. (11)** labels the entry (4500,294) as `stk0`. It should be stk1.
- **Algorithm 3 when len(stk) = 3.** $\mathrm{stk}_{i-3}$ does not exist, and that is the case in the Fig. 2 example. Langlais is silent on it. Bibbo et al. 2022 (p.5) "assumed to be an error by Langlais" and skip the merge when len(stk) = 3.

**Table 1 (p.644), Itoh paths 01-12: NOT REPRODUCIBLE.**

- The table gives $\Delta\gamma/2$ and $\sigma_{max}$ for the uniaxial and multiaxial counters. Path 01 is 6914 µε, uniaxial 0, multiaxial 474 MPa.
- The histories exist only as Figs. 4-5 (sampled curves with no data table).
- The paper states the check it uses (p.646): the largest cycle spans the whole record, so its correct $\sigma_{max}$ is the maximum axial stress of the record.
- This could only become a figure-digitisation test.

### 1.4 Relation to Wang-Brown / Meggiolaro-Castro, as the authors state it

- [STATED p.641] "Wang and Brown [12] published a cycle counting method ... counts cycles of relative equivalent strain, where a cycle is defined by a zero to maximum increase in the relative equivalent strain."
- [STATED p.641] "Brown et al. [14] put forward a new integral definition of mean stress."
- The paper makes no comparison with WB, and it predates Meggiolaro-Castro.

---

## 2. Dong, Wei & Hong (2010) *A path-dependent cycle counting method for variable-amplitude multi-axial loading* (PDMR), IJF 32:720-734, doi 10.1016/j.ijfatigue.2009.10.010

### 2.1 Method

**Space and metric [STATED p.722-723, Eq. (1)].** The components are mapped to the plane $\sigma_s$ - $\sqrt{\beta}\,\tau_s$, built from traction structural stresses on a hypothetical crack plane (normal and in-plane shear). Equivalent-space counting is done on that plane's components: one plane (the weld-toe crack plane), not a search over planes. In 3-D the space is $(\sigma_s,\sqrt{\beta_{III}}\tau_s,\sqrt{\beta_{II}}\tau_{z'})$ (p.723-724):

$$\Delta S_e^{(i)}=\int_i dS_e=\int\sqrt{(d\sigma)^2+\beta(d\tau)^2}\quad(1);\qquad dS_e=\sqrt{(d\sigma)^2+\beta_{II}(d\tau_{II})^2+\beta_{III}(d\tau_{III})^2}\quad(6).$$

- "the identical procedure can be used ... with respect to the three principle stresses derived from a full stress tensor, except that ... $\beta_{II}$ and $\beta_{III}$ can be set as unity or rephrased accordingly" [STATED p.724].
- $\beta$: "$\sqrt\beta = \Delta\sigma_s(N)/\Delta\tau_s(N)$" (Eq. (16), p.731).
- "$\beta$ ranges from about 2 to about 4 for steel and aluminum alloy weldments ... $\beta=3$ is used throughout" (p.731). Also $\beta_{II}=\beta_{III}=3$ (p.725).

**Steps [STATED p.723, Sec. 3.1, quoted in short].**

1. Map $\sigma_s(t)$ and $\tau_s(t)$ onto the $\sigma_s$-$\sqrt\beta\tau_s$ plane: a path from P ($t_1$) to Q ($t_n$).
2. Search the maximum distance from P "while maintaining monotonic increase in distance until Point R is reached".
   - R is a local maximum, the *turning point* (TP).
   - R\* is the *projected turning point* (PTP), "obtained by the intersection between the load path and an arc with a radius of length P–R centered at P".
   - The search continues from R\* to Q.
   - The maximum distance $\Delta\sigma_e^{(1)}$ is |PQ|.
3. The half cycle consists of the segments PR, RR\* and R\*Q. RR\* is "a virtual load path", "a circular virtual path (the dashed arc line), which can be approximated, for simplicity in this discussion, by the straight line connecting R and R*" (p.722).
4. Record the reference range $\Delta\sigma_e^{(1)}=|PQ|$ and the path length $\Delta S_e^{(1)} = PR + RR^* + R^*Q$ for this **half cycle**.
5. Repeat on the remaining segment R-R\*: its range is |RR\*| and its path length is the real path R→R\*.
6. Repeat "until all paths have been counted and counted only once".
7. Record the reference ranges, the path lengths and the numbers of half cycles.

How the starting P of a general history is chosen comes from the ASTM example [STATED p.726 step (1)]: "Find the maximum range within the entire load history, ... D–G". The history is then "segmented into three data blocks" (before D, the D-G excursion E-F-E\*, and after G), and each block is treated again.

My algorithm [INFERRED from steps (1)-(4) of Sec. 4.1.1 and Table 4]:

- in every block, take the pair of points at maximum distance;
- the earlier point is the reference P;
- count recursively the part before P, each R…R\* excursion and the part after Q;
- break ties by the earliest P, then the earliest Q (this tie rule is needed to reproduce Path I).

**Closed blocks [STATED p.726-727].** A "unit load block is a closed load locus in stress or strain space", which is repeated. Results per block are multiplied by the number of repeats. The paper does not say where a closed block starts [see Q-D4].

**Damage [STATED].**

- "The path length parameter $\Delta S_e^{(i)}$ can be referred to as the path-dependent effective stress range for ith half cycle" (p.723). It is the fatigue parameter: the S-N abscissa "Eff. SS Range" in Figs. 15-18.
- S-N law: $\Delta\sigma=C_w N_f^{-1/h_w}$ (Eq. (2)).
- Miner's rule with $D=1$ (p.732).
- Equivalent range for plotting variable-amplitude data: $\Delta S_{eq}=\left(\frac{1}{N_R}\sum_i n_i\Delta s_i^m\right)^{1/m}$ (Eq. (17), p.733).
- That each half cycle counts $n=0.5$ is [INFERRED from Tables 1-4 "Cycle counted 0.5"].
- **Mean stress.** No treatment. The derivation assumes "that mean stress and stress triaxiality do not significantly affect fatigue damage" (p.724).

**Sinusoidal closed form [STATED p.728, Eqs. (9)-(15)].** The load is $\sigma_s=\sigma_{s,0}\sin(2\pi f\theta+\delta_\sigma)$, $\tau_s=\tau_{s,0}\sin(2\pi f\theta+\delta_\tau)$. The ellipse semi-axes A and B (Eqs. (10)-(11)) are written with $\beta=3$ already substituted ("$3\tau_{s,0}^2$"), and:

- $D=\sqrt{A^2+B^2}=\sqrt{\sigma_{s,0}^2+(\sqrt\beta\tau_{s,0})^2}$ (12);
- $\Delta S_e^{Gough}=2D^2/A$ for $\delta\ne n\pi$, $2D$ for $\delta=n\pi$ (13);
- $F(\delta)=A/D$ (14);
- $\Delta S_e^{PDMR}=2A\int_0^{\pi/2}\sqrt{1-e^2\sin^2 t}\,dt$ (15), "the half circumference".
- The eccentricity $e$ is not defined. $e^2=1-B^2/A^2$ is [INFERRED].

### 2.2 Scope

- Stress space: traction structural stresses of welded joints, mostly in high-cycle fatigue [STATED p.733].
- "can be readily extended" to a strain-space critical-plane pair $(\varepsilon,\gamma)$ [STATED p.733].
- Arbitrary variable-amplitude, non-proportional, 2-D or 3-D [STATED, Abstract and Sec. 7].
- Uniaxial: "recovers exactly the same rainflow counting results" (Abstract). The proof is deferred to [29], "in preparation" [STATED p.725].

**Polygonal or periodic history [INFERRED].**

- Distance from P along a straight segment is a convex function, so TPs (local maxima) occur only at vertices. The PTPs lie inside segments and follow exactly from one quadratic per segment. PDMR is therefore exact on a vertex list; my `pdmr.py` does this.
- Path lengths of real segments are exact.
- The virtual RR\* is an arc of radius |PR| about P (in N-D, the great-circle arc), or a chord. The paper allows both.
- A closed **convex** polygon does **not** always give one cycle under PDMR. Path I (a convex triangle) gives 3 half cycles (Table 3). The "convex single loop needs no counting" premise of the design note holds for MCC and longest chord, not for PDMR.

### 2.3 Reproductions

| Check | Source | Result |
|---|---|---|
| ASTM E1049 example | Fig. 6/7, Table 2 p.726. Values read from Fig. 6: A..I = -2, 1, -3, 5, -1, 3, -4, 4, -2 (they reproduce every range in the table) | **REPRODUCED**: 9:0.5 (D-G), 8:1.0, 6:0.5, 4:1.5 (B-C, E-F, F-E\*), 3:0.5. Path D-G = DE + E\*G = 9 |
| Equivalence with 1-D rainflow | Abstract and p.725 claim | 300 random 1-D sequences: PDMR histogram identical to ASTM 3-point with half-cycle residue in **300/300** |
| Paths I and J | Fig. 9, Table 3 p.728. No coordinates are given; I used an isosceles triangle for I and a right angle at C for J [INFERRED] | **Topology REPRODUCED**. I: A-B (AB), B-A (BC + CC\* + C\*A), C-C\* (CC\*). J: A-B (AB), B-A (BC + CA). On my geometry the arc and chord path lengths differ (4.302 vs 4.236), so the choice matters |
| Eqs. (10)-(12) | p.728 | **Exact** against a numerical ellipse for four cases, including the circle |
| Eq. (15) | p.728 | **Exact**: PDMR on a 4000-gon started at a major vertex gives 2 half cycles, each range 2A and path 2A·E(e) (e.g. 4.14303 vs 4.1430) |
| Same ellipse started at θ = 0 (the phase origin of Eq. (9)) | — | 3 half cycles with different ranges ([3.90, 2.74, 1.25] for δ = 30°). **PDMR on a closed block depends on where the block starts** |
| Wang-Brown example | Fig. 12, Table 4 p.730. Vertices digitised from Fig. 12b, about ±0.0003. Time order A→B→D→F→E→G→H→C→A from Fig. 12a | see below |

**Wang-Brown example in detail.**

- Table 4 as printed: A-C (AB + BB\* + B\*C), C-A, B-E (BD + DD\* + D\*E), F-D\*, D-F, E-G, G-H, H-B\*, each 0.5.
- **Unweighted** $\varepsilon$-$\gamma$ plane, as the text says ("mapped on a ε–γ strain plane"): **not reproduced**. It gives F-E instead of B-E, no D\*, and B\* at (-0.0008, -0.0079), near H.
- **Weighted** $\sqrt{\varepsilon^2+w\gamma^2}$: Table 4 is **reproduced exactly** for $w\in[0.33,0.75]$.
- The B\* position best matches the figure (-0.0053, -0.0109) at $w\approx0.4$. With $w=1/3$ (von Mises with $\nu=0.5$) B\* is at (-0.0059, -0.0113).
- So the figure used a von Mises-type equivalent-strain metric, which is not stated in the paper [INFERRED]. For tension-torsion, $w=0.75/(1+\nu)^2$ gives $\nu\approx0.37$ for $w=0.4$ [INFERRED]. The Wang-Brown original should settle it.
- Start-vertex sensitivity (w = 1/3): starting at A or C gives the Table 4 set. Starting at B, D, F, E, G or H gives a different set of ranges (for example, 0.02147 appears in place of a second 0.02491). The rule "start at an end of the global max-distance pair" reproduces the paper [INFERRED].

**Not reproducible:**

- Fig. 8, the SAE grapple skidder: the data are on an external website.
- Fig. 14, a service history (no data).
- Figs. 15-18: fatigue data from [33]-[35] and the Battelle JIP report [34], with no tables. The manual counting for Yousefi's asynchronous tests (Fig. 17) is "illustrated in detail in [34]", not in the paper.

**Suspected misprints and inconsistencies:**

- **Fig. 10 caption** says "with β = √3". The axis is $\sqrt3\tau_s$ and the text uses β = 3, so the caption should read β = 3.
- **Sec. 5.1 (p.730) versus Figs. 15 and 16.**
  - The text says R² rises "from 0.82 ... to 0.84" for five sinusoidal sources.
  - Fig. 15 shows only UIUC data, with R² = 0.8701 and 0.8963.
  - Fig. 16 (the triangle paths, text: 0.87 vs 0.9) shows the same legends and values. Fig. 15 appears to duplicate Fig. 16.
- **Table 4 labels** in the extracted text ("BE", "F–D") are F–D\* and H–B\* in the typeset table. That is consistent.
- **The variable name t** is used both for time and for the integration variable in Eq. (15).

### 2.4 Relation to Wang-Brown / Meggiolaro-Castro, as the authors state it

- [STATED p.720] Langer introduced a relative effective stress range, and "Wang and Brown [10] proposed a cycle counting procedure to calculate the effective stress range (in von Mises form)". It is "a major step forward".
- [STATED p.721] Its drawbacks: it "cannot take into account of the fatigue damage induced by loading path", and it "does not always capture the maximum relative effective stress range".
- [STATED p.721] "The LC approach is exactly the same as that proposed by Langer [9]."
- [STATED p.729] "The relative effective stress definition in Wang–Brown method is essentially the same as the reference effective stress range definition in PDMR". For Fig. 12 "the reference stress ranges and corresponding cycles ... are identical to those obtained by Wang and Brown". The path lengths "cannot be calculated with Wang–Brown method".
- [STATED p.733, Sec. 6.3, Fig. 19] Wang-Brown "relies on the identification of peak effective stress (always positive) and turning points as a starting point". Its first reference is the point A at maximum distance from the origin. It therefore "can miss the maximum stress range" (the major axis of an ellipse) and "can underestimate fatigue damage". PDMR uses the actual maximum pair instead.
- Meggiolaro-Castro (2012) postdates the paper and is not mentioned.

---

## 3. Anes, Reis, Li, Fonte & de Freitas (2014) *New approach for analysis of complex multiaxial loading paths*, IJF 62:21-33, doi 10.1016/j.ijfatigue.2013.05.004

### 3.1 Method: not a cycle-counting method

The paper defines a material-specific **stress scale factor surface** and an equivalent shear stress over one period. It contains no reversal criterion, no counting, no Miner sum and no variable-amplitude content [STATED by content; "rainflow", "cycle count", "Wang" and "Brown"-counting do not occur]. `docs/load-histories.md` (F2) and the design note's literature table list it as "MCC-based counting" or "path classification and counting". That classification is **incorrect** [INFERRED from the full text].

**Steps [STATED].**

1. Run proportional, R = -1, stress-controlled tests (42CrMo4, 5 Hz) at fixed $sar=\tau_a/\sigma_a$:
   - case 1: sar = 0;
   - case 2: sar = ∞ (pure shear);
   - cases 3, 4 and 5: sar = 0.33, 0.58 and 1.
   - Fig. 3 draws these as 30°, 45° and 60° lines in $\sqrt3\tau$-$\sigma$ space (p.25); $\tan(\cdot)/\sqrt3$ gives 0.333, 0.577 and 1.000, which is consistent.
   - Fit power-law "trend lines" per stress component (Table 4).
2. At fixed $N_f$:
   - AC is the pure-shear amplitude (case 2 line);
   - AB is the shear amplitude of the biaxial case;
   - AD is its axial amplitude;
   - "ssf = BC/AD" with BC = AC - AB (p.25 and Tables 5-8).
3. Fit the ssf surface (Eq. (31), p.30) with $\lambda=\tan^{-1}(\tau_a/\sigma_a)$ (Eq. (30)):
   $$ssf(\sigma_a,\lambda)=a+b\sigma_a+c\sigma_a^2+d\sigma_a^3+f\lambda^2+g\lambda^3+h\lambda^4+i\lambda^5$$
   with $a=2.69,\ b=-9.90\mathrm{E}{-3},\ c=1.69\mathrm{E}{-5},\ d=-9.52\mathrm{E}{-9},\ f=-5.99,\ g=11.72,\ h=-8.04,\ i=1.63$ and $R^2=0.98$. The text calls it "Eq. (30)" on p.29; that is a misreference to Eq. (31).
4. Equivalent shear stress (Eq. (29), p.25):
   $$\tau_{eqv}=\max\big(\tau_a+ssf(\lambda,\sigma_a)\cdot\sigma_a\big).$$
   For the non-proportional case, "For each time instance the ssf is determined based on the instantaneous axial and shear stresses ... considered here as a proportional axial and shear stresses amplitudes" (p.30). The maximum is taken over the period: "the maximum value along the loading period resulting from the summation between the instantaneous shear stress and the corrected axial stress" (p.31).
   - Signs: Fig. 14 shows signed curves, which implies ssf is evaluated from $|\sigma|$ and $\lambda=\tan^{-1}|\tau/\sigma|$ [INFERRED; Fig. 13 shows λ in [0, π/2]].
5. Life: from the pure-shear (case 2) line $\tau_a=864.78\,N_f^{-0.061}$ with $\tau_a\to\tau_{eqv}$ (p.31, Figs. 15-16).

### 3.2 Scope

- Stress-controlled, R = -1, sinusoidal, constant amplitude.
- One material (42CrMo4), 1e4 to about 3e6 cycles.
- Proportional calibration plus one 90° out-of-phase validation path, case 6: $\sigma_a/\tau_a\approx\sqrt3$, a circle in von Mises space.
- No mean stress, no variable amplitude, no 3-D stress.

**Polygon [INFERRED].** Eq. (29) can be evaluated on any closed path as a maximum over instants. The integrand is nonlinear in the stresses, so vertices are not enough and segments must be sampled densely. The surface is a 42CrMo4 regression, not a general method. "it is necessary to apply the proposed equivalent shear stress to other non-proportional loading paths" (p.32).

### 3.3 Reproductions

**Tables 5-8 from the Table 4 trend lines: REPRODUCED to the integer** for every column, with one exception. Table 5 (case 1) prints **BC = 0** in every row, but its own ssf = 0.77…0.84 equals AC/AD. BC must equal AC (567, 493, 428, 372, 324). This is a **misprint**.

**Table 9 versus Tables 5-8.**

- The ssf and λ values match.
- The **σ_a values for λ = 0 (688, 601, 524, 458, 400) do not match Table 5 AD** (737, 626, 532, 452, 383, which equal $1204.3N^{-0.071}$).
- The ssf column was computed with the Table 5 AD values, so Table 9's σ_a for case 1 is inconsistent. This is **unexplained**.

**Eq. (31) with the printed coefficients against Table 9.**

- On the 20 proportional points $R^2=0.975$, consistent with the stated 0.98.
- At the 5 pure-torsion rows (λ = 1.57, σ_a = 0) it gives −0.020 against 0.38-0.42, so $R^2=0.118$ over all 25 rows.
- A least-squares refit of the same form on Table 9 gives (2.9016, −1.1366e−2, 2.0231e−5, −1.1856e−8, −6.0364, 11.887, −8.3293, 1.7804) and $R^2=0.981$.
- So the printed coefficients are probably **truncated**. The quintic in λ is ill-conditioned: a coefficient error of a few percent moves ssf at λ = π/2 by about 0.4.
- Fig. 13 shows ssf dropping to about 0 where σ = 0. That is consistent with the **printed** coefficients being the ones used for the figures [INFERRED].

**Case 6 at σ_a = 510, τ_a = 294 MPa** (text p.31: "the equivalent stress achieved was 434 MPa"):

- printed coefficients give 415.3 MPa (414.0 with 64 samples per cycle);
- refitted coefficients give 425.1 MPa;
- Fig. 14 itself peaks at about 420 MPa (read from the figure) at time ≈ 15/65 of the period, consistent with my 415 at θ = 81°;
- **a mismatch of 4.3 %** between the text value and both its own figure and the printed equation. It is **unexplained**; possibly a misprint in the text.

**Table 10 lives** (7 tests), predicted with the printed coefficients and the case 2 line: $N_{pred}/N_{exp}$ = 0.82, 0.95, 1.45, 1.75, 2.79, 2.66, 2.95. All are within the factor-3 band of Fig. 16, consistent with "near the middle line" for case 6 (p.32). The exact Fig. 16 positions were not digitised.

### 3.4 Relation to Wang-Brown / Meggiolaro-Castro

- None as counting.
- Meggiolaro and Castro are cited only for stress-strain models under proportional loading [2] and for statistics [36].
- Brown-Miller is mentioned only as a critical-plane criterion (p.22).

---

## 4. Bibbo, Larsen, Baumgartner & Arora (2022) *An improved rainflow counting method for multiaxial stress states using the minimum circumscribed circle method to identify shear stress ranges*, IJF 163:106997, doi 10.1016/j.ijfatigue.2022.106997

### 4.1 Method [STATED pp.5-7, Figs. 5-6, Eqs. (3)-(5)]

Counting is per plane on the candidate critical plane: "the normal and shear stresses must be counted jointly, in order to get pairs" (p.1). The critical plane is the one that maximises Findley damage, searched in 5° steps of ϕ and θ (p.12). The method has two steps.

**Step 1: normal-stress rainflow (Fig. 5).**

- The signal is first reduced to the reversal indices `rev` of the plane normal stress.
- ASTM 3-point counting follows, **without reordering** ("does not require reordering", p.3).
- When $X\ge Y$:
  - with "only three reversals ... (len(stk) ≤ 3), then Y is counted as a half range";
  - otherwise Y is a full range;
  - leftovers are counted as half cycles (p.6).
- Each counted range keeps its start and end reversal ordinals $r_s, r_e$ in the matrix **RF**.
- The flowchart box reads "No. rows in stk < 3" where the text says ≤ 3. Since the box is reached only with ≥ 3 rows, the text is correct [INFERRED].

**Step 2: shear range by MCC (Fig. 6).**

- Window midpoints (Eq. 3): $\tau_{s,mid}=\frac{\mathrm{rev}[2{:}end]-\mathrm{rev}[1{:}end-1]}{2}+\mathrm{rev}[1{:}end-1]$, in **sample-index** units.
- Window per reversal (Eq. 4): $[\tau_{s,mid}[k-1],\tau_{s,mid}[k]]$, with the first row $[1,\tau_{s,mid}[1]]$ and the last row $[\tau_{s,mid}[end],N]$ appended.
- For a counted range (Eq. 5): $\tau_{r_s}$ and $\tau_{r_e}$ are the shear vectors $(\tau_1,\tau_2)$ in the windows of its two reversals, and $\tau_{cycle}=[\tau_{r_s};\tau_{r_e}]$.
- Apply the MCC (Welzl, the MiniBall package) to $\tau_{cycle}$. Report the centre $O$ (mean shear) and the radius $R$.
- So a cycle sees **only the shear samples within half the distance to the neighbouring reversals of each of its two end reversals**. These are "both before and after" each reversal (p.2), not the whole path between them. The paper notes the consequence: "a discontinuity in the evaluated shear stress path" for cycles whose end reversals are far apart (p.9, Fig. 9e).

**Damage [STATED p.9-10].**

- Findley $f=\tau_a+k\sigma_{max}$ (7), with "$\sigma_{max}$ is the maximum normal stress in the considered fatigue cycle".
- Equivalent range against FAT-225 (notch stress, IIW): $\Delta\sigma=\dfrac{\Delta\tau+2k\sigma_{max}}{0.5(k+\sqrt{1+k^2})}$ (8), with $k=0.3$.
- Cycles with $\Delta\tau+2k\sigma_{max}<0$ are dropped.
- Block damage is scaled by $D_{fail}=\frac{D_{block}}{N_{block}}N_{fail}$ (10).
- The S-N slope and knee and the Miner limit are not given; they are implied by "FAT-225" [STATED only as that name].
- How $\sigma_{max}$ of a cycle is obtained in the proposed method is not stated. The maximum of the two reversal normal stresses is [INFERRED].
- The MCC centre $O$ is reported (Tables 1-2) but not used in Findley.

**Their Langlais implementation (Fig. 4).** The normal stress is the master channel and $\tau_1,\tau_2$ are auxiliary channels:

$$\Delta\tau_c=\big((\tau_{1,c,max}-\tau_{1,c,min})^2+(\tau_{2,c,max}-\tau_{2,c,min})^2\big)^{1/2}\quad(6)$$

This is the diagonal of the bounding box. Fig. 4, step 2, prints `stk_{i-3}(s^min) = max(…)`; it should be min [INFERRED misprint].

### 4.2 Scope

- Stress-based (notch stresses).
- Variable amplitude, non-proportional, two shear components on general planes.
- Welded tube-flange specimens (Witt): proportional series BF3, δ = 90° series BF4, and $f_\tau/f_\sigma=5$ series BF5.
- Block length 50 440 cycles, repeated, with zero mean over the block (Table 4, p.10).
- "Further research is required to determine if the proposed ... approach can be used for assessing fatigue damage from random stress time series" (p.14).

**Polygon or periodic history [INFERRED].**

- Normal-stress reversals fall on vertices.
- The **window bounds are sample-index midpoints**, so the result depends on how the path is sampled in time. On a vertex-only polygon the midpoint between two reversal *vertex indices* is not a time or arc-length midpoint.
- A polygon input therefore needs a declared time parametrisation (for example, uniform time per segment, or the measured waveform) and interpolation of the shear vector at window ends that fall inside a segment.
- With no reordering, a single period gives half cycles. The paper treats the block "as is" and scales by the number of block repeats.

### 4.3 Reproductions

**Constant-amplitude signal (Fig. 8, Table 1, p.7).**

- The signal is given only graphically: "two cycle, constant amplitude ... with a 45° phase shift between the normal and shear stresses", with $\sigma_n=100\cos(2\pi t/10)$ (t = 0…20 s) from Fig. 8a.
- I modelled $\tau_k=A_k\cos(2\pi t/10-\phi_k)$ and fitted it to Table 1 (`bibbo2022.py`).
- Exact fit (residuals 0): $A_1=46.0$, $A_2=55.5$ MPa ($|A|=72.1$), $\phi_1=\phi_2=48.4°$. The shear path is a straight segment.
- With it the proposed method gives 4 half cycles of Y = 200, with $R$ = 72.1, 72.1, 72.1, 63.0 and $O_4=(-5.8,-7.0)$. This is **Table 1 exactly**, and the windows [0, 7.5], [2.5, 12.5], … s match p.7.
- With the stated 45° and (40, 60) MPa, $R_4=61.6$ and $O_4=(-5.9,-8.8)$. So either the phase is not exactly 45°, or the index rounding or sampling differs. The signal is under-specified, so this is only a **partial reproduction**.

**Langlais (their Fig. 4) on the same signal.** It gives 2 full cycles of 200 (Table 3 ✓). Eq. (6) gives **Δτ = 144.2**, while Table 3 prints **72.1** = 144.2/2.

- So Table 3's "Δτ" column contains **amplitudes** (MCC radius R for the proposed method; half of Eq. (6) for Langlais).
- Eq. (8) uses Δτ as a range (the uniaxial Findley conversion $f=\Delta\tau/2+k\sigma_{max}$ divided by $\frac12(k+\sqrt{1+k^2})$ needs Δτ = 2τ_a) [INFERRED].
- **Notation inconsistency:** whether the damage computation used R or 2R cannot be determined from the paper.

**Carpinteri et al. 2003 values (Δτ = 47.8).** Not checked; that original is not in my set.

**Not reproducible:**

- the variable-amplitude simulated signal (Fig. 9, Table 2): only "$f_{ratio}=1.2$" and phase shifts are stated, with no amplitudes or phases;
- the Witt experiments (Figs. 11-14, the damage bars of Fig. 13): load sequences, FE stress tensors (only the SCFs of Table 5) and lives are not tabulated;
- the stated relative differences cannot be recomputed. They are: BF4, proposed +2.8 % and Carpinteri −2.9 % against Langlais; BF5, proposed −10.5 % and Carpinteri −17.0 %.

**Citation inconsistency.** The introduction lists "longest chord [15], minimum circumscribed circle [16]". Sec. 3 says "The minimum circumscribed circle approach from [15]".

### 4.4 Relation to Wang-Brown / Meggiolaro-Castro, as the authors state it

- [STATED p.2] "the Wang and Brown method [22] and PDMR method [23] ... The former method considers stress/strain ranges by relative von Mises stresses/strains and the latter method considers path lengths".
- [STATED p.2] "Both methods, however, only evaluate half cycles". With Findley, this is "less conservative": unless a full cycle is split exactly at the normal-stress peak, "one of the half cycles will evaluate a lower σmax".
- [STATED p.1] Meggiolaro and Castro 2012, Part I [18], are cited only as the source of the "moment of inertia" shear-range method, in a list of shear-range definitions. Their counting is not discussed.

---

## 5. Cross-paper synthesis for the polygon design [INFERRED unless cited]

| | Langlais 2003 | Dong 2010 (PDMR) | Bibbo 2022 | Anes 2014 |
|---|---|---|---|---|
| Counting space | per plane, scalar master channel | one plane's (σ, √β τ) space (or principal stresses) | per plane, normal stress as master | none |
| Counted quantity | master-channel range; auxiliary max/min | half cycles: reference range \|PQ\| and path length ΔS | normal range Y; shear R by MCC over windows | — |
| Shear amplitude | none defined for 2-D shear (scalar channel) | path length in the weighted metric | MCC radius over windows | instantaneous τ |
| Mean | auxiliary min/max carried; mean not formed | none (assumed negligible) | MCC centre O (unused); σ_max per cycle | R = -1 only |
| Reversal rule | 3-point rainflow after rearrangement to the largest absolute peak | max-distance pair, TP/PTP on circle/sphere about P | ASTM 3-point, no reordering, residue as half cycles | — |
| Exact on a vertex list | yes (linear channels) | yes (TP at vertices, PTP by quadratic) | no (index-midpoint windows need a time parametrisation) | no (nonlinear integrand) |
| Convex single loop → 1 cycle? | yes, after rearrangement | **no** (Path I: 3 half cycles); depends on the start vertex | depends on start and windows | n/a |
| Damage | any plane model; Miner implied | ΔS_e on S-N, Miner D = 1 | Findley → FAT-225, Miner scaled to the block | τ_eqv on the shear S-N |

---

## 6. Questions for the maintainer

**Q-D1 Which counting family for polygon and periodic cases?**

- (a) **Per-plane master-channel counting** (Langlais or Bibbo): fits the critical-plane search and `prepare_planes`. It needs a rule for the master channel (Q-D2).
- (b) **Equivalent-space path counting** (PDMR or WB-type): one count per point, not per plane. Its damage parameter (path length, β = 3 for welds) is a criterion of its own, so using its counts to feed other criteria is an extension beyond the source.
- (c) **Keep the convex single loop only** (current note).

Consequences: (a) changes plane-level evaluation cost (counting on each of 522 planes). (b) gives criterion-independent events but adds a new criterion, not a counting layer. (c) is exact, but excludes HRZ two-frequency and Bibbo-type cases.

**Q-D2 Langlais: which scalar is counted on a plane with two shear components?** The paper counts a single shear-strain component.

- (i) Count the normal stress, as Bibbo does; Findley-type criteria then get σ_max exactly.
- (ii) Count the projection of the shear vector on a fixed direction in the plane (it depends on the direction: a new search dimension).
- (iii) Raise `LoadingScopeError` when the plane has two non-zero shear components.

Option (ii) is not in any source.

**Q-D3 Langlais misprints.** Adopt the worked-example indices: line 6 uses $\mathrm{stk}_{i-1}$, and Algorithm 2 merges the popped top into $\mathrm{stk}_{i-1}$. When len(stk) = 3 in Algorithm 3, either drop the auxiliary data of the two removed entries (Bibbo) or merge them into the remaining top entry. The second option is in no source and affects σ_max of later cycles.

**Q-D4 PDMR details the paper leaves open.** Each choice moves numbers:

- **Virtual path RR\*:** arc or chord? On Path I it is 4.30 vs 4.24 (1.5 %).
- **Start of a closed block:** fixed by the data (as in the paper's examples), or rotated to an end of the global max-distance pair? Only the second reproduces Eq. (15) for ellipses and Table 4 independently of the phase origin.
- **Tie rule:** earliest P, then earliest Q (needed for Path I). Alternatives change path lengths.
- **Metric in strain space:** Table 4 needs a weighted $\sqrt{\varepsilon^2+w\gamma^2}$ with w ≈ 0.33-0.75, not the plain ε-γ plane of the text. Take w from the Wang-Brown original (dossier for F1) or from ν.

**Q-D5 Bibbo windows on polygons.** The windows are defined in sample indices. Options:

- (i) a time parametrisation (uniform time per segment, or the source waveform), then index-equivalent time midpoints;
- (ii) arc-length midpoints;
- (iii) raise `LoadingScopeError` for polygon inputs.

Option (i) is closest to the source, but needs the timing of each vertex.

Also decide whether Δτ in Eq. (8) is 2R (consistent with the Findley conversion) or R (Table 3 labels). This is a factor-2 effect on τ_a.

**Q-D6 Anes 2014.** It is not a counting method, and its ssf surface is a 42CrMo4 regression whose printed coefficients do not reproduce Table 9 at λ = π/2, nor the 434 MPa of the text. Options:

- (i) cite it as background only, and reclassify it in `docs/load-histories.md` F2 and the design-note literature table;
- (ii) implement τ_eqv as a material-specific native model with strict xfails for the misprints.

I recommend (i). It needs the maintainer's decision.

**Q-D7 Half cycles versus rearrangement on periodic paths.**

- Langlais requires rearrangement to the largest absolute peak (full cycles).
- Bibbo uses no reordering (half-cycle residue per block).
- PDMR counts half cycles.

For a repeated period, should the repository's `residue="rearrange"` be the convention for every method? Bibbo's σ_max argument (p.2) shows that half cycles lower Findley damage unless the split is at the normal-stress peak.

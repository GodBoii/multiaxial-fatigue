# Wang & Brown 1996: multiaxial reversal counting and life prediction

Sources (read in full, as page images where the text layer was garbled):

- **Part 1**: C. H. Wang, M. W. Brown, "Life Prediction Techniques for Variable Amplitude
  Multiaxial Fatigue, Part 1: Theories", *J. Eng. Mater. Technol.* 118 (1996) 367-370.
  File `88daddd6-367_1.pdf`.
- **Part 2**: same authors, "... Part 2: Comparison With Experimental Results",
  *J. Eng. Mater. Technol.* 118 (1996) 371-374. File `377a6755-371_1.pdf`.

Tags: **[STATED p.X Eq.Y]** = in the paper; **[INFERRED]** = my reading or my computation;
**[DIGITISED]** = read off a figure, approximate.

Both papers refer to Wang & Brown 1994c ("A Cycle Counting Method for Multiaxial Random Loading",
FFEMS, in press at the time) and to Wang & Brown 1993a (the damage parameter) for the details.
**Neither is in the supplied set.** The 1996 papers give the algorithm in about one column (Part 1
p.368-369) plus one worked figure (Figs 2-3). Some steps below are therefore underdetermined by
these two sources. Get the 1994c paper before implementing.

---

## 1. The counting algorithm as stated

Part 1 §2.2, p.368-369. The method has "three independent components, viz, cycle counting, damage
evaluation for a cycle, and damage accumulation" [STATED p.368].

**Step 0. Equivalent strain** [STATED p.368 Eq.3]. Von Mises form, all six strain components,
engineering shear strains, with an effective Poisson's ratio $\nu'$:

$$
\varepsilon_{eq}
= \frac{1}{\sqrt{2}\,(1+\nu')}
\Big\{(\varepsilon_x-\varepsilon_y)^2+(\varepsilon_y-\varepsilon_z)^2+(\varepsilon_z-\varepsilon_x)^2
+\tfrac{3}{2}\big(\gamma_{xy}^2+\gamma_{yz}^2+\gamma_{zx}^2\big)\Big\}^{1/2}
\tag{3}
$$

- $\nu' = 0.5-(0.5-\nu)\,\Delta\sigma_{eq}/(E\,\Delta\varepsilon_{eq})$, "evaluated using
  deformation theory" [STATED p.368, text after Eq.3]. So $\nu'$ needs a stress response
  (elastic-plastic). In the elastic limit $\nu'=\nu$; under full plasticity $\nu' \to 0.5$
  [INFERRED].
- "the equivalent strain can also be the Tresca's maximum shear strain, if it is favored by the
  material under plastic deformation" [STATED p.368].
- Tension-torsion thin tube [INFERRED]: with $\varepsilon_y=\varepsilon_z=-\nu'\varepsilon$ and
  $\gamma_{xy}=\gamma$, Eq.3 reduces to
  $\varepsilon_{eq}=\sqrt{\varepsilon^2+\tfrac{3}{4}\gamma^2/(1+\nu')^2}$. For $\nu'=0.5$ this is
  $\sqrt{\varepsilon^2+\gamma^2/3}$.

**Step 1. First major turning point** [STATED p.368 Eq.3]. $t_A$ is the time where the
(absolute) equivalent strain is largest over the block $0\le t<t_e$:
$\varepsilon_{eq}(t=t_A)=\max_{0\le t<t_e}\varepsilon_{eq}(\varepsilon_{ij}(t))$.

**Step 2. Re-ordering** [STATED p.368]. "Move the data before the turning point to the end of the
data file to form a new time history", that is, move the data within $[0,t_A]$ to the end of the
block. The paper calls this "advantageous ... although this is not essential".

**Step 3. Relative equivalent strain and peak** [STATED p.368 Eq.4]:

$$
\varepsilon_{eq}(t=t_E)=\max_{t_A\le t\le \theta+t_A}\varepsilon_{eq}\big(\varepsilon_{ij}(t)-\varepsilon_{ij}^{A}\big)
\tag{4}
$$

- $\varepsilon^A_{ij}$ is the strain tensor at $t_A$, and $t_E$ is the time of the new peak.
- $\theta$ is not defined in the text. I take it as the block length [INFERRED].

**Step 4. Partition** [STATED p.368 Eq.5]. "The data can now be divided into two groups, one
consisting of those that make the equivalent relative strain increase from zero to maximum",

$$
\varepsilon_{eq}(\tau)>\max_{t<\tau}\varepsilon_{eq}(t)
\tag{5}
$$

"and another for the rest."

- The **first group** (the running-record points, $t_A\to t_E$) "forms one reversal".
- The **second group** "is fragmented each time a fall in the equivalent relative strain occurs".
  Its fragments are "counted in the subsequent passes".

**Step 5. Recursion** [STATED p.368]. "For the remaining uncounted blocks, repeat the above
procedure until all data are counted. Note the first data point in each block is the reference
strain."

Fragments, as I read them [INFERRED, then confirmed by Fig. 3 and by the uniaxial check in §5]:

- A fall fragment runs from the last record point before the fall (its reference) to the last
  point before the relative curve regains the record level.
- The tail fragment runs from the peak $t_E$ to the end of the block. The worked example counts the
  tail, e.g. reversal D'K.

**Step 6. What is counted.** Each pass gives one **reversal** (a half cycle). The worked example
counts "seven reversals" for one block [STATED p.369]. The paper never pairs reversals into cycles.

**Step 7. Range of a counted reversal.**

- What is stated: Eq. 6 uses "$\Delta\gamma_{max}$ and $\delta\varepsilon_n$ ... the shear strain
  range and the normal strain excursion between the two turning points of the maximum shear strain,
  respectively, on the plane of maximum shear" [STATED p.369].
- What is not stated: how the plane of maximum shear is chosen for a non-proportional reversal
  (refers to Wang & Brown 1993a), and whether $\Delta\gamma_{max}$ is the end-point difference or
  the largest value along the reversal. The paper does not say how the strain range is measured
  along the path.
- The value plotted and used to identify the peak is the relative equivalent strain at $t_E$,
  i.e. the von Mises norm of the end-point difference $\varepsilon_{ij}(t_E)-\varepsilon_{ij}(t_A)$
  [STATED Eq.4]. It is **not a path length**.
- "the Wang and Brown's method ... allows the critical plane to change every reversal"
  [STATED p.370]. "the damage of each reversal is taken to be the maximum possible value
  irrespective of actual crack orientation" [STATED Part 2 p.371].

**Step 8. Mean stress per reversal.** $\sigma_{n,mean}$ is "the mean value of the stress normal to
the maximum shear plane within a counted reversal" [STATED p.369]. Part 2 p.373: "the algebraic
average of the maximum and minimum stress in a reversal ... will be used in the present work"
[STATED].

## 2. Damage parameter, life law, Miner

Wang & Brown (1993a) criterion [STATED Part 1 p.369 Eq.6]:

$$
\hat\varepsilon \equiv \frac{0.5\,\Delta\gamma_{max}+S\,\delta\varepsilon_n}{1+\nu'+(1-\nu')S}
=\frac{\sigma'_f-2\sigma_{n,mean}}{E}(2N_f)^b+\varepsilon'_f(2N_f)^c
\tag{6}
$$

- $S$ is a material constant: the sensitivity of crack growth to the normal strain across the
  maximum-shear plane. For En15R, $S=1.38$ for Case A and $S=0$ for Case B [STATED p.369].
- $\sigma'_f, E, b, \varepsilon'_f, c$ are the **uniaxial** Coffin-Manson-Basquin constants
  [STATED p.369].
- The mean-stress term is "analogous to the Morrow mean stress correction" with
  $\sigma_{n,mean}$ [STATED p.369]. Note the factor 2 on $\sigma_{n,mean}$.
- Normalisation [INFERRED]. For uniaxial loading,
  $\Delta\gamma_{max}=(1+\nu')\Delta\varepsilon$ and $\delta\varepsilon_n=(1-\nu')\Delta\varepsilon/2$,
  so $\hat\varepsilon=\Delta\varepsilon/2$ for any $\nu'$ and $S$. The uniaxial strain-life curve
  is recovered exactly. For torsion, $\hat\varepsilon=0.5\,\Delta\gamma/(1+\nu'+(1-\nu')S)$.
- Calibration [STATED Part 2 p.371]: "Base-line data ... were determined from experimental results
  under uniaxial constant amplitude loading, with only parameter, S, being identified from a set of
  torsional test data."
- Damage accumulation: Palmgren-Miner, linear sum over counted reversals [STATED Part 2 p.371].
  Each reversal is a half cycle, so its damage is $1/(2N_f)$ [INFERRED: not written explicitly].
- Several blocks: "all the damage for each block was simply summed up", with one counting pass per
  block [STATED Part 2 p.372].
- Failure: damage sum = 1 [STATED Part 2 p.373].

**Table 1, Part 2 p.372 (En15R)** [STATED]:

| E | ν | σ'_f | ε'_f | b | c | S | γ*_f | τ*_f |
|---|---|---|---|---|---|---|---|---|
| 205 GPa | 0.28 | 1114 MPa | 0.259 | -0.097 | -0.515 | 1.38 | 0.664 | 989 MPa |

$\gamma^*_f$ and $\tau^*_f$ are the Bannantine-Socie shear constants, not used by Wang-Brown.

The Bannantine-Socie method is in the same paper but is not the counting method. Its Eqs 1-2 and
the corrections Eqs 7-14 (Part 1 p.368-370) were not extracted in detail.

## 3. Scope

- **Strain-based, elastic-plastic.** The input is the strain history. The stresses (for
  $\sigma_{n,mean}$ and for $\nu'$) come "from a constitutive model ... or experiments"
  [STATED p.369]. In Part 2 they are computed with a plasticity model (Wang & Brown 1994)
  [STATED Part 2 p.372].
- **Loading.**
  - Tests in Part 2 [STATED]: strain-controlled tension-torsion on En15R tubes (ID 16, OD 22 mm),
    plus a triaxial or pressurised rig for Case B (plane strain, equibiaxial).
  - Eq. 3 is written for six components [STATED].
  - Surface plane stress is used only to reduce the Bannantine-Socie plane search [STATED p.368].
  - Case B: "principal axes are always fixed ... the variable amplitude analysis always reduces to
    simple rainflow", and "a simple Tresca criterion" is acceptable [STATED Part 2 p.374].
- **Periodic vs random.**
  - The method is defined on a "loading block" $0\le t<t_e$, re-ordered to start at the major
    turning point [STATED].
  - Bannantine-Socie is "probably more suitable to cases whose loading history consists of a single
    repeating block of relatively short length". For random histories or a few long blocks,
    Wang-Brown "would work better" [STATED p.370].
  - Wang-Brown is a lower bound on damage and Bannantine-Socie an upper bound [STATED Part 2 p.371].
    Part 1 calls the two methods bounding solutions [STATED p.367, p.370].
- **Closed paths.**
  - Not discussed explicitly.
  - The worked example (Fig. 2) is a closed polygonal strain path: the last point equals the first
    [DIGITISED: the "eq. relative strain -0" curve returns to about 0 at E].
- **Not accounted for**: loading-mode sequence effects, mixed-mode cracking, crack-path change,
  T-stress. The authors say predictions "could be nonconservative" [STATED p.370].

## 4. Data usable as tests

### 4.1 Worked counting example (Part 1 Figs 2-3, p.369)

The example is qualitative: Fig. 2 has no axis values. Fig. 3 gives the axial and torsional strains
against time, with values.

Vertices [DIGITISED from Fig. 2 (shape and order) and Fig. 3 top (time and values)], in %, with
engineering shear strain:

| pt | t | ε_axial | γ |
|---|---|---|---|
| A = P0 | 0 | 0.82 | 1.41 |
| B = P1 | 60 | -0.80 | 0.05 |
| G = P2 | 120 | 0.80 | 0.70 |
| M = P3 | 143 | 0.05 | 1.38 |
| H = P4 | 185 | 0.80 | -0.66 |
| O = P5 | 225 | -0.38 | 0.00 |
| P6 | 242 | -0.03 | -0.58 |
| D = P7 | 275 | -0.78 | -1.30 |
| E = P0 | 340 | 0.82 | 1.41 |

The segments between vertices are linear. The figure's markers are sampled every 5-6 time units.

The published count lists **7 reversals** [STATED p.369]: A→D (fragmented at B), B'H (fragmented
at G), D'K, G'M (fragmented at M), H'P (fragmented at O), M'R and O'S. Peak values
[DIGITISED, Fig. 3]:

| B | D | G | H | M | N | R | O | S | P | I | K |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.79 | 2.24 | 1.62 | 1.65 | 0.90 | 0.72 | 1.36 | 1.24 | 0.57 | 1.67 | 0.81 | 2.18 |

The equivalent strain at A is about 1.2. All values in %.

**Effective Poisson's ratio of the figure** [INFERRED by computation]. With ν' = 0.5, B = 1.80 and
D = 2.24, an exact match. With ν = 0.28, B = 1.86 and D = 2.43, a clear mismatch. The figure
therefore uses ν' ≈ 0.5 (the absolute ε_eq at A, about 1.2, points to 0.4-0.5).

**Reproduction.** Code: `B_checks/code/wb_count.py` and `fig3_check.py`, using the literal Eq. 5
partition (variant `eq5`), ν' = 0.5, 1-unit sampling.

| Reversal | Computed | Figure | Status |
|---|---|---|---|
| A→D | 2.24 | 2.24 | ✓ |
| B→H | 1.65 | 1.65 | ✓, with G = 1.64 vs 1.62 |
| D→E/K | 2.24 | 2.18 | ✓ |
| G→M | 0.85 | 0.90 | ✓ |
| M→(t=184) | 1.36 | R = 1.36 | ✓ |
| O→(t=257) | 0.52 | S = 0.57 | ✓ |
| **H→O** | 1.24 | **H→P = 1.67** | ✗ |
| P6→(t=253) | 0.29 | absent | extra reversal |

So 8 reversals instead of 7. The one structural mismatch is the H reversal: in Fig. 3, curves B'GHI
and H'OP run to t = 275, the time of D (P and I sit at the abscissa of D'). Under Eq. 5 the
B fragment must end where the "-0" curve regains B's level, at t ≈ 256 [DIGITISED: the -0 curve is
1.72 at t ≈ 254 and 1.95 at t ≈ 261]. Up to t = 256, the H curve cannot exceed about 1.15-1.3.

A variant that extends only the first top-level fragment to the block peak (variant `fig`)
reproduces the figure: H→D = 1.62 (fig 1.67), O→S = 0.55 ending at t = 259 (fig: S ends at about
t = 259). But that variant counts the points between t = 256 and 275 twice: once in A→D, once in B.
The other nested fragments (G, M, O) in the same figure clearly follow Eq. 5.

The extra P6 reversal (0.29% at 1-unit sampling, 0.13% at 5-unit sampling) is sensitive to the
digitisation of P6. The paper's coarser data may not produce it.

**Verdict.** The text (Eq. 5) and Fig. 3 are not fully consistent for the B fragment. Fig. 3 is not
precise enough for a numerical paper test. Usable as a strict `xfail` or a topology test only, with
the vertex table above flagged as digitised.

### 4.2 Uniaxial reduction check (my own, not from the paper)

With the literal Eq. 5 rule, start at max |ε_eq| and close the period (append A at the end), the
Wang-Brown counting of a scalar periodic history returns exactly the rainflow reversals of the
repository's `multifat.history.rainflow(x, residue="rearrange")`.

- 200/200 random 12-point periodic histories agree, to sampling tolerance 0.05.
- The Fig. 3 variant agrees in only 63/200.

This strongly supports Eq. 5 as the intended rule. Code: `B_checks/code/uniaxial_check.py`.

### 4.3 Closed-form special cases (my own, ν' = 0.5)

- **Circle** of radius R in the (ε, γ/√3) plane: ε_eq is constant, so the start point is a total
  tie. The count is 2 reversals of range 2R, whatever the start.
- **Box** with corners (±1, ±√3): 2 reversals of range 2√2 (the diagonal).

Both are tie cases the paper does not address; the results come from my first-index argmax.

### 4.4 Life curve (Part 2 Fig. 1, p.372)

Eq. 6 with Table 1 and zero mean stress gives ε̂ as follows [computed]:

| N_f (cycles) | 200 | 1000 | 10 000 | 20 000 |
|---|---|---|---|---|
| ε̂ (%) | 1.488 | 0.777 | 0.366 | 0.305 |

These match the plotted curve [DIGITISED: about 1.45 at 200 and 0.3 at about 20 000]. The 21
constant-amplitude points (box path, λ = 0.75-4, φ = 0-90°, torsion, push-pull) are only plotted,
not tabulated. Note: the legend calls the curve "Eqn(18)", while the text says Eq. (6) of Part 1:
a cross-reference slip.

### 4.5 Table 2, Part 2 p.372: sequential tests on the pressurised-cylinder rig [STATED]

| Test | ε, type | n1 | γ, type | n2 | Observed life | D (Wang-Brown) | D (Bristol) |
|---|---|---|---|---|---|---|---|
| A1 | 0.6 uniax | 4 | 0.6 tors | 30 | 60 | 0.234 | 0.38 |
| A2 | 0.4 uniax | 4 | 0.6 tors | 30 | 222 | 0.487 | 0.55 |
| A3 | 0.4 uniax | 2 | 0.6 tors | 15 | 400 | 0.590 | 0.5 |
| B4 | 0.3 uniax | 30 | 1.2 tors | 4 | 130 | 0.448 | 0.63 |
| B5 | 0.3 uniax | 15 | 1.0 tors | 4 | 210 | 0.427 | 0.5 |
| B6 | 0.3 uniax | 30 | 0.9 tors | 6 | 96 | 0.263 | 0.38 |
| C7 | 0.3 plane strain | 30 | 1.2 tors | 4 | 76 | 0.414 | 0.41 |
| C8 | 0.3 plane strain | 30 | 0.25 equibiax | 4 | 36* | 0.122* | 0.07* |
| C9 | 0.3 plane strain | 10 | 0.25 equibiax | 6 | 356 | 0.679 | 0.73 |

\* Test ended before failure. "Bristol" means computed with Bristol University material
parameters.

Units (%), whether the values are amplitude or range, and whether the life is in blocks or cycles
are **not stated**.

**Attempted reproduction** [computed, `B_checks/code/table2.py`]. I combined Eq. 6, Table 1 and
S = 1.38 (Case A) or S = 0 (Case B), trying amplitude or range, ν' = 0.28 or 0.5, and life in
blocks or cycles. The ratio computed/published is never 1. The best combination (amplitude, blocks)
gives 0.46-0.84 with no constant factor. **Not reproducible** from these papers: ν' needs the
cyclic curve, and the rig and specimens differ ("improved prediction when base line fatigue
endurance is taken from pressurised tube tests", p.374).

### 4.6 Other results (only as figures or ranges)

- Proportional variable amplitude: both methods within a factor 1.5 (Fig. 5a,b).
- Non-proportional variable amplitude: Wang-Brown damage sums 0.55-1.5, Bannantine-Socie 0.22-0.7
  (Conclusions).
- 41 random tests: Wang-Brown damage sums 0.5-1.8 (Fig. 6, p.373).
- Bannantine-Socie predicted lives 4-5 times the observed ones (p.373).
- Test No. 30 used an automotive sequence with 440 turning points (p.371).

None of these is tabulated: they are not usable as numerical tests.

## 5. Implementation notes [INFERRED]

- The rule is fully specified by Eqs 3-5 apart from: ties, θ, closure, ν', and the definition of
  the reversal range for damage. It reduces to rainflow for uniaxial histories (checked, §4.2).
- **Polygon input.** The relative curve on a linear segment, $|\mathbf a+s\mathbf b|$ in the
  ε_eq metric, is convex in $s$. Its maximum on a segment is at a vertex, but the regain crossings
  (fragment ends) fall inside segments. So an exact polygon implementation must insert the crossing
  points by solving a quadratic per segment. Sampling gives errors of the order of the sample step
  (seen in the 4.8-vs-5.0 artefacts during testing).
- Because counting runs on relative strain, the count is independent of the absolute mean strain,
  apart from the choice of start point.

## 6. Ambiguities, as maintainer questions

**Q1. Text vs Fig. 3: where does a fall fragment end?**
- (a) Eq. 5 literally: the fragment ends where the parent relative curve regains the record level.
  This reproduces rainflow for uniaxial loading, matches the nested fragments G, M and O of Fig. 3,
  and gives 8 reversals on my digitised path, with H→O = 1.24.
- (b) Fig. 3 behaviour for the B fragment: it extends to the block peak. This matches H'P = 1.67 and
  "7 reversals", but counts some points twice and breaks the uniaxial-rainflow equivalence
  (63/200).
- Consequence: (b) adds damage, since a larger reversal is counted. I recommend (a), with Fig. 3
  recorded as a strict `xfail`, and obtaining Wang & Brown 1994c (FFEMS) to settle it.

**Q2. Tie at the first major turning point.** Several instants can share the maximum ε_eq:
symmetric paths, a circle, a box, or the closing point equal to the start.
- Options: (a) first in time; (b) among the tied points, the one giving the largest first-reversal
  range; (c) refuse (`LoadingScopeError`).
- Consequence: for the convex symmetric cases I tested (circle, box), the result does not depend on
  the choice. For non-convex paths it can, and the paper says the re-ordering "is not essential",
  which suggests the count should not depend on it. This is unproven.

**Q3. Periodic closure.**
- The paper moves $[0,t_A]$ to the end but does not say to append $\varepsilon(t_A)$ again.
- For a periodic path the loop must be closed back to A. Without it, the last reversal is truncated
  (seen as 9.75 vs 10 in a test).
- Proposed: always close the polygon (vertex K = vertex 0) after rotation. Confirm.

**Q4. Undefined θ in Eq. 4.** Take θ = block length $t_e$? This makes Eq. 4 the maximum over the
whole re-ordered block.

**Q5. ν' in Eq. 3.** Deformation-theory ν' needs Δσ_eq, i.e. a plasticity model.
- Options: (a) ν' = ν, elastic: natural for multifat's elastic, stress-based HCF scope, but then
  the counting metric differs from the published plastic-regime example (Fig. 3 implies ν' ≈ 0.5);
  (b) a user constant; (c) per-reversal ν' from a cyclic curve.
- Consequence: the ν' value changes the relative weight of shear against normal strain. It can
  change which point is the peak, and so the count itself.

**Q6. Stress vs strain metric.** The paper counts on strain. multifat works in stress (HCF, elastic
strains from E and ν).
- Options: (a) count on the elastic strain tensor with ν' = ν; (b) count on stress with a von Mises
  stress norm.
- Consequence [INFERRED, checked algebraically]: for linear-elastic strains with ν' = ν, Eq. 3
  applied to a strain difference equals exactly $\sigma_{vM}(\Delta\boldsymbol\sigma)/E$. For
  example, uniaxial gives σ/E and pure shear gives √3τ/E. So (a) and (b) give the same count. They
  differ from the paper's plastic-regime count, which uses ν' → 0.5. Using Wang-Brown counting on
  elastic stress is an adaptation and must be documented as such.

**Q7. Range and damage of a non-proportional reversal.**
- The paper does not say how Δγ_max and δε_n are measured along a counted reversal, which may be
  non-contiguous in time and is defined by records of a relative norm.
- Options: (a) end-point difference tensor $\varepsilon(t_E)-\varepsilon(\text{ref})$ projected on
  the plane of maximum shear of that difference; (b) maximum over the reversal's points; (c) path
  length (not supported by the text: Eq. 4 uses norms of differences, not lengths).
- Wang & Brown 1993a defines it; the paper is not supplied. Ask for it before implementing Eq. 6.

**Q8. Reversal mean stress.** "Algebraic average of the maximum and minimum stress in a reversal"
(Part 2) on the maximum-shear plane: over all points of the reversal (records only), or over the
time span ref→peak including the fragments? Not stated.

**Q9. Counting output.** The paper counts reversals (an odd number, 7, in the example) and does not
pair them into cycles. Should multifat report half-cycles with damage $1/(2N_f)$ each?
Recommended, consistent with the paper.

**Q10. Small fragments.** The paper applies no gate or threshold. Tiny fall fragments from sampling
noise produce extra reversals (e.g. P6 here). Should a gate, like `turning_points(gate=...)`, be
added? That would be a repository choice, documented as such.

---

Files:

- this dossier: `B_wang_brown.md`;
- code: `B_checks/code/`
  (`wb_count.py`, `fig3_check.py`, `uniaxial_check.py`, `special_cases.py`, `table2.py`);
- page images and crops: `B_checks/`.

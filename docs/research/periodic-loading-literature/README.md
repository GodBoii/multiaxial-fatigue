# Literature dossiers for arbitrary periodic loading

Extracted on 18 December 2026 from the original papers (library copies, not in the repository) for
[the design note](../arbitrary-periodic-loading.md). Every statement is tagged `[STATED p.X Eq.Y]`
(read in the paper) or `[INFERRED]` (our reasoning or computation). The scripts next to each dossier
recompute the papers' worked examples; run them from their own folder with the repository
environment. These are research notes: nothing here is implemented, and a reproduction here is not
yet a test in `tests/methods/`.

| Dossier | Papers | Reproduced |
|---|---|---|
| [A_shear_amplitude.md](A_shear_amplitude.md) | Papadopoulos 1998; Bernasconi & Papadopoulos 2005; Mamiya & Araújo 2002; Araújo et al. 2011 | Papadopoulos Tables 1-3 exactly; Bernasconi Tables 1, 3, 4 (with the unstated sampling made explicit); Mamiya Tables 1-5 at 0/45/90/180 deg (inferred Crossland calibration); Araújo Fig. 9 |
| [B_wang_brown.md](B_wang_brown.md) | Wang & Brown 1996, Parts 1 and 2 | Eq. 5 on 200 random uniaxial periodic histories equals rainflow with rearrangement; Fig. 3 departs from Eq. 5 (H to P); Table 2 not reproducible (units and nu' not stated) |
| [C_meggiolaro_castro.md](C_meggiolaro_castro.md) | Meggiolaro & Castro 2012, Parts I and II | Part I closed forms and Fig. 5 (aspect ratio fitted, 0.390); Part II Sec. 2, Sec. 4 and the full Sec. 7 Modified Wang-Brown example |
| [D_path_counting.md](D_path_counting.md) | Langlais et al. 2003; Dong et al. 2010; Anes et al. 2014; Bibbo et al. 2022 | Langlais Figs. 2-3 (after correcting index misprints); Dong ASTM example and 300 uniaxial histories; Anes Tables 5-8; Bibbo Table 1 (fitted signal) |
| [E_reviews.md](E_reviews.md) | Susmel & Tovo 2011; Carpinteri et al. 2017 | Susmel & Tovo Tables 1-4 constants and Table 6 tests 9, 11-15; tests 7-8 skip their own Eq. 28 cap |
| [F_va_sources_1.md](F_va_sources_1.md) | Morel 2000; Carpinteri, Spagnoli & Vantadori 2003; Weber, Carmet, Kenmeugne & Robert 1999; Pötter, Yousefi & Zenner 2000; Ahmadi & Zenner 2006 | Morel XC18 block example (with Fig. 10b, not the text's 350 MPa); Weber Fig. 13 curves and Table 3 ratios; no published history reproducible for lives |
| [G_va_sources_2.md](G_va_sources_2.md) | Susmel 2010; Wang & Susmel 2016 (FIS 37); Bannantine & Socie 1992 | Susmel 2010 Eq. 13 and Appendix A derivatives; maximum-variance amplitude equals `mcc` on one harmonic (25 random tensors); Wang & Susmel Table 2 constants; no life reproducible |

## Inconsistencies found in the papers

Each is documented with its evidence in the dossier; none is yet a test.

- Papadopoulos 1998: sign of $\tau_l$ at B and D in Table 2 / Fig. 9a against Eq. 20 (no effect on
  results); "$\sqrt4$" on p. 280; sign of the centre on p. 283.
- Araújo et al. 2011: the error index reproduces only with a near-zero band, not the stated 99 %;
  tests 16-17 contradict their printed constants; $f_{-1}$ of the hard steel 319.9 against 313.9 in
  Mamiya & Araújo 2002.
- Meggiolaro & Castro 2012 Part I: the bound $\lambda_\mathrm{MCE} \le \sqrt2$ is contradicted by its
  own equilateral triangle (1.633); MVE gives $\sqrt2$ for every rectangle; 15 histories announced,
  13 studied.
- Wang & Brown 1996: Fig. 3 extends fragment B to the time of D, against Eq. 5; $\theta$ in Eq. 4 is
  not defined.
- Langlais et al. 2003: Algorithm 1 line 6, Algorithm 2 indices, Eqs. 7 and 11 labels; no rule for a
  three-point stack in Algorithm 3.
- Dong et al. 2010: Fig. 10 caption $\beta = \sqrt3$ for $\beta = 3$; Sec. 5.1 $R^2$ against Fig. 15.
- Anes et al. 2014: Table 5 BC column; Table 9 case 1 against Table 5; Eq. 31 coefficients look
  truncated; case 6, 415 MPa against 434 MPa in the text.
- Bibbo et al. 2022: stated 45 deg phase does not reproduce Table 1; the "$\Delta\tau$" column of
  Table 3 holds amplitudes.
- Susmel & Tovo 2011: SAE 1045 bending $\bar\rho$ 0.993 in the text, 0.933 in Fig. 9a; $\lambda$ 1, 2, 3
  in the text, 0.5 and 0.33 in Fig. 7.

Corrections to E_reviews.md from the originals (F, G), where the 2017 review's account differs:
Morel 2000 accumulates damage through a hardening filter (Eq. 18), not rainflow and Miner;
Carpinteri, Spagnoli & Vantadori 2003 print their nonlinear damage rule (Eqs. 10-12); the Weber et
al. 1999 chapter applies the Global Approach (Fogue 1987, the RFB form, with $\tau_{ha}$ the MCC
radius) and validates Robert's critical-plane criterion, a different one; Pötter et al. 2000 and
Ahmadi & Zenner 2006 do not extend SIH (IMDH damage integral and a microcrack simulation).

Source rules on polygons found in F and G: CARSPA defines $C_a$ as the MCC for periodic loading
(2003 Eq. 7); the Global Approach (RFB form) uses the MCC radius; the maximum variance method
(Susmel 2010) needs vertex times and has an exact per-segment closed form; Bannantine & Socie
(1992) count per plane from vertices only, with a mean normal stress in FS that differs from FS
1988. Their open questions are Q-F1 to Q-F9 and Q-G1 to Q-G10 in the dossiers.

## Decisions for the maintainer

Grouped from the dossiers. The codes in brackets point to each dossier's own list: A*n* is QA*n*
in A, B*n* is Q*n* in B, C*n* is Q-C*n*, D*n* is Q-D*n*, E*n* is item *n* of Section 2.5 in E.

1. **Shear amplitude rules on polygons.** Split `longest_chord` into a chord rule and an MCC rule,
   each criterion following its source (A1). Mean shear on a polygon: the MCC centre (A2). For `rss`
   criteria: map to the maximum rectangular hull, skip, or option only (A3).
2. **Counting family.** Per-plane counting of one scalar (Langlais, Bibbo, Susmel & Tovo),
   equivalent-space counting (Modified Wang-Brown, Dong), or only convex single loops for now
   (D1). With equivalent-space counting: stress or strain space, and the effective Poisson ratio
   (B5, C1); amplitude of each counted event by each criterion's own rule or by the moment of
   inertia (C8).
3. **Periodic conventions.** Start point and tie rule for the maximum (B2, C3, D4); closing the
   period back to the start (B3); half cycles left over weigh 0.5 per period or are rearranged
   away (C5, D7); distance tie tolerance (C10).
4. **Vertex times.** Whether the `Paths` sheet carries times (E1). Without them, variance-based
   planes (MWCM under variable amplitude, MMCCM, PBP, Morel 2000) and Bibbo's windows are undefined
   on polygons, and those criteria are skipped there.
5. **Scope per criterion.** Confirm that criteria with only third-party extensions are skipped on
   non-harmonic paths (E4); which MWCM runs there, the 2011 fatigue-limit branch or the finite-life
   branch with $D_\mathrm{cr}$ (E2).
6. **Reproduction tests.** Which of the reproduced examples become `tests/methods/` cases, and the
   strict `xfail`s for the confirmed inconsistencies (A6, E3, B1).

### Decided on 18 December 2026

- **Chord or circle (A1):** split `longest_chord` into a chord rule and an MCC rule. Each criterion
  takes the rule its own source uses, checked on the original. Under the MCC rule the mean shear is
  the MCC centre (A2). On harmonics both rules give the same numbers; the regression snapshot must
  confirm it.
- **Counting (D1, C1):** phase 1 accepts only convex single-loop polygons, without counting, as a
  declared repository choice; this covers Kim 2004 and Gates & Fatemi 2017. Phase 2 implements the
  Modified Wang-Brown algorithm of Meggiolaro & Castro in the deviatoric stress space. The
  remaining choices (C2-C10, D7) are taken when phase 2 starts.
- **Vertex times (E1):** an optional time column in `Paths`. Without it, the criteria that need time
  (variance-based planes, Bibbo windows) raise `LoadingScopeError`.
- **`rss` criteria (A3):** skipped on non-harmonic paths (`LoadingScopeError`), consistent with Q2.

## Papers still needed

- Wang & Brown 1993 and 1994 (cited by Wang & Brown 1996 for the details of the counting).
- Mamiya, Araújo & Castro 2009 (prismatic hull for general paths).
- For the source rules of the criteria (DOIs from Crossref, in E_reviews.md): Morel 2000
  (10.1016/s0142-1123(99)00118-8); Carpinteri, Spagnoli & Vantadori 2003
  (10.1046/j.1460-2695.2003.00620.x); Bannantine & Socie 1992 (10.1520/stp24163s); Weber et al.
  1999 (10.1016/s1566-1369(99)80017-x); Susmel 2010 (10.1016/j.ijfatigue.2010.05.004); Wang &
  Susmel 2015 and 2016 (10.3221/igf-esis.33.38, 10.3221/igf-esis.37.32, open access); Pötter
  2000 (10.1520/stp13503s); Ahmadi & Zenner 2006 (10.1016/j.ijfatigue.2005.09.015).
- Zenner, Heidenreich & Richter 1983 and 1985, and the 1980 Konstruktion report (data).

# Provenance of the experimental workbooks (draft)

Sources, row counts and known issues of the workbooks. The active folder holds the revised
October 2026 collection (upstream 71eaac3, numbered files) plus two batch workbooks and the edits listed in
[October 2026 collection](#october-2026-collection-upstream-71eaac3); the sections after it describe the
previous four workbooks (now in `archive/pre-dataset-migration/` as upstream archived them, and with our
2026-10-18 edits in commit 23e1dfe). Counts are for the `Dataset`
sheet. "Plain" means `Notched = No`; "failures" means `Run out = No`. Page numbers are physical PDF pages of
the versions of record. Rows are **digitised** when they were read off a figure: their cycle counts are
non-integer, and this holds for every row in such a group.

Open decisions are listed at the end of each section; every changed cell carries an Excel comment.

**Overlay layer.** Eleven workbooks carry corrections that are not in their supplied files: `1_Ti6Al4V_Meneghetti`,
`2_CX18`, `3_25CrMo4`, `4_30NCD16`, `5_34Cr4`, `6_42CrMo4_Santus`, `7_982FA`, `8_AISI316L`, `13_S65A`,
`14_42CrMo4_Reis` and `Al7075_T6` (the list is `src/multifat/imp/overlay_files/`). Those files are kept byte-identical to the
version their source supplied (`upstream` 71eaac3 and later). Each correction is a machine-readable
operation in `src/multifat/imp/overlay_files/<stem>.overlay.json`, with its decision and source, the value it replaces
(checked on every application) and the SHA-256 of the file it applies to. The importer applies it in
memory when the file is read, so the data are those of the revised workbooks; `--no-overlay` gives
the supplied data. The cell-level changes below are the human-readable record of the same operations.
The equivalence (as supplied plus overlay equals the revised workbook, same dataset fingerprint) is
tested in `tests/test_dataset_overlays.py`.

## October 2026 collection (upstream 71eaac3)

Merged on 2026-10-19 (decision d054). Twelve revised workbooks (`1_` to `13_`, upstream 71eaac3) plus the retained
`Al7075_T6.xlsx`; the material ID is the file name without its number. The revised Summary has no fitted
constants (they are calibrated by the pipeline, or read from `Calibrations/` with `--constants`).

What the revised files contain compared with the previous workbooks (`tools/audit_dataset_migration.py`):

| Material | Revised file | Change from the previous workbook |
|---|---|---|
| 42CrMo4_Santus | `6_42CrMo4_Santus.xlsx` | Santus and Benedetti rows only (45 plain failures, 11 run-outs); the Anes/Reis rows (Su 1100 batch) are not in it |
| Ti6Al4V | `1_Ti6Al4V_Meneghetti.xlsx` | Meneghetti 10 failures and 4 Delahay run-outs (removed by overlay, d109); the 48 Berto failures are not in it |
| AISI316L | `8_AISI316L.xlsx` | Janssens and Braun rows as originally supplied (without N6, N8 and our E, nu) |
| Al7075_T6 | `Al7075_T6.xlsx` | measured data unchanged; Summary coefficient cells removed |
| eight new materials | `2_`-`5_`, `7_`, `10_`-`13_` | En3B and GJS600 notched only; CX18, 30NCD16, 25CrMo4, 982FA, 34Cr4, GGG60 and S65A have only fatigue-limit rows (`Run out = Yes` at the endurance basis) |

### Edits of 2026-10-19 (Excel COM, comment on every changed cell)

| Workbook | Change | Source | Decision |
|---|---|---|---|
| `14_42CrMo4_Reis.xlsx` (new) | the 29 Anes/Reis rows of the previous 42CrMo4_Santus.xlsx (25 failures, 4 run-outs, including N1), in the revised layout; Summary rows Anes IJF 58 and FFEMS 37 with E 206000, nu 0.3, Su 1100, Sy 980 and the strain-life constants sigma_f 1154 MPa, b -0.061, epsilon_f 0.180, c -0.53 (new Summary columns) | Anes et al., IJF 58 (2014) Table 1 p. 2 | d055 |
| `15_Ti6Al4V_Berto.xlsx` (new) | the 48 Berto rows of the previous Ti6Al4V_andrea_(AXIAL).xlsx; Summary E 110000, nu 0.3, Su 978, Sy 894, fatigue limits 475.74 / 388.25 MPa at 2e6 cycles, R = -1 | Berto et al., FFEMS 38 (2015): Table 1 p. 3, text p. 9, Table 3 p. 5 | d055 |
| `8_AISI316L.xlsx` | N6: torsional phase 90 on Non_prop_1-11; N8: the 8 Janssens Table 4 rows (Uniaxial_10-14, Torsional_8-9, Non_prop_12), removed again on 2026-12-10 (d128: not in the author's corrected workbook) | Janssens 2018 Table 4 p. 4 | d056, d128 |
| `8_AISI316L.xlsx` | Summary: Janssens E 193000, nu 0.3; Braun E, nu set to Null (were 219000 / 0.29) | Zhu et al. 2019 p. 8; Braun 2024 p. 8 gives 219 GPa / 0.29 as the X-ray elastic constants of the (220) planes for residual stresses, not bulk values | d056 |
| `8_AISI316L.xlsx` | Braun plain rows: Mean AXIAL stress Null -> sigma_a (17 rows) | R = 0 tests, Braun 2024 Fig. 13(i); values of the previous workbook (load ratio 0) | ruling, see below |
| `2_CX18`, `4_30NCD16`, `3_25CrMo4`, `7_982FA` | nu Null -> 0.3 on every Summary source row | Dubbel, 21st ed. (2004), Part C, Hooke's law, PDF p. 123 ("nu_Stahl = 0,30"); not given in the FatLim tables (Boehme & Papuga 2024 Table 1) | d059 |

Rows are copied by header, with the previous workbook's cached values; a legacy `Null` stress or phase is
written as 0 (the legacy convention for an inactive component or an in-phase load). Every copied row was
checked to give the same stress tensors and phases as before. With the Braun mean stresses restored,
AISI316L has 39 plain failures and 13 run-outs, as before the merge.

The Braun mean stresses are not covered by d056: in the revised format an empty or `Null` stress is
unavailable loading and excludes the row (upstream rule, ported), so the 17 Braun plain rows were dropped.
They are R = 0 tests whose mean stress the previous workbook computed from the load ratio; restoring it was
confirmed by T. Grossi on 2026-10-19 (decision d061).

### Open questions on revised workbooks

- 42CrMo4 and Ti6Al4V: confirm whether the Anes/Reis and Berto rows should remain separated as distinct batch workbooks
  (`14_42CrMo4_Reis.xlsx` and `15_Ti6Al4V_Berto.xlsx`) or consolidated into the primary files.
  For 42CrMo4 they stay separate: the three workbooks are the batches compared in issue #71.
- AISI316L: the Braun Summary row gives 387.8 MPa as tensile fatigue limit at R = 0; Braun Fig. 13(i)
  prints it as the stress range Delta sigma_R,50% at 1e6 cycles (amplitude 193.9 MPa). Averaged with
  Janssens' 241 MPa (R = -1) it gives Sigm1 = 314.4 MPa, which the importer does not use (stress-ratio
  check), so models needing Sigm1 skip AISI316L. Its reference cell also holds a pasted Delahay title.
- AISI316L: the Janssens non-proportional rows have torsional phase 0, Table 4 says 90 deg (N6), and the 8
  Table 4 points of N8 are missing.
- CX18: 3 of its 5 rows are identical to 30NCD16 rows (Lasserre & Froustey 1992), and its Summary names
  30NCD16. Same steel?
- CX18: Summary cell M2 (K) refers to another workbook (`[1]!Tabella1`); its cached 1.578 is stale and a
  full recalculation gives `#REF!` (the importer does not read K; the cell was left as supplied).
- 25CrMo4: E = 127000 MPa (Troost 1987 row) is low for a steel; FatLim lists no E.
- Ti6Al4V: the Delahay row (Ti64Al4V, Su 1090, Sy 980) is averaged with Meneghetti (Su 980, Sy 915).
  Resolved 2026-11-11 (decision d108): `src/multifat/imp/overlay_files/1_Ti6Al4V_Meneghetti.overlay.json` sets the
  Delahay row to `Null` and the Average and
  standard-deviation rows to the Meneghetti values: E 110000, nu 0.3, Su 980, Sy 915, Sigm1 500,
  Taum1 422.5 MPa (2e6 cycles, R = -1). `--no-overlay` returns the supplied averages.
- Ti6Al4V: the 4 Delahay rows (Dataset rows 58-61, `Run out = Yes`) are median staircase endurance
  limits of annealed Ti-6Al-4V (Delahay & Palin-Luc 2006, Table 2), not run-outs; 652 and the two
  combined rows are plane bending, not axial, and the torsion limit is 411, not 441 MPa. Resolved
  2026-11-11 (decision d109): the overlay clears the 4 rows (`drop_case`).
- Fatigue-limit datasets: are the `Run out = Yes` rows the fatigue-limit states at the stated cycle basis?
  They are assessed as such (fatigue index error).
- Fatigue-limit datasets: the pure R = -1 rows do not match the Summary limits used as reference, so the
  fatigue index errors mostly measure that mismatch until it is resolved:
  - CX18: rows 2-3 give 310 / 179 MPa, as FatLim's XC18 (Boehme & Papuga 2024 Table 1: 332 / 186 MPa),
    but the Summary holds the 30NCD16 values 710 / 450 MPa. Resolved 2026-11-30 (d121): the overlay sets
    the XC18 values of Lasserre & Froustey 1992 (Tables 2 and 4: Rm 520, Re 350, E 210000, 310 / 179 MPa)
    and the phases 0 and 45 deg of Table 4 for the two 230 / 133 MPa limits (supplied: 60 and 90 deg).
  - 30NCD16: rows 2-3 give 710 / 450 MPa (Summary average 685 / 430 over the 1992 and 1989 papers); rows
    12-16 give 310 / 179 MPa and the combined XC18 limits of Table 4 again. Resolved 2026-11-30 (d121):
    the overlay clears rows 12-16.
  - CX18, 30NCD16: the 1992 rows are labelled `AXIAL` in `derived from (AXIAL/BENDING) load`, but
    Lasserre & Froustey 1992 (pp. 114-115) combine bending and torsion. Resolved 2026-12-03 (d122): the
    overlays record `BENDING` on those rows and `bending` in a new Summary column `Axial fatigue limit
    loading`. Resolved 2026-12-09 (d123) for the 1989 paper (doi:10.1016/0142-1123(89)90436-2): Summary row 3
    is `plane bending`, Dataset rows 29-39 (its Table 1) `BENDING`. Rows 17-28 are not in that paper: source
    open (possibly Froustey's 1987 thesis). Resolved 2026-12-09 (d127): row 20 (a copy of row 7) and rows 29,
    36-39 (the 1992 tests of rows 6, 8-11 published again in 1989) are cleared; 27 limit states remain.
  - S65A: rows 2 and 7 give 866 / 541 MPa against a Summary of 583.8 / 370.7 MPa. Resolved 2026-12-09 (d124):
    the rows are the 11 smooth variants of Bomas et al. 2010 (SAE 52100 bainitic, doi:10.1111/j.1460-2695.2009.01423.x,
    Table 3), while the Summary held Gough's S65A steel; the overlay sets the Bomas values (Rm 2467, Rp0.2 2115,
    E 202000, 866 / 541 MPa at 1e7) and corrects the mean stress of row 5 (R = 0.5: 1251, not 1668 MPa).
  - 34Cr4: rows 2-3 give 410 / 256 MPa; the Summary averages three sources (439.3 / 290 MPa). Resolved 2026-12-10 (d129): the three batches
    are separate datasets (`5_34Cr4` = Heidenreich et al. 1984 with 410 / 256 MPa from its rows 2-3, as in
    Papadopoulos et al. 1997 Table 2; `21_34Cr4_Zenner1983`; `22_34Cr4_FKM105`, written by `tools/split_34cr4.py`).
  - GGG60: the axial amplitudes (e.g. 549.8 MPa with a static shear) are about twice the Summary 275 MPa;
    are they ranges?

## Material class of every workbook (d147, 16 December 2026)

Every overlay adds a Summary column `Material class` (header, each source row and the Average row),
so that family-specific empirical estimates are applied only where they hold (issue #176):

| Class | Workbooks |
|---|---|
| steel | `2_CX18`, `3_25CrMo4`, `4_30NCD16`, `5_34Cr4`, `6_42CrMo4_Santus`, `7_982FA`, `8_AISI316L`, `10_En3B`, `13_S65A`, `14_42CrMo4_Reis`, `16_42CrMo4_FABEST`, `19_42CrMo4_FABEST_bar`, `20_34CrNiMo6_Pallares`, `21_34Cr4_Zenner1983`, `22_34Cr4_FKM105`, `26_Cr5_WorkRoll_Kim`, `27_AISI316L_Braun` |
| cast iron | `11_GJS600`, `12_GGG60` |
| aluminium alloy | `Al7075_T6`, `18_Al7075_T651_Wang`, `23_Al2024_T3_Gates`, `24_Al6082_T6_Susmel`, `25_Al7075_T651_Karolczuk` |
| titanium alloy | `1_Ti6Al4V_Meneghetti`, `15_Ti6Al4V_Berto`, `17_Ti6Al4V_Delahay` |

Thirteen workbooks had no overlay before; theirs holds only this column. Every dataset fingerprint
changes with it (the class is a material property); the supplied files are unchanged.

A workbook with an overlay is re-saved in memory before its Dataset sheet is read, which can change
the last binary digit of a formula cell. For `15_Ti6Al4V_Berto`, which had no overlay before, this
moves a few stresses by less than 1e-12 (relative) and therefore changes their `Case_id` and
`Observation_id` hashes; no reported number changes at the printed precision.

## 27_AISI316L_Braun.xlsx: the Braun rows of 8_AISI316L as their own batch (d160, 21 December 2026)

**Decision (maintainer, issue #24).** Janssens 2018 (SA-312 316L tubes) and Braun et al. 2024
(hot-rolled 316L sheet, Mater. Des. 244, 113122, doi:10.1016/j.matdes.2024.113122) are different
batches under the author rule (d101). Until now the 59 Braun rows of `8_AISI316L` were assessed with
Janssens' constants (Su 585, Sigm1 271.6, Taum1 144 MPa).

- `8_AISI316L`: the overlay clears the 59 Braun Dataset rows (rows 29-87, `drop_case`, each checked
  against its authors and specimen name) and the R = 0 limit of the Braun Summary row (387.8 MPa,
  1e6 cycles, R = 0). The dataset keeps Janssens' 17 failures and 10 run-outs; its constants are
  unchanged (the importer used only Janssens' R = -1 row).
- `27_AISI316L_Braun.xlsx` is built by `tools/build_braun_aisi316l.py` from the supplied
  `8_AISI316L.xlsx` (SHA-256 checked). Only the base material in plain specimens is kept
  (maintainer, 21 December 2026): the 17 plain wrought rows (14 failures, 3 run-outs; Fig. 13(i),
  R = 0, 8 Hz, sigma_a = sigma_m = Delta sigma_nom / 2, round specimens d = 4 mm, Fig. 2), with
  every column as cached in the supplied file, and the Braun Summary row (E and nu Null, d056;
  reference cell reduced to the DOI, the supplied cell also holds a pasted Delahay title). The
  paper's PBF-LB/M and WAAM specimens were never imported; the 42 notched wrought rows are left
  out (outside the scope of the plain-specimen criteria).
- Check on the paper (library copy supplied by the maintainer, not committed): the Basquin fit
  (Eq. 2, log N on log Delta sigma) of the 13 digitised failures below 1e6 cycles (the paper
  leaves out failures between 1e6 and 2e6) gives Delta sigma_R,50% = 384.6 MPa and k = 7.84,
  against 387.8 MPa and k = 8.33 in Fig. 13(i): within digitisation (`tests/test_braun_dataset.py`).
  The material constants (Su, Sy) are those of ref. [35] of the paper, not printed in it; they stay
  Null.
- The notched rows, left out, differ from Tables 5-6 (p. 13) in 10 cells, recorded for whoever
  imports them: V-notched (Table 5) row 5 N 261,733 (table 281,733), row 14 Delta sigma 206 (208),
  run-outs 2,591,273 (2,571,273), 2,673,283 (2,673,288), 170 MPa / 2,700,129 (180 MPa), 180 MPa /
  2,770,129 (170 MPa / 10,000,000), 190 MPa / 1e7 (200 MPa); U-notched (Table 6) 306 (308), 293
  (283), 2,596,329 (2,598,329).
- Content: no R = -1 limits, no Su or Sy and no bulk E or nu, so the methods that need them, or an
  R = -1 uniaxial design set, skip this dataset; it is not in the homepage ranking. Material
  class: steel (overlay, d147).

## 3_25CrMo4.xlsx checked on Troost, Akin & Klubberg 1987 (16 December 2026)

**Source.** Troost, Akin & Klubberg, Konstruktion 39 (1987) H. 12, 479-488 (library copy supplied by
the maintainer, scanned; not committed). Table 1 (p. 482): 25CrMo4 hollow specimens (Fig. 1:
D_a 33.6, D_i 32.0, L_0 40 mm), Rm 801, Rp0.2 672 MPa, E 2.17e5 MPa (means of 8 tubes); staircase
limits (P = 50 %, N_G = 2e6, 20 Hz): sigma_W 340 (20 tubes), sigma_zSchw 600 (6 tubes + 20 bars),
tau_W 228 MPa (15 tubes). Table 2: 11 series of three synchronous sinusoidal stresses sigma_x,
sigma_y (tangential, from internal pressure) and tau_xy, about 15 specimens each.

| Workbook row | Series | Loading (ratios to sigma_xa or sigma_W) | sigma_xA50 (MPa) | Agreement |
|---|---|---|---|---|
| 2, 3 | 1/1, 1/2 | sigma_ya = sigma_xa, tau = 0.5 sigma_xa, sigma_xm = sigma_W, sigma_ym = 0.65 sigma_W; phases (60, 90), (180, 90) | 205.0, 185.0 | equal |
| 4-11 | 2/3-2/10 | sigma_ya = 0.75 sigma_xa, tau = 0.5 sigma_xa, sigma_xm = 0.75 sigma_W, sigma_ym = 0.62 sigma_W | 207.5-223.6 | equal |
| 12 | 3/11 | as Lastfall 2 with tau_m = 0.26 sigma_W, phases (90, 135) | 215.0 | **axial mean**: 0.75 sigma_W = 255 MPa in Table 2 and in the caption of Fig. 3; the workbook (and FatLim row 280) has 170 MPa |

Findings and decisions (maintainer, 16 December 2026, d146):

- **E.** The Summary has E = 127000 MPa; Table 1 gives 2.17e5 MPa (first digits swapped):
  corrected by overlay to 217000 MPa.
- **Row 12 (series 3/11).** Axial mean corrected by overlay to 255 MPa (load ratio and axial load
  updated with it). The workbook row no longer matches FatLim row 280, which has the same 170 MPa.
- **Rows 2-4.** Rows 2-3 are Lastfall 1 (1/1, 1/2) and row 4 is 2/3 of Table 2: they are tests of
  this paper. FatLim has neither Lastfall 1 nor 2/3; its row 281 (218.8 MPa, phases 0/0) is not in
  Table 2.
- **Radial channel.** The paper treats the thin-walled tube as a biaxial plane stress state at the
  surface (Eq. 1: sigma_x, sigma_y, tau_xy); no radial stress is used. The workbook's "RADIAL"
  columns hold the tangential stress (hoop slot), consistent with this.
- The workbook enters the limit states with N = 1e6 cycles; the paper's limit life is
  N_G = 2e6 (the Summary has 2e6). First left unchanged; corrected by overlay to 2e6 on the 11 rows
  (d157, 21 December 2026, issue #24), so the classifier no longer reports them as run-outs stopped
  below the reference life. The default dataset fingerprint (failures only) is unchanged.

**FKM-105 (Table 3).** Table 3 lists, as data of others, six series of Heidenreich, Zenner and
Richter on 34Cr4 tubes (D 34, d 32, L_0 50 mm; Rm 710, Rp0.2 550, sigma_W 343, sigma_zSchw 530,
tau_W 204 MPa; N_G = 1.5e6, 15 Hz) with sigma_ya/sigma_xa = 1, tau_xa/sigma_xa = 0.47 and
sigma_xm = sigma_ym = 1.22 sigma_xa: the nominal description that `22_34Cr4_FKM105` keeps (d141).
They are workbook rows 35-40 (Hei08-Hei13; 205, 175, 181, 195, 180 and 192 MPa; the workbook has
205.1 for row 35). Reference [26] of the paper identifies FKM-Heft 105: Heidenreich, Zenner &
Richter, *Schubspannungsintensitaetshypothese - Dauerschwingfestigkeit bei mehrachsiger
Beanspruchung*, Abschlussbericht IABG-Vorhaben Nr. 59, Forschungskuratorium Maschinenbau, Heft 105,
Ottobrunn 1983.

## 25_Al7075_T651_Karolczuk.xlsx (Karolczuk, Kluger & Palin-Luc 2021, added 2026-12-16)

**Source.** Karolczuk, Kluger & Palin-Luc, Int J Fatigue 147 (2021) 106174,
doi:10.1016/j.ijfatigue.2021.106174 (paper supplied by the maintainer; found through the Chen et
al. 2024 index, issue #65). Transcription: `sources/Karolczuk2021/al7075_t651_table1.csv`
(Section 2.1 properties, Table 1 tests, Table 2 Kohout-Vechet curves). Built by
`tools/build_karolczuk_al7075.py`; `tests/test_karolczuk_dataset.py` reproduces the coefficients
of determination of Table 2 (0.909 and 0.977) from the transcribed failures and the printed
curves. Cross-check with the Chen et al. 2024 files of this material: 72 lives equal, 4 are the
means of two repeated tests (Chen averages repetitions), and 4 Chen files carry amplitudes that
differ from Table 1 (e.g. bending 254 MPa stored as 327 MPa); the page is followed.

**Scope (d145).** 7075-T651 extruded bar (16 mm, banded microstructure), smooth hourglass
specimens (gauge diameter 9-11 mm, Kt 1.04 bending, 1.02 torsion), R = -1 sinusoidal loading at
5-30 Hz, life = 20 % stiffness drop. A different batch from `18_Al7075_T651_Wang`.

| Series | Tests | Run-outs |
|---|---|---|
| plane bending | 21 | 2 |
| torsion | 21 | 2 |
| in phase, tau_a/sigma_a = 1.02 | 20 | 0 |
| in phase, tau_a/sigma_a = 0.50 | 20 | 0 |

Nominal stress amplitudes as printed (Kt not applied); bending in the axial column with
"derived from" = BENDING (gradient not modelled, as d122).

**Summary.** E 72000, Su 560, Sy 504 MPa (Section 2.1); nu = 0.33, not given by the paper
(declared value, as d144). Sigm1 = 234.5 MPa (plane bending) and Taum1 = 127.4 MPa are the
authors' Kohout-Vechet curves at 1e6 cycles (repository choice, d142).

**Open points.**
- All multiaxial tests are proportional: the dataset tests the axial-torsion interaction, not
  the out-of-phase response.
- The torsion curve falls below the 101 MPa run-outs beyond about 3e6 cycles (asymptote
  72 MPa): the Kohout-Vechet fits use the failures only.
- Taum1/Sigm1 = 0.54 at 1e6 cycles (0.46 at 2e6), low for an aluminium alloy; the bending values
  are nominal surface stresses of a gradient loading.

## 24_Al6082_T6_Susmel.xlsx (Susmel & Petrone 2003, added 2026-12-15)

**Source.** Susmel & Petrone, in Carpinteri, de Freitas & Spagnoli (Eds.), *Biaxial/Multiaxial
Fatigue and Fracture*, ESIS Publication 31, Elsevier 2003, pp. 83-104,
doi:10.1016/S1566-1369(03)80006-7 (library copy supplied by the maintainer, scanned pages; found
through the Chen et al. 2024 index, issue #65). Transcription:
`sources/Susmel2003/al6082_t6_tables.csv` (properties of p. 88, the Woehler curves of Fig. 13 and
the 44 tests of Tables 2-5, read on the page images). Built by `tools/build_susmel_al6082.py`;
`tests/test_susmel_dataset.py` reproduces the Fig. 13 curves from the transcribed tests
(bending k = 6.968 against 6.98, 66.51 against 66.5 MPa; torsion 7.996 against 7.99, 76.77
against 76.8 MPa).

**Scope (d144).** Extruded 6082-T6 bar (slightly anisotropic), solid polished specimens
(d = 20 mm), fully reversed plane bending and torsion, 4 Hz, force control, life = 2 % bending or
torsion stiffness drop, all 44 specimens failed:

| Table | Loading | Tests | Workbook stresses |
|---|---|---|---|
| 2 | bending | 8 | nominal: bending amplitude only (design set) |
| 3 | torsion | 8 | nominal: shear amplitude only (design set) |
| 4 | bending-torsion, lambda > 1, delta about 0 and 126 deg | 6 + 6 | as printed (measured) |
| 5 | bending-torsion, lambda < 1, delta about 0 and 90 deg | 7 + 9 | as printed (measured) |

The printed values of Tables 2-3 carry small means (up to 7 MPa) and a parasitic cross component
(3-5 MPa shear in bending; 13-24 MPa bending in torsion, from the plays of the ball-socket joints,
p. 90). The authors' own curves of Fig. 13 are fitted on these measured stresses (p. 101; the
reproduction confirms it). The workbook keeps them in the assessed tests and sets them to zero in
the calibration tests, so that these form R = -1 design sets (maintainer, 15 December 2026); the
Fig. 13 reference strengths move by at most 0.5 %.

**Summary.** E 69400, Su 343, Sy 301 MPa (p. 88; the lowest recorded curve, Fig. 4, gives
Sy = 252 MPa); nu = 0.33, not given by the paper: a declared repository value (maintainer,
15 December 2026, d144), so that the strain-based criteria run. Sigm1 = 2 x 66.5 =
133.0 MPa (plane bending) and Taum1 = 76.8 MPa, the Fig. 13 curves at N_Ref = 2e6 cycles
(repository choice: the paper gives no fatigue limits).

**Open points.**
- Waveform not stated; the crossplots of Fig. 6 are a line and an ellipse, as for sinusoidal
  signals, so one harmonic per channel is used.
- Bending carries a stress gradient (d = 20 mm), not modelled (as d122).
- Figure labels that differ from Table 5 (P35BT10, P27BT6/P28BT7) and the swapped phase legend of
  Fig. 14 are listed in the transcription header; the tables are used.

## 23_Al2024_T3_Gates.xlsx (Gates & Fatemi 2017, added 2026-12-15)

**Source.** Gates & Fatemi, Int J Fatigue 100 (2017) 322-336, doi:10.1016/j.ijfatigue.2017.03.042
(paper supplied by the maintainer; found through the Chen et al. 2024 index, issue #65).
Transcription: `sources/Gates2017/al2024_t3_table2.csv` (Table 1 properties and strain-life
constants; the 52 tests of Table 2). The text layer of the PDF prints the minus sign as a control
character: the negative means of the three strain-controlled uniaxial tests (-9.1, -10.8,
-14.9 MPa), the four STSA tests with a compressive static stress (-92, -150 MPa) and the negative
exponents of Table 1 were read on the page image. Built by `tools/build_gates_al2024.py`;
`tests/test_gates_dataset.py` checks the printed von Mises amplitudes and ratios k against the
transcribed stresses.

**Scope (d143).** 2024-T3, thin-walled tubes (outer 29 mm, inner 26 mm, polished inside and out),
fully reversed paths, stresses at the outer surface (midlife values):

| Path | Tests | Run-outs | Workbook |
|---|---|---|---|
| uniaxial | 12 (3 strain-controlled) | 3 | yes |
| torsion | 15 (2 strain-controlled) | 0 | yes |
| in-phase, k = 0.58-0.62 | 6 | 0 | yes |
| 90 deg out-of-phase, k = 0.58-0.61 | 7 | 0 | yes |
| cyclic torsion with static axial stress (STSA), +-92 and +-150 MPa | 8 | 0 | yes |
| triangular path (Fig. 5), k = 0.5 and 2 | 4 | 0 | yes, since d153: Paths sheet, vertices (-sigma_a, 0), (sigma_a, tau_a), (sigma_a, -tau_a), appended after the other rows |

**Summary.** E 73.4 GPa (Table 1; the text of Section 2 says 73.7 GPa), nu 0.343, Su 495, Sy 330 MPa,
strain-life constants of Table 1 on reversals (sigma_f 1194 MPa, b -0.133, epsilon_f 0.066,
c -0.445, tau_f 439 MPa, b0 -0.078, gamma_f 0.834, c0 -0.705). Sigm1 = 173.4 and Taum1 = 141.6 MPa
are the authors' Basquin strengths at 1e6 cycles, sigma_f (2N)^b and tau_f (2N)^b0 (repository
choice, d142/d143: the paper gives no fatigue limits).

**Open points.**
- Life is crack initiation defined as a 3 % change of the displacement or rotation amplitude
  (cracks of about 10-15 mm), recorded as "stiffness decrease".
- The shortest lives (128-819 cycles, strain-controlled, amplitudes above the cyclic yield
  strength 415 MPa) are low-cycle fatigue; the repository builds strains elastically from E and nu.
- Taum1/Sigm1 = 0.82, high for an aluminium alloy; the 170-174 MPa uniaxial run-outs lie about at
  Sigm1.
- d153 (19 December 2026): the workbook was rebuilt by `tools/build_gates_al2024.py` with the four
  triangular tests; the 45 single-harmonic failures and 3 run-outs are unchanged (bitwise), the
  overlay points to the new file. With them, FS reproduces the lives of Fig. 6
  (`tests/methods/test_gates2017_fig6.py`).

## 26_Cr5_WorkRoll_Kim.xlsx (Kim et al. 2004, 5 % Cr work roll steel; transcribed 15 December 2026, imported 19 December 2026)

**Source.** Kim, Nam, Kwak & Hwang, Int J Fatigue 26 (2004) 683-689,
doi:10.1016/j.ijfatigue.2003.11.005 (paper supplied by the maintainer). Transcription:
`sources/Kim2004/work_roll_steel_tables.csv` (properties of Section 2; Table 2: 19 uniaxial tests
in four series, means 0, 300, -100 and -300 MPa, and 6 torsion tests; Tables 3-4: 17 fully
reversed axial-torsional tests with measured phases 7-108 deg). The minus signs of Table 2 were
read on the page image (text extraction drops them). Solid specimens, d = 6 mm, ground and
polished, HRC 64-65, load control, triangular waveform, all tests to separation.

**Workbook (d153, after d142 and d151).** Built by `tools/build_kim_work_roll.py`; checked by
`tests/test_kim_dataset.py`. Every test is a closed polygonal path in the Paths sheet: the peaks of
the triangular axial and shear waves over one period, at the measured phase. The 25 tests of
Table 2 are segments, stored as the sinusoid of the same extrema; the 17 combined tests are convex
parallelograms (4 vertices). Summary: E 197 GPa, Su 1400, Sy 900 MPa; nu = 0.3, not given by the
paper (declared, maintainer decision of 19 December 2026); Material class steel (overlay, d147).
Sigm1 = 536.6 and Taum1 = 650.8 MPa are the repository's Basquin fits of the R = -1 series U1
(6 tests, 290-128 175 cycles) and T (6 tests, 8 595-1 017 325 cycles) at 1e6 cycles (d142): the
torsion value is interpolated, the axial one extrapolated about one decade.

**Open points.** t_-1/f_-1 = 1.21: the torsional strength exceeds the axial one at 1e6 cycles, as
the data show (T-650 reaches 1.0e6 cycles, U1-650 1.0e5). Criteria with a validity range on this
ratio are skipped (`MaterialScopeError`). Section 5 quotes a test at Delta sigma = 350 MPa,
R = 0.125 that matches no row of Table 2. The Chen et al. (2024) files of these tests scale the
R = -1 uniaxial and torsion peaks by pi/2 (`docs/research/chen2024-dataset-assessment.md`).

## Load cases matched with FatLim, 15 December 2026

The 286 FatLim load cases of Papuga et al. (2018), doi:10.1111/ffe.12822, are in
`tests/data/papers/cizova2021_fatlim.csv` (redistributed with the permission of J. Papuga, without
FatLim item IDs). `tools/crosscheck_fatlim.py` matches each limit state of the fatigue-limit
workbooks (with overlays) to a FatLim case by its loads: amplitude and mean of the axial, hoop,
radial and torsion channels within 1 MPa, phases against the axial channel within 1.5 deg.

| Workbook | Limit states | Matched FatLim cases | FatLim R = -1 limits | Workbook rows without a FatLim case |
|---|---|---|---|---|
| `13_S65A` | 11 | 9 (rows 34-42) | 866 / 541, as the workbook | 2, 7: the R = -1 references |
| `5_34Cr4` (HRZ) | 20 | 12 (rows 172-183) | 410 / 256, as the workbook (d129) | 2, 3 (references); 5, 6, 7, 10, 12, 20 |
| `3_25CrMo4` (TAK) | 11 | 8 (rows 273-280) | 340 / 228, as the workbook | 2, 3, 4 |
| `4_30NCD16` | 27 | 11 (rows 99-110 but 106) | **695 / 415** (workbook Summary 685 / 430, reference rows 710 / 450) | 2, 3 and 14 more |
| `22_34Cr4_FKM105` (Hei) | 15 | none (see below) | 343 / 204 | all |
| `12_GGG60`, `2_CX18`, `7_982FA` | 27, 5, 10 | none: FatLim holds other test series of these materials | – | all |
| `21_34Cr4_Zenner1983`, `20_34CrNiMo6_Pallares`, `17_Ti6Al4V_Delahay` | 6, 9, 4 | none: not in FatLim | – | all |

Findings:

- **34Cr4 (HRZ).** The 12 FatLim items (Böhme & Papuga 2024 count 12) are 12 workbook rows, which
  explains the "12 against 20" of the section below: the two R = -1 references and six more rows
  are not in FatLim: 218 / 218 and 122 / 244 MPa in phase, 382 / 95 in phase and 380 / 95 at
  90 deg, 315 / 157.5 at 120 deg, and 354 MPa axial with a static torsion of 177 MPa. Whether
  FatLim left them out (other batch, repeated test) or the workbook adds them needs Heidenreich,
  Richter & Zenner (1984).
- **25CrMo4 (TAK).** Eight workbook rows are FatLim cases. Rows 2-4 (hoop mean 221 MPa with
  axial mean 340 MPa, and one row at axial mean 255 MPa) match none; FatLim has twelve other cases
  with the same limits (rows 216-226 and 281: biaxial normal-stress and normal-shear paths) that
  the workbook does not hold. Rows 2-4 and the radial channel: checked on Troost, Akin & Klubberg
  (1987), section "3_25CrMo4.xlsx checked on Troost" (d146).
- **34Cr4 FKM-105 (Hei).** FatLim gives the stresses of the pressurised tube with hoop ≈ 0.97 times
  the axial stress and a radial stress of about -0.06 times the axial mean (e.g. FatLim row 157:
  axial 225 / 274.5, hoop 218.3 / 266.3, radial 13.2 / -16.1 MPa); the workbook has hoop = axial and
  no radial stress, so no case matches within 1 MPa. Matched on the axial and torsion channels
  (and the hoop phase), the 8 FatLim items (Böhme & Papuga 2024 count 8) are the workbook rows 32,
  33, 35, 36, 38, 39, 40 and 41, which explains the "8 against 15": FatLim does not hold rows 28-30
  (axial with mean stress), 31 (in-phase equibiaxial), 34 (compressive axial mean with tensile
  hoop mean), 37 (proportional with torsion) and 42 (torsion with mean stress). The workbook
  row 33 (hoop mean 131.8 against axial mean 231.8 MPa) is FatLim row 158, whose hoop mean is
  224.9 MPa: with the workbook's hoop = axial convention, 131.8 is a typing error for 231.8.
- **30NCD16.** The 11 matched cases carry the FatLim limits 695 / 415 MPa, against 685 / 430 in the
  workbook Summary and 710 / 450 in its reference rows (d123, d127).
- No data change: the findings are recorded for the maintainer's decisions (FKM-105 row 33, the
  FKM-105 stress definition, the six HRZ rows, the 25CrMo4 rows 2-4). Row 33 and the six HRZ rows:
  next section and d141.

### The FatLim web database (PragTic), groups HRZ and Hei, 15 December 2026

The FatLim database at www.pragtic.com/experiments.php ("Show Selected Experiments" and "Show
Group", accessed 15 December 2026) holds more items than the validation set above. Stresses are
listed as S11 (axial), S22 (tangential) and S12 (shear) amplitudes and means, with phases.

- **HRZ** (Heidenreich, Richter & Zenner, Konstruktion 36 (1984) 99-104; 34Cr4) has 18 items,
  HRZ01-HRZ18, all tension + torsion. The 12 items of the validation set are HRZ01-03, 05 and
  07-14. The six workbook rows of `5_34Cr4` without a FatLim case are the other six items:

  | Workbook row | Loads (MPa) | FatLim item | FatLim comment |
  |---|---|---|---|
  | 5 | 218 / 218, in phase | HRZ15 | "experiment referenced only by Weber" |
  | 6 | 122 / 244, in phase | HRZ16 | "experiment referenced only by Weber" |
  | 7 | 382 / 95, in phase | HRZ17 | "experiment referenced only by Weber" |
  | 10 | 315 / 157.5, 120 deg | HRZ04 | none |
  | 12 | 380 / 95, 90 deg | HRZ06 | none |
  | 20 | 354 axial, static torsion 177 | HRZ18 | none |

  So the six rows come from the same test group as the other HRZ rows, with the same loads.
  HRZ15-17 are known only through Weber (presumably B. Weber, PhD thesis, INSA Lyon 1999, which
  compiled multiaxial fatigue limits), not through the 1984 paper as read by Papuga. HRZ04, HRZ06
  and HRZ18 are cited to the 1984 paper but are not in the validation set; Papuga et al. (2018)
  give no item-level reason. HRZ04 (120 deg) is equivalent by symmetry to HRZ02 (60 deg) for an
  isotropic criterion. The rows stay in `5_34Cr4` (maintainer, 15 December 2026). The 1984 paper,
  received on 18 December 2026, settles all but HRZ15-17 (next section).
- **Hei** (Heidenreich, FKM-Heft 105, 1983; 34Cr4) has 16 items. Hei01-Hei15 are the 15 workbook
  rows 28-42 (rows 29 and 30 are Hei02 and Hei03, pressure only, S22 = 253 / 308.7 and
  245 / 298.9 MPa, recorded in the workbook in the axial slot); Hei16 (S11 and S22 200 / 244 MPa,
  the axial channel at twice the frequency) is not in the workbook. The database lists S22 equal to
  S11 and no radial stress, as the workbook; the validation set (`cizova2021_fatlim.csv`) instead
  has hoop = 0.97025 S22 and radial = -0.06055 hoop, the ratio -(D^2 - d^2)/(D^2 + d^2) of the
  inner surface of the D = 34, d = 32 mm tube (Lamé). In that file the radial amplitude carries the
  phase of the hoop amplitude with a positive sign, while radial = -p is in antiphase with the hoop
  stress; the radial means are negative, as they should be.
  The repository keeps the nominal description (maintainer, 15 December 2026, d141) until
  FKM-Heft 105 states which surface its stresses refer to.
- **Row 33** of `22_34Cr4_FKM105` is Hei06: S11 = S22 = 190 / 231.8 MPa at 180 deg. The hoop mean
  131.8 MPa of the workbook is a typo, corrected to 231.8 MPa by overlay (d141).


### Heidenreich, Richter & Zenner 1984, Table 2 (d149, 18 December 2026)

Table 2 of Konstruktion 36 (1984) 99-104 (p. 101) lists 42 series of 34Cr4. It is transcribed in
`sources/HRZ1984/34cr4_table2.csv`, and `tests/test_hrz1984_34cr4.py` matches every workbook row to
its series. The series come from three charges:

- charge 1: solid bars, Rm 795 MPa, series 1-18;
- charge 2: solid bars, Rm 858 MPa, series 19-25;
- charge 3: hollow cylinders 34 x 32 mm, Rm 710 MPa, series 27-42.

Limits are at P = 50 % by the staircase method (13 specimens, 1.5e6 cycles). A value in
parentheses is a tentative test ("Stichversuch") on 5-6 specimens.

- **`5_34Cr4`**:
  - Its 20 rows are series 1, 2, 4-18 of charge 1 plus FatLim HRZ15-17 (rows 5-7: 218 / 218,
    122 / 244 and 382 / 95 MPa in phase). No series of the paper has those loads, so HRZ15-17
    remain known only through Weber. They may come from the earlier solid-bar report the paper
    cites as [2] (Zenner, Heidenreich & Richter, Konstruktion 32 (1980) 143-152).
  - HRZ04 (row 10, series 8) and HRZ06 (row 12, series 10) are tentative tests. This is a likely
    reason for their absence from the validation set of Papuga et al. (2018).
  - HRZ18 (row 20, series 4) is a full staircase.
  - Series 3 (R = 0, 320 MPa) is not a workbook row; FatLim s_0 = 640 MPa is twice it.
  - The workbook gives the specimens as hollow cylinders 32 / 34 mm, but charge 1 is solid bars.
    This metadata enters no calculation and is left as supplied.
- **`21_34Cr4_Zenner1983`**:
  - Its six rows are series 19, 20, 23, 24, 25 and 21 of charge 2.
  - Series 21 (sheet row 27, 263 MPa, tau_xya/sigma_xa = 0.5) has the frequency ratio
    lambda_xy = 4. Section 4 of the paper cites it for the effect of the frequency ratio between
    normal and shear stress. The workbook gave it equal frequencies.
  - Overlay (d149): the torsion frequency is set to 80 Hz (4 x 20 Hz). The paper states the ratio,
    not the frequencies. The single-harmonic importer then excludes the row, leaving five tests.
  - The specimens are solid bars, not the hollow cylinders of the workbook (metadata only).
  - The workbook cites Z. Werkstofftech. 14, 406-417 (1983). Crossref gives pages 391-406 for that
    article (doi:10.1002/mawe.19830141206). Its non-synchronous companion (Z. Werkstofftech. 16
    (1985) 101-112, doi:10.1002/mawe.19850160310) is the likely first report of series 21.
- **`22_34Cr4_FKM105`**:
  - Its 15 rows are series 27-41 of charge 3, so FKM-Heft 105 is no longer needed to check them.
    Hei16 of FatLim is series 42 (lambda_y = 2), correctly left out.
  - Series 28 and 30 (hoop stress only) sit in the axial slot. For an isotropic criterion this is
    the same uniaxial stress state.
  - The limits 343 / 204 MPa and sigma_Sch 265 MPa (as amplitude) are series 1-3 of charge 3,
    as in the workbook and FatLim (s_0 = 530 MPa).
- **Not imported:**
  - series 22 (trapezoidal waveform, tentative; d142 and the periodic-path note);
  - series 26 (GGG-60);
  - series 42 (two frequencies).

## Cross-check with the WG4.3 dataset on Zenodo, 15 December 2026

The COST CA23109 WG4.3 record *Multiaxial Fatigue Dataset for Benchmark and Verification of
Multiaxial Criteria* (doi:10.5281/zenodo.23083493, published 2026-10-30, CC BY 4.0) holds twelve
workbooks with the same structure as the October 2026 collection. Downloaded on 15 December 2026
(MD5 checked against the record) and compared by content with `tools/compare_workbooks.py`
(observations: failure or run-out, life, harmonic stress tensors; Summary: E, nu, Sy, Su and the
R = -1 limits). The files differ byte by byte from ours, as any re-saved xlsx does.

| Repository workbook | Zenodo file | Against our workbook as supplied | Against our overlaid data |
|---|---|---|---|
| `10_En3B`, `11_GJS600` | `En3B`, `GJS600` | same (notched only, no plain observation) | same |
| `12_GGG60` | `GGG60` | same (27 observations) | same |
| `13_S65A` | `S65A` | same | differs: d124 (Bomas 2010 SAE 52100 properties and limits) |
| `1_Ti6Al4V_Meneghetti` | `Ti6Al4V` | same | differs: d109 (the 4 Delahay run-outs removed) and the Summary properties of the overlay |
| `2_CX18` | `CX18` | same | differs: d121/d122 (XC18 properties of Lasserre & Froustey 1992, bending label) |
| `3_25CrMo4` | `25CrMo4` | same | differs only by nu = 0.3 (d059) and the FatLim s0 (d133) |
| `4_30NCD16` | `30NCD16` | same | differs: d123/d127 (loading of the 1989 limits, duplicated limit states removed) |
| `5_34Cr4` | `34Cr4` | same | differs: d129 (the three batches split; HRZ only) |
| `6_42CrMo4_Santus` | `42CrMo4_QT` | same | differs: d126 (R = -1 limits 412 / 328 MPa instead of 433 / 344) |
| `7_982FA` | `982FA` | same | differs only by nu = 0.3 (d059) |
| `8_AISI316L` | `AISI316L` | **differs**: 26 of 44 observations and Sigm1 (241 against 278.5 MPa) | differs (also N6, N8, E, nu) |

Findings:

- For eleven of the twelve materials the Zenodo record is the October 2026 collection as
  supplied: the corrections of the repository (overlays and decisions listed above) are not in
  the published record.
- `AISI316L.xlsx` on Zenodo is another version than the author-corrected workbook of the
  repository (d128): the axial amplitudes of the eleven non-proportional rows are lower by
  about 13 % (e.g. Non_prop_1: 170 against 196.1 MPa), the torsion amplitudes are rounded to
  integers, and Sigm1 is 241 MPa (278.5 MPa in the author-corrected workbook, 271.6 MPa after
  d114). It does not match the earlier version recorded in
  `8_AISI316L.before-author-correction.overlay.json` either.
- No repository data changes: the record is reported here for the maintainers of the WG4.3
  dataset (issue #65).

## Cross-check with FatLim (Böhme & Papuga 2024, Table 2), 11 December 2026

Böhme & Papuga, Fatigue Fract Eng Mater Struct 47 (2024) 2139-2155, doi:10.1111/ffe.14281
(PDF supplied by the maintainer), Table 2 lists the FatLim subsets with their static and
fatigue-limit constants (Papuga et al., Int J Fatigue 145 (2021) 106093). The FatLim data
itself is not public, so only the constants and the item counts can be compared.

| Workbook | FatLim subset | FatLim: Rm, Re, s_-1, s_0, t_-1, t_0 [MPa]; items (no mean stress / total) | Workbook Summary | Agreement |
|---|---|---|---|---|
| `3_25CrMo4` | TAK (Troost, Akin, Klubberg 1987) | 801, 672, 340, 600, 228, –; 0/9 | Rm 801, Re 672, 340 / 228; E 127000; 11 rows | constants agree; FatLim has 9 items against 11 rows; no E in FatLim |
| `5_34Cr4` | HRZ (Heidenreich, Richter, Zenner 1984) | 795, –, 410, 640, 256, –; 5/12 | Rm 795, Re 657, 560 / 410 (supplied); 410 / 256 since d129 | confirms d129 (410 / 256); the supplied 560 / 410 and Re 657 are not in FatLim |
| `22_34Cr4_FKM105` | Hei (Heidenreich, FKM-Heft 105, 1983) | 710, 550, 343, 530, 204, 350; 0/8 | Rm 710, Re 550, 343 / 204; 15 rows | constants agree; FatLim has 8 items against 15 rows |
| `21_34Cr4_Zenner1983` | not in FatLim | – | Rm 858, Re 700, 415 / 256 | no cross-check |

Findings:

- The Troost, Akin & Klubberg (1987) tests combine three phase-shifted loads (axial, torsion and
  internal pressure: "drei phasenverschoben schwingende Lastspannungen"), so the radial (pressure)
  channel of `3_25CrMo4` belongs to the source design. Its amplitudes and phases remain unchecked
  against the paper.
- FatLim counts fewer items than the workbooks for TAK (9 against 11) and Hei (8 against 15), and
  for HRZ (12 against the 20 rows of `5_34Cr4`, which include its two pure R = -1 limits). The
  difference may be duplicates or tests FatLim excludes; it cannot be resolved without the FatLim
  data or the original papers.
- FatLim gives repeated-load limits s_0 and t_0 (TAK 600; HRZ 640; Hei 530 / 350 MPa, maximum
  stress of the R = 0 cycle). Added by the overlays as `Sig0`/`Tau0` (decision d133, 11 December
  2026); `22_34Cr4_FKM105` gets its own overlay.
- FatLim also holds a second 25CrMo4 batch (Mie, Mielke 1980: Rm 780, Re 660, 361 / 228 MPa,
  2/15 items) that is not in the repository.

## 16_42CrMo4_FABEST.xlsx (FABEST database, added 2026-11-09)

**Source.** The FABEST database: A benchmark fatigue dataset on 42CrMo4 +QT steel, version
FAB_v20261014 (Zenodo record v3, published 2026-10-14), doi:10.5281/zenodo.23359038, licence
CC BY 4.0. The original file is kept unchanged in `sources/FABEST/FAB_v20261014.xlsm`. The importer
does not read subfolders.
- SHA-256: `720f637f5a1c74f579c62197137db54d0d2a495d6efdc607ddc4548a7d4cefff`
- MD5: `b5ec39bc3df17148015305655e9ebc3c`, as published by Zenodo.

**Conversion.** The workbook is generated by `tools/convert_fabest.py`, which checks the SHA-256
first. `tests/test_fabest_conversion.py` checks that the committed workbook equals the conversion.
Reading rules:
- each test point of a curve sheet is one row;
- `finished` is a failure at "till break"; `interrupted` is a run-out at "till END";
- the static `<curve>_Rm` row is skipped;
- the torsional phase is the channel-2 phase shift relative to the axial channel;
- stresses are as reported, nominal and related to the net section.

**Scope (maintainer decision, 2026-11-09).** One batch only: PBS, plain hollow hourglass specimens
(outer/inner diameter 8.1/7 mm), turned. This series holds every torsion and multiaxial curve of
the database, so the design set and the assessed tests share lab, geometry and finish.

| Curve | Loading | Failures | Run-outs |
|---|---|---|---|
| FAB060, FAB070 | axial, R = -1 (design set) | 20 | 2 |
| FAB062, FAB072 | torsion, R = -1 | 20 | 4 |
| FAB064, FAB074 | axial + torsion, in phase, R = -1 | 18 | 2 |
| FAB065, FAB075 | axial + torsion, 90 deg out of phase, R = -1 | 21 | 2 |
| **Total** | | **79** | **10** |

**Not converted yet.** The other 54 curves of the database (the PBS bar series FAB110-114 are now
`19_42CrMo4_FABEST_bar`): axial curves on other sizes, geometries,
finishes and labs, the mean-stress series (R = 0.1, 0, 0.3, -2, -3, -5), notched curves (V-notches,
transverse hole) and fretting curves. Their axial R = -1 strengths at 1e6 cycles range from 302 to
566 MPa, so pooling them would mix size and surface effects. They are left for later workbooks
(the notched ones for #19).

**Summary (maintainer decision).**
- E = 206362 MPa, nu = 0.296, Su = Rm = 1110.9 MPa, Sy = ReL = 1034.8 MPa: averages of the four PBS
  tensile tests (sheet `Tensile test`).
- Sigm1 = 517.3 MPa and Taum1 = 366.5 MPa: the authors' Basquin strengths at N = 1e6 (`SN_FL`,
  `SN_NFL`) of FAB060/FAB070 and FAB062/FAB072, averaged.
- Strain-life constants sigma_f = 1312.6 MPa, b = -0.0636, epsilon_f = 3.0235, c = -0.888: sheet
  `FAB501`, strain-controlled R = -1, LabControl rig.

**Open points.**
- **The 1e6-cycle strengths lie below the run-out levels.** They are extrapolations of a Basquin fit,
  not fatigue limits, so Sigm1 and Taum1 are probably conservative for the limit-based criteria.
  - Axial: FAB060 has run-outs at 600 MPa (2.6e6 and 1.3e7 cycles), its lowest failure is at 610 MPa,
    and FAB070 has failures down to 530 MPa; Sigm1 is 517 MPa.
  - Torsion: run-outs at 398–419 MPa against Taum1 = 366.5 MPa.
- The two axial curves of the same series differ: FAB060 runs out at 600 MPa, while FAB070 fails at
  530 MPa.
- The strain-life constants come from LCF tests (lives of 358–11,867 cycles). Models that read
  `sigma_f` and `b_fat` from the Summary (e.g. MDC) use them instead of a fit to the HCF data.
- Whether the shear stress of the hollow specimens refers to the outer surface or to the mean wall
  radius ("related to net section") is not stated. Values are used as given.

## 20_34CrNiMo6_Pallares.xlsx (Pallares-Santasmartas et al. 2018, added 2026-11-23)

**Sources.** One steel, tested by the same research group in two campaigns:

- [A] Pallares-Santasmartas L, Albizuri J, Aviles A, Aviles R. Mean stress effect on the axial
  fatigue strength of DIN 34CrNiMo6 quenched and tempered steel. Metals 8 (2018) 213,
  doi:10.3390/met8040213 (open access): Table 2 (monotonic properties), Table 3 (axial strengths).
- [T] Pallares-Santasmartas L, Albizuri J, Aviles A, Saintier N, Merzeau J. Influence of mean
  shear stress on the torsional fatigue behaviour of 34CrNiMo6 steel. Int J Fatigue 113 (2018)
  54-68, doi:10.1016/j.ijfatigue.2018.04.008: Table 2 (the same properties), Table 3 (torsional
  strengths).

Both are transcribed in `sources/Pallares2018/34crnimo6_limits.csv`.

**Material.** DIN 34CrNiMo6, Thyssen-Krupp 30 mm forged bars, normalised at 900 C, oil quenched and
tempered at 570 C (both papers); Su 1210, Sy 1084 MPa. Neither paper gives E or nu (Null). [T]
uses the axial limit of [A] (sigma_-1 = 615 MPa) for the same steel (Section 3, Table 5).

**Conversion.** `tools/build_pallares_34crnimo6.py` builds the workbook from the transcription;
`tests/test_pallares_dataset.py` checks that the committed workbook equals the build and that the
transcription reproduces numbers the papers derive from it: the R printed in [A] Table 3, the
Crossland column of [A] Table 5 (-1.0, -7.5, -10.5 %, with the registered CROSSLAND), the "no effect"
column of [T] Table 4, and c = 1145.1 MPa of [T] Table 5.

**Content (decision d120).** Smooth hourglass specimens, strengths at 2e6 cycles, 9 limit states:

| Load | Mean (MPa) | Amplitude (MPa) | R | s (MPa) | Specimens | Role |
|---|---|---|---|---|---|---|
| axial [A] | -216 | 647 | -2 | - | - | assessed |
| axial [A] | 0 | 615 | -1 | - | - | Sigm1 (push-pull), reference |
| axial [A] | 181 | 542 | -0.5 | - | - | assessed |
| axial [A] | 522 | 472 | 0.05 | - | - | assessed |
| torsion [T] | 0 | 432.5 | -1 | 7 | 15 | Taum1, reference |
| torsion [T] | 150 | 428.6 | | 5 | 7 | assessed |
| torsion [T] | 250 | 409.1 | | 7 | 7 | assessed |
| torsion [T] | 350 | 394.3 | | 3 | 7 | assessed |
| torsion [T] | 500 | 337.1 | | 5 | 7 | assessed |

**Open points.**
- The two campaigns differ in laboratory (UPV/EHU Bilbao, axial, 20 Hz; ENSAM Bordeaux, torsion,
  50 Hz) and specimen (two hourglass geometries; [T] reports a stress relief at 190 C for 24 h and
  surface residual stresses of -30 MPa, [A] does not report residual stresses).
- The stresses are nominal and elastic. For tau_m = 250, 350 and 500 MPa the maximum shear stress
  exceeds the torsional yield strength Sy/sqrt(3) = 626 MPa ([T] Section 5.3).
- The repeated torsion limit tau_0 = 765 MPa ([T] Table 5) is not a tested load case and the R =
  0.05 axial strength is not an R = 0 limit, so Sig0 and Tau0 are empty.
- [T] Table 4 prints -28.2 % for tau_m = 500 MPa where the transcribed values give -28.3 % (strict
  xfail in the test).

## 19_42CrMo4_FABEST_bar.xlsx (FABEST database, PBS solid bars, added 2026-11-23)

**Source.** As `16_42CrMo4_FABEST.xlsx`: FABEST database FAB_v20261014, doi:10.5281/zenodo.23359038,
CC BY 4.0, same SHA-256. Converted by `tools/convert_fabest.py --bar` (`convert_bar`), with the
same reading rules; `tests/test_fabest_conversion.py` checks the committed workbook.

**Scope (maintainer decision d119, 2026-11-23).** The PBS mean-stress series of the database are on
solid hourglass bars (drawing v05, d = 6 mm, turned), not on the tube of `16_42CrMo4_FABEST`. They
form a dataset of their own, with the fully reversed curve of the same bar as design set, so that the
assessed tests differ from the design tests only in the mean stress:

| Curve | Loading | Failures | Run-outs |
|---|---|---|---|
| FAB110 | axial, R = -1 (design set) | 13 | 3 |
| FAB111 | axial, R = 0 | 10 | 3 |
| FAB112 | axial, R = 0.3 | 8 | 1 |
| FAB113 | axial, R = -2 | 10 | 0 |
| FAB114 | axial, R = -5 | 10 | 1 |
| **Total** | | **51** | **8** |

**Summary.**
- E, nu, Su, Sy and the strain-life constants: as `16_42CrMo4_FABEST` (same material batch).
- Sigm1 = 412.3 MPa: the authors' Basquin strength of FAB110 at 1e6 cycles (`SN_FL`).
- Taum1 = 366.5 MPa: the torsion strength of the PBS tube curves FAB062/FAB072, as in
  `16_42CrMo4_FABEST`. FABEST has no torsion curve on the bar; the value is from another specimen of
  the same batch and laboratory (maintainer decision d119; kept and declared, maintainer, 15 December
  2026).

**Open points.**
- **Taum1/Sigm1 = 0.89 is high for a steel** (the tube gives 0.71). The bar is weaker than the tube in
  axial loading (412 against 517 MPa at 1e6 cycles, both Basquin extrapolations below the run-out
  levels), and the torsion value comes from the tube. Criteria that use the ratio are affected: RFB
  and SIH leave their validity range (0.577-0.866) and are skipped; criteria whose mean-stress
  sensitivity follows from the ratio (e.g. GAM, NINIC) show large errors on this dataset.
- FAB111_2 (R = 0, amplitude and mean 600 MPa) has a maximum stress of 1200 MPa, above Su = 1111
  MPa, and failed after 19 cycles: a quasi-static failure, kept as supplied. It weighs heavily in
  the RMS error of the high-cycle criteria on this dataset.
- No torsion and no multiaxial tests: the dataset assesses the uniaxial mean-stress response only.
- The other unnotched mean-stress series stay out: CTU R = -3 (FAB010, solid bar v01; a separate
  dataset with FAB001/014/081 as design set is possible) and UNIOVI R = 0.1 (FAB090-093, dog-bone
  bars, no fully reversed curve to design on).

## 18_Al7075_T651_Wang.xlsx (Wang, Shang, Sun & Chen 2018, added 2026-11-16)

**Source.** Wang X-W, Shang D-G, Sun Y-J, Chen H. Multiaxial high-cycle fatigue life prediction
model considering mean shear stress effect under constant and variable amplitude loading. Theor
Appl Fract Mech (2018), doi:10.1016/j.tafmec.2017.10.007 (accepted manuscript). Tables 3-5 (pp.
34-36) are transcribed in `tests/data/papers/wang2018_tables3_5.csv`, also used by the WANG2018
paper-reproduction tests.

**Conversion.** `tools/build_wang_al7075_t651.py` builds the workbook from the transcription and
Tables 1-2. `tests/test_wang_al7075_dataset.py` checks that:
- the committed workbook equals the build;
- the table sizes are 13, 16 and 23 tests;
- the transcribed Table 4 amplitudes and means add up to its printed tau_max.

**Content (maintainer decision, 16 November 2026).** 7075-T651 aluminium alloy, thin-walled tubes
(outer diameter 12.5 mm, inner 10.5 mm), load controlled, sine 10 Hz, constant amplitude.
52 failures:
- uniaxial: R = -1 (5 tests) and sigma_m about 1.13 sigma_a (8);
- pure torsion: R = -1 (8) and R = 0.06 (8);
- tension-torsion with both means, at 0, 30, 45, 90 and 180 deg (23).

The shear lags the axial stress by delta (Eq. 8).

| Summary value | Source |
| --- | --- |
| E = 71 700 MPa, Sy = 501, Su = 561 MPa | Table 1 |
| nu = 0.3036 | Table 1: E/(2G) - 1 with G = 27.5 GPa |
| Sigm1 = 221.99 MPa (push-pull) | Table 2 axial curve 888.90 N^-0.10042 at N = 1e6 |
| Taum1 = 127.10 MPa | Table 2 torsional curve 688.85 N^-0.12233 at N = 1e6 |

**Open points.**
- The fatigue limits are S-N curve values at 1e6 cycles, the first of the paper's three choices
  (1e6, 2e6, 1e7). Aluminium has no true fatigue limit.
- No R = 0 limits are given. Criteria needing Sig0/Tau0 use their own estimates or are skipped.
- Whether the shear stresses refer to the outer surface or to the mean wall radius is not stated.
  The values are used as given.

## 17_Ti6Al4V_Delahay.xlsx (Delahay & Palin-Luc 2006, added 2026-11-11)

**Source.** Delahay T, Palin-Luc T. Estimation of the fatigue strength distribution in high-cycle
multiaxial fatigue taking into account the stress-strain gradient effect. Int J Fatigue 28 (2006)
474-484, doi:10.1016/j.ijfatigue.2005.06.048. Table 1 (p. 478) and the Ti-6Al-4V rows of Table 2
(p. 479) are transcribed in `sources/Delahay2006/ti6al4v_tables.csv`.

**Conversion.** `tools/build_delahay_ti6al4v.py` builds the workbook from the transcription;
`tests/test_delahay_dataset.py` checks that the committed workbook equals the build and that the
transcription agrees with quantities the paper derives from it: sigma* = 563 MPa from Eq. (6), and
tau*/tau_ref = 384/411 = 0.934 (Section 4.2).

**Scope (maintainer decision d109).** Annealed Ti-6Al-4V (E 110 GPa, nu 0.3, Sy 980, Su 1090 MPa),
smooth specimens, median staircase endurance limits (P_f = 0.5, at least 15 specimens, 1e6 or
1e7 cycles; entered at N = 1e6), all R = -1:

| Load | sigma_a (MPa) | tau_a (MPa) | s (MPa) | Phase | Role |
|---|---|---|---|---|---|
| tension | 583 | - | 17 | - | information (not in the workbook) |
| rotating bending | 602 | - | 34 | - | information (not in the workbook) |
| plane bending | 652 | - | 20 | - | Sigm1 (loading "plane bending") |
| torsion | - | 411 | 27 | - | Taum1 |
| plane bending + torsion | 442 | 255 | 47 | 0 deg | assessed |
| plane bending + torsion | 567 | 328 | 17 | 90 deg | assessed |

Sigm1 is the plane-bending limit, not the tension one: the assessed points are plane bending +
torsion, so calibrating on the same load types lets the stress gradient largely cancel in a
pointwise criterion. Every Dataset row is a limit state (`Run out = Yes`), as in the other
fatigue-limit workbooks; the bending stress is the nominal surface amplitude.

**Open points.**
- The paper does not give the specimen diameter per test type (the size-effect figures name 7.98
  mm for the reference specimens); the diameter is Null.
- The cycle basis is "1e6 or 1e7 cycles" without saying which applies to each limit.
- The authors note that the 90 deg limit was measured on specimens of a different roughness.
- These limits were formerly in `1_Ti6Al4V_Meneghetti.xlsx` as 4 run-outs, mislabelled (removed there, d109).

## 14_42CrMo4_Reis.xlsx: R = -1 fatigue limits (overlay, 2026-11-10)

**Maintainer decision d100 (issue #71).** The Summary had no fatigue limits, so the 22 limit-based
methods and WANG2022 skipped this batch. As for FABEST, the limits are the authors' strengths at
N = 1e6 from their own S-N trend lines: Anes, Reis, Li, Fonte, de Freitas, Int. J. Fatigue 62 (2014)
21-33, doi:10.1016/j.ijfatigue.2013.05.004, Table 5 p. 28, case 1 at N = 1e6:

| Limit | Value | Trend line (Table 4, p. 27) |
| --- | --- | --- |
| Sigm1 (push-pull, R = -1) | 452 MPa | sigma_a = 1204.3 N^-0.071 (case 1, pure axial) |
| Taum1 (R = -1) | 372 MPa | tau_a = 864.78 N^-0.061 (case 2, pure shear) |

The IJF 62 paper analyses the same Reis tests as the two Summary sources (the SSF surface is fitted
on them, `Calibrations/42CrMo4_Reis/SSF_published.json`).

- The supplied workbook is unchanged. The values are a new Summary source row (row 4, with the
  column `Axial fatigue limit loading` = push-pull), added by
  `src/multifat/imp/overlay_files/14_42CrMo4_Reis.overlay.json`; `--no-overlay` returns the
  workbook without limits.
- The longest R = -1 failures reach 2.7e5 (axial) and 3.2e5 cycles (torsion), so the values at
  1e6 extrapolate the authors' trend lines; they are finite-life strengths, not staircase limits.
- Ratio Taum1/Sigm1 = 0.823, against 0.794 (QT) and 0.709 (FABEST) (issue #71).

## 42CrMo4_Santus.xlsx

| Source (as cited in workbook) | Plain failures | Plain run-outs | Notched | Where the data are printed | How read |
|---|---|---|---|---|---|
| Santus et al. 2018, IJF 113, 113-125, [10.1016/j.ijfatigue.2018.03.037](https://doi.org/10.1016/j.ijfatigue.2018.03.037) | 17 (axial, R = -1) | 0 | 14 (sharp V, axial) | Fig. 5(a), p. 5 | digitised |
| Benedetti et al. 2022, IJF 159, 106787, [10.1016/j.ijfatigue.2022.106787](https://doi.org/10.1016/j.ijfatigue.2022.106787) | 28 (axial R = -1: 10; torsion R = -1: 9; torsion R = 0.1: 9) | 11 | 23 | per-specimen values not printed; Fig. 11(a) and Table 12 (p. 12) | author or supplementary data |
| Anes et al. "2013", [10.1016/j.ijfatigue.2013.03.014](https://doi.org/10.1016/j.ijfatigue.2013.03.014) (IJF 58 (2014) 102-113) | 11 (axial 6, torsion 5) | 2 | 0 | Table 3, p. 6 (PT, PS) | tabulated |
| Anes et al. 2014, FFEMS 37, 1338-1354, [10.1111/ffe.12192](https://doi.org/10.1111/ffe.12192) | 14 (in-phase 7, 90° out-of-phase 7) | 2 | 0 | Table 2 cases 1-2, p. 11; the same numbers are IJF 58 Table 3 (PP, OP) | tabulated |

Both Anes papers republish data from L. Reis, PhD thesis, IST Lisbon (2004) (ref. 27 of the FFEMS paper).
The Anes stresses are amplitudes at R = -1: the FFEMS paper normalises the waveforms by σa and √3·τa (Fig. 6).

Material constants printed in the sources:

- Santus 2018 Table 1 (p. 4): E = 206 GPa, Sy = 727 MPa, Su = 875 MPa (42CrMo4+QT, Trento bars).
  Table 2 (p. 6), plain axial, σa = k·N_f^b: R = -1: k = 1163 MPa, b = -0.080139; R = 0.1: k = 578.9 MPa,
  b = -0.039655.
- Anes, IJF 58 Table 1 (p. 2), measured by the authors on the tested 42CrMo4: E = 206 GPa, ν = 0.3,
  Su = 1100 MPa, Sy = 980 MPa, σ'_f = 1154 MPa, b = -0.061, ε'_f = 0.180, c = -0.53.
- Benedetti 2022 Table 12 (p. 12), plain R = -1: torsion τa = 681.6·N_f^-0.048 MPa; axial
  σa = 103 + 859.9·N_f^-0.066 MPa; strengths at 5×10^6 cycles: 412 MPa (axial), 328 MPa (torsion).
  The paper says its supplies are distinct from those of its ref. [17]; it does not say they are the Santus
  2018 bars. Checked 2026-11-11: ref. [17] is Benedetti, Santus, Berto, IJF 126 (2019) 306-318, not
  Santus 2018 (which is its ref. [15]); the statement concerns the 2019 material only.
- **Maintainer decision d101 (2026-11-10, issue #71):** the Santus 2018 and Benedetti 2022 tests of this
  workbook are one batch, and `42CrMo4_Santus` is treated as one batch in the cross-batch comparison
  (`examples/data/material_families.json`).

Known issues:

1. The Santus row of the Summary sheet carries k_FS = 2.07, k_FI = 0.83, L_LI = 5, k_MGSE = 1.15,
   a_MSWT = 0.53, alpha_w = 0 and xi_ZHU = 1. Santus 2018 reports axial tests only, and none of these values
   appears in it. ν = 0.33 is not printed there either.
2. The Summary average mixed two heat treatments: Su 987.5 = (875 + 1100)/2 and Sy 853.5 = (727 + 980)/2
   (Santus QT vs Anes/Reis). Resolved by the Reis split (d055): the Anes/Reis rows are `14_42CrMo4_Reis`, and
   the importer reads Su 875 MPa (Santus Table 1). The E standard deviation (5900 MPa) is Santus' printed st. dev.
3. The Benedetti 2022 fatigue limits in the Summary (433 / 344 MPa) differ from Table 12 (412 / 328 MPa). Resolved 2026-12-09 (d126): the overlay sets 412 / 328 MPa at 5x10^6 cycles.
4. The 9 plain torsion R = 0.1 failures and 2 run-outs credited to Benedetti 2022 are not in that paper. The
   points at 600 MPa / 3620 cycles (axial) and 480 MPa / 2113 cycles (torsion) lie outside Fig. 11 (its axis
   starts at 10^4 cycles). The paper's supplementary files are MATLAB scripts for the control-radius
   search and contain no test data, so these rows and the 433 / 344 MPa limits remain unsourced.
   **Decision d159 (maintainer, 21 December 2026, issue #24):** the rows stay in the dataset (one batch
   with Santus 2018, d101/d105) and are flagged here as unsourced until the data owner names their source; no
   numerical change. The 433 / 344 MPa limits are no longer used (d126).
5. Row `Plain_multiaxial_9` (σa 610, τa 352.2 MPa, N 4114) was tagged 90° but is a proportional test (PP /
   case 1). Fixed on 2026-10-18 (phase 0).
6. The Anes 2013 Summary row leaves Su and Sy empty, although Table 1 prints 1100 and 980 MPa.

## AISI316L.xlsx


### PSI stress amplitudes corrected from original records (29 October and 3 November 2026)

Following Arda Akay's correspondence, the eight Janssens PSI tests introduced
by the in-memory overlay have been reconciled with the original records
rather than using the rounded stresses printed by Janssens et al. (2018).
Five uniaxial axial amplitudes require the **1.1558 load-cell multiplier**.
Their new stress amplitudes in MPa are:

| Specimen | Published stress amplitude (MPa) | Corrected axial amplitude (MPa) |
| --- | ---: | ---: |
| `Uniaxial_10` | 240 | 277.4 |
| `Uniaxial_11` | 260 | 300.5 |
| `Uniaxial_12` | 290 | 335.2 |
| `Uniaxial_13` | 300 | 346.7 |
| `Uniaxial_14` | 330 | 381.4 |

For `Non_prop_12`, the **unrounded original axial amplitude is 233.35 MPa**
(233 MPa as printed). Applying 1.1558 yields **269.70593 MPa**, stored
at 0.1 MPa precision as **269.7 MPa**. Its original shear amplitude is
**134.7 MPa** (135 MPa as printed). The original-record torsional amplitudes
of `Torsional_8` and `Torsional_9` are **150.1 and 155.9 MPa**
(respectively 150 and 156 MPa as printed). These three shear adjustments
reflect **publication rounding only**; no axial load-cell correction is
applied to the shear stress amplitudes. Phase angles and fatigue lives are
unchanged.

Source: Arda Akay, 29 October 2026 email and follow-up clarification provided
3 November 2026, based on original PSI test records. The in-memory overlay
records both published amplitudes and source-precision values. The original
`8_AISI316L.xlsx` file remains unchanged and is identified through its
existing `base_sha256`. The corrected post-overlay dataset fingerprint is
`e245074653e53c978ee11a94812ba9d9fd6e48c0721b98a6f80c5f7a6ee2d9f5` (regenerated from the importer); it supersedes the intermediate
`d5a42243370f4944595891f69a87d1e47d9532aeca45594749ab15edf7836fef`
fingerprint. Historical calibration records are not automatically migrated
to the new dataset fingerprint.

This correction changes experimental stress histories for all fatigue
criteria, not only TVEIT2025. The distinct Janssens tube and Braun
wrought-sheet material/batch sources are separated by d160 (issue #24).

**Janssens final revision, supplied 28 October 2026.** The final author workbook (`8_AISI316L(1).xlsx`, original SHA-256 `a70a09f76fb8fa22f0d6ef9843512eefd20db8fae980639067ef6d207187a35a`) replaces the previous revision. Its reported R = -1 tensile fatigue limit is 278.5 MPa (previously 241); the torsional limit remains 144 MPa. Its first uniaxial run-out is 17,225,000 cycles (previously 11,000,000), and non-proportional torsional phases in Dataset rows 18-28 are now 90 degrees. The Summary averages and derived values are also updated. All underlying ZIP members of the workbook are preserved verbatim, although the repository copy is recompressed at ZIP-container level. The repository XLSX SHA-256 is `26a97aec4603aa19df29bbd6576c3b72259cc3792eaa6e60df1d5e977f52017c`. Because the 11 phase corrections are now part of the source, the active overlay has 15 remaining operations. The new post-overlay fingerprint is `a63f9325d41155bb7611b2c6272e0bbee9a46e33fefe4bc33faa47f8470f4750` (39 failure observations and 13 run-outs). The previous overlay mapping remains in the historical overlay JSON. No other experimental workbooks are changed.


**Author-corrected workbook received on 28 October 2026.** The maintainer confirmed
that the new `8_AISI316L.xlsx` is the authoritative Janssens-corrected experimental input.
The workbook is preserved byte-for-byte (SHA-256
`b637deefb415243c5a071a38f188c02202501d2c6e85b87c30af41523a211949`). Relative to the previous input, it
contains revised geometry and stress values; these observations are not reverted or
recalculated. Its `Summary` still reports Janssens' R = -1 tensile and torsional
limits as 241 and 144 MPa, respectively, alongside Braun's R = 0 tensile stress
range of 387.8 MPa. The importer selects the R = -1 source values and does not use
the mixed-ratio `Average` value as an endurance limit.

The in-memory overlay retains the documented independent corrections (bulk elastic
properties, non-proportional phases and eight additional published Janssens cases).
On the author-corrected workbook it yields 39 failures and 13 run-outs. The overlay
now targets the corrected workbook hash and records the regenerated dataset fingerprint
`b139cef997c825a12b8f7c0e9f4e72402addbf193222f4506db8b7a4caba666b`. The prior overlay is preserved without
modification as `8_AISI316L.before-author-correction.overlay.json` to retain the
original input-to-correction mapping. Its stored fingerprint refers to the earlier
importer behaviour and should not be interpreted as a validation of current results.
Neither source workbook values nor existing calibration records were modified.
Material-batch comparability and the interpretation of the original 241 MPa fatigue
limit after the corrected stress amplitudes remain matters for scientific review.


| Source | Plain failures | Plain run-outs | Notched | Where printed | How read |
|---|---|---|---|---|---|
| Janssens 2018, IJF 110, 42-48, [10.1016/j.ijfatigue.2017.12.013](https://doi.org/10.1016/j.ijfatigue.2017.12.013) | 25 (axial 11, torsion 7, 90° non-proportional 7) | 10 (Nf > 11×10^6, stored as 11e6) | 0 | Table 4, p. 4 | tabulated |
| Braun et al. 2024, Mater. Des. 244, 113122, [10.1016/j.matdes.2024.113122](https://doi.org/10.1016/j.matdes.2024.113122) | 14 (axial, R = 0, wrought sheet) | 3 | 42 (V and U notches) | Fig. 13(i), p. 10 | digitised, σa = σm = Δσ_nom/2 |

Material constants printed in the sources:

- Janssens Table 3 (p. 3), SA-312 316L tube: Rp0.2 = 265 ± 5 MPa, Rm = 585 ± 5 MPa, σ-1 = 241 MPa,
  τ-1 = 144 MPa. No S-N or strain-life constants.
- Braun Fig. 13(i) (p. 10), wrought plain, R = 0: Δσ_R,50% = 387.8 MPa at 10^6 cycles, k = 8.33, for
  N = 10^6·(Δσ/Δσ_R)^-k (Eq. (2)).

Changes made on 2026-10-18 (each changed cell carries an Excel comment):

- **8 Janssens points added** (`Uniaxial_10` to `Uniaxial_14`, `Torsional_8`, `Torsional_9`, `Non_prop_12`):
  uniaxial 240 MPa / 37k, 260 / 14k, 290 / 16k, 300 / 21k, 330 / 4k cycles; torsional 150 / 318k,
  156 / 29k; non-proportional 233 / 135 MPa, 74k. They are printed in Table 4 but were absent from the
  original workbook, and the paper states no exclusion criterion (tests with σa ≥ 300 MPa ran at 1 Hz).
  Each row copies its group's geometry and formulas; all other rows are unchanged.
- **E and ν taken from the literature**, because Janssens prints neither: E = 193,000 MPa and ν = 0.3
  (Zhu et al. 2019, IJF, [10.1016/j.ijfatigue.2018.11.025](https://doi.org/10.1016/j.ijfatigue.2018.11.025),
  p. 8, 316L). Consistent with Liu et al. 2021 (IJPVP, Table 1: 197 GPa, 0.3) and Hwang et al. 2020
  (IJF: 195 GPa measured on SA-312 TP316). The previous values, 174,000 MPa and 0.27, had no source.

Known issues:

1. k_FS, k_FI, L_LI, k_MGSE and a_MSWT in the Summary are not in Janssens 2018.
2. The non-proportional Janssens rows had an empty phase, but the paper states a 90° phase shift. Fixed on
   2026-10-18 (phase 90).
3. Braun's text gives the run-out limit as 2×10^6 cycles, but Fig. 13(i) draws the run-outs near 10^7, where
   they were digitised.
4. Janssens (tube) and Braun (hot-rolled sheet) are different batches, and the Summary has Janssens values
   only. Resolved 2026-12-21 (d160): the Braun rows are `27_AISI316L_Braun`.

## Al7075_T6.xlsx

| Source | Plain failures | Plain run-outs | Notched | Where printed | How read |
|---|---|---|---|---|---|
| Pedranz et al. 2025, Int. J. Mech. Sci. 288, 109961, [10.1016/j.ijmecsci.2025.109961](https://doi.org/10.1016/j.ijmecsci.2025.109961) | 87 (axial R = -1/0.1: 11/11; torsion R = -1/0.1: 12/11; multiaxial 42) | 14 | 88 | supplementary Appendix B, Tables 6-22 | tabulated |
| Benedetti et al. 2021, FFEMS 44, 2975-2989, [10.1111/ffe.13530](https://doi.org/10.1111/ffe.13530) | 0 (15 axial R = 0.1 tests on the phi60 bar, plotted only in Fig. 9B; not imported, d111) | 0 | 0 | Summary sheet only | - |

All 189 rows match Appendix B point by point (cycles and amplitude, in the right series), except one notched
blunt-torsion run-out stored as 5,000,000 cycles where Table 13 prints 4,800,000.

Material constants printed in the sources (same 60 mm extruded bar; Pedranz Table 2 takes its properties from
Benedetti 2021):

- Benedetti 2021 Table 3 (p. 9), φ60: E = 70.5 ± 0.2 GPa, Sy = 531 ± 7.3 MPa, Su = 595 ± 5.9 MPa;
  ν = 0.33 (p. 4).
- Benedetti 2021 Table 4 (p. 10), φ60: σ'_f = 1067 MPa, b = -0.0893, ε'_f = 0.131, c = -0.674 (from
  strain-controlled axial LCF). Cyclic Ramberg-Osgood in the form ε = σ/E + (σ/H)^(1/n): H = 617 MPa,
  n = 0.0233. This n is not a conventional n' and needs a convention check before use.
- Pedranz Appendix B Table 5, plain series, with Eq. (9) σa = kσ1/N_f^kσ2 + kσ3 and Eq. (10)
  τa = kτ1/N_f^kτ2: axial R = -1: 1344.8 MPa, 0.206, 88.2 MPa; axial R = 0.1: 4761 MPa, 0.406, 94.5 MPa;
  torsion R = -1: 355.9 MPa, 0.0817; torsion R = 0.1: 359.3 MPa, 0.0913. Strengths at 5×10^6 cycles:
  143.8 MPa (axial, R = -1) and 100.9 MPa (torsion, R = -1).
- Benedetti 2022 Table 12 (p. 12) prints the same plain axial fit (1345, 0.206, 88.2), so that series is
  shared with Pedranz. Its torsion fit differs: τa = 403.6·N_f^-0.090 MPa, strength 99.2 MPa.

Known issues:

1. The Benedetti 2021 Summary row carries k_FS = 2.09, k_FI = 0.39, L_LI = 3.42, k_MGSE = 0.64 and
   a_MSWT = 0.39. That paper reports axial tests only, and none of these values appears in it.
2. The Pedranz fatigue limits in the Summary (150 / 100 MPa) differ from Appendix B Table 5 (143.8 /
   100.9 MPa). Resolved 2026-11-11 (decision d111): `src/multifat/imp/overlay_files/Al7075_T6.overlay.json`
   sets the Table 5 strengths at N = 5e6, R = -1, push-pull (the paper's basis, Tables 3-4); 150 / 100
   is printed in neither source and fits neither 5e6 nor 2e6 (155.9 / 108.8 MPa from the same fits).
   The same overlay adds the measured plastic strain-life terms of Benedetti 2021 Table 4 (eps'_f =
   0.131, c = -0.674; gamma'_f = sqrt(3) eps'_f, c0 = c by the rule of `strain_life_fill`), which
   replace the steel uniform-material-law estimates. sigma'_f and b stay the Basquin fit of the HCF
   tests: the LCF values (1067 MPa, -0.0893) give 311 MPa at 2N = 1e6, against about 145 MPa
   measured. The Summary name becomes Al 7075-T6, as both papers write it (T6511 once in Pedranz).
3. Workbook group R = -1, φ = 0° (19 rows) merges two biaxiality ratios (λ = 1/√3 and λ = 1).

## Ti6Al4V_andrea_(AXIAL).xlsx

| Source | Plain failures | Plain run-outs | Notched | Where printed | How read |
|---|---|---|---|---|---|
| Meneghetti et al. 2018, TAFM 96, 509-533, [10.1016/j.tafmec.2018.06.010](https://doi.org/10.1016/j.tafmec.2018.06.010) | 10 (axial 6, torsion 4) | 0 (figure shows 3) | 16 (sharp V, axial 6, torsion 10) | Fig. 10(a), p. 17; counts in Table 3 | digitised, verified |
| Berto et al. 2014, FFEMS 38 (2015) 503-517, [10.1111/ffe.12272](https://doi.org/10.1111/ffe.12272) | 48 (axial R = -1: 9; torsion R = -1, 0, 0.25, 0.5, -2, -3: 39) | 0 | 0 | Figs 4-6; series in Table 3, p. 5 | digitised |

Material constants printed in the sources:

- Meneghetti Table 1 (p. 6): σy = 915 MPa, σu = 980 MPa, E = 110,000 MPa, ν = 0.3, A = 13 %, Z = 29 %.
  Table 3: plain axial Δσ_A = 1014 MPa, k = 50; plain torsion
  Δτ_A = 894 MPa, k = 22 (at 2×10^6 cycles, Ps = 50%). The text (p. 19) gives 1016 and 847 MPa instead.
- Berto Table 1 (p. 3): Su = 978 MPa, Sy = 894 MPa; text (p. 9): E = 110 GPa, ν = 0.3. Table 3 (p. 5)
  prints the inverse slope k and the amplitude at 10^6 / 2×10^6 cycles for each series, e.g. tension R = -1:
  k = 9.25, 512.76 / 475.74 MPa; torsion R = -1: k = 22.13, 400.60 / 388.25 MPa.
- No strain-life constants are printed in either paper.

Known issues:

1. The Summary torsional limit 422 MPa is the level of the plain torsion run-out in Meneghetti Fig. 10(a)
   (τa = 422.3 MPa at 2×10^6 cycles, consistent with the text's Δτ_A = 847 MPa). The axial 500 MPa matches
   no printed value: Table 3 gives 507, the text 508, and the two axial run-outs sit at 503 and 507 MPa.
2. Berto Table 3 lists 72 plain specimens; 48 are in the workbook, with no run-outs.
3. The Meneghetti plain rows agree with the Fig. 10(a) markers (read from the vector graphics) within about
   2 % in cycles and 1 % in stress. The figure shows 4 torsion failures, as in the workbook, although Table 3
   implies 5. The 3 plain run-outs (2 axial, 1 torsion) are not in the workbook.
4. k_FS, k_FI, L_LI, k_MGSE, a_MSWT and xi_ZHU are not in either paper.
5. The Berto Summary row leaves E and ν empty, although the paper prints them.
6. τa/σa ≈ 1 at 10^5 cycles in the Meneghetti plain data (checked 2026-11-11, issue #24) is a property
   of the data, not an error. The torsion values are nominal net-section shear amplitudes (Eq. 12b,
   p. 11). The axial curve is almost flat (k = 50) and the torsion curve steeper (k = 22), so the two
   curves converge at short lives; at 2×10^6 cycles Table 3 gives τA/σA = 894/1014 = 0.88 (0.83 with
   the text's values).

## Further edits applied on 2026-10-18 (approved by T. Grossi; Excel comment on each cell)

| Workbook | Cell | Old | New | Reason |
|---|---|---|---|---|
| 42CrMo4_Santus | Dataset O103 (`Plain_multiaxial_9`, phase torsional) | 90 | 0 | Proportional test: PP row of Anes IJF 58 Table 3 = case 1 of Anes FFEMS 37 Table 2 |
| AISI316L | Dataset O25-O36 (`Non_prop_1`-`12`, phase torsional) | Null | 90 | Janssens Table 4, "Non-Prop 90° Phase Shift" |
| 42CrMo4_Santus | Summary P2 (a_MSWT, Santus row) | 0.53 | 0.3605 | a' = a/(2 - a): printed MSWT weighting (Jiang 2000 Eq. 6 / Zhu 2018 Eq. 13); lives unchanged |
| AISI316L | Summary P2 (a_MSWT, Janssens row) | 0.36 | 0.2195 | same |
| Al7075_T6 | Summary P2 (a_MSWT, Benedetti 2021 row) | 0.39 | 0.2422 | same |
| Ti6Al4V_andrea_(AXIAL) | Summary P2 (a_MSWT, Meneghetti row) | 0.63 | 0.4599 | same |

The Average rows are formulas and now read the converted a_MSWT values.

## TODO

- [ ] **Benedetti 2022 data in `42CrMo4_Santus.xlsx` (source verification needed, d159):** the paper and its
  supplementary files (two MATLAB scripts, no test data) do not contain the 9 plain torsion R = 0.1
  failures and 2 run-outs, nor the points at 600 MPa / 3620 cycles (axial) and 480 MPa / 2113 cycles (torsion).
  Kept and flagged until the data owner names the source. (The Summary limits 433 / 344 MPa were replaced by
  Table 12, 412 / 328 MPa at 5x10^6 cycles, d126.)
- [ ] Open numerical decisions on the other workbooks (A7 Su/Sy mix, misattributed calibration constants,
  Pedranz and Meneghetti fatigue limits,
  untranscribed run-outs): listed in the issues above, with evidence in the local audit notes
  (documented in the literature audit records).

## Constants for decision D (source first)

Strain-life constants (σ'_f, b, ε'_f, c) are printed for **42CrMo4 (Anes/Reis batch)** and **7075-T6 (φ60
bar)** only. No source prints the torsional constants τ'_f, b0, γ'_f or c0 for any material, so those must
be fitted or skipped.


## Observation type column, decision d113 (12 November 2026)

At the maintainer's request every Dataset sheet gained the column
`Observation type (failure/run-out/fatigue limit)` (issue #18). Run out `No` rows are `failure`;
Run out `Yes` rows are `run-out` in workbooks that hold S-N curves (at least one failure) and
`fatigue limit` in workbooks that hold fatigue limits only. `tools/add_observation_type.py` added
the column to fifteen workbooks by editing only the XML of the Dataset sheet and of its Excel table
(formulas, cached values, styles and all other ZIP members unchanged; the table is extended to the
new column); `16_42CrMo4_FABEST.xlsx` and `17_Ti6Al4V_Delahay.xlsx` were rebuilt by their
conversion scripts. Every other cell value is unchanged, as are the dataset fingerprints. The active
overlays are re-pinned to the new SHA-256 with unchanged operations; the eight AISI316L `add_case`
rows also declare `failure`. `MANIFEST.json` holds the new hashes.

| Workbook | Previous SHA-256 | SHA-256 |
| --- | --- | --- |
| `10_En3B.xlsx` | `16a56e868fec91f5…` | `0f21e6c41a65a83afbe25dc359d1e0b9fe04c48ee04640568e106275f4e7bf94` |
| `11_GJS600.xlsx` | `d4c82e5c80ca604f…` | `39c07d6f7e9d15d5c3b4416f1c3a581bb2e7ee619fe777408880aaa9794b89b7` |
| `12_GGG60.xlsx` | `e53345f03ea4dffa…` | `367bc0e8f28bc134f694356812fcd3f0f639e6ff7160c0c9ba71cc4e01d1c45a` |
| `13_S65A.xlsx` | `dd03c3b0a89906fa…` | `efa0778484ad51afc4e1186953b4e480316c007043de27cf703b042b4c91aab0` |
| `14_42CrMo4_Reis.xlsx` | `8a2f87a325e2925e…` | `3fa6c5d8a20e54a39dd8272d17285fcb6f4708c39a85dd917c0d46c530b053e3` |
| `15_Ti6Al4V_Berto.xlsx` | `4cb8262d51574e38…` | `500fb0dc62d63afafb99b9a632824b063b6ee9000759527840ace10cb0caf765` |
| `16_42CrMo4_FABEST.xlsx` | `04afa35fc8b3c953…` | `242b6098c4e8fce2065c1116c1c0c885d84d7deeb2dbcb7731b075c399e87a25` |
| `17_Ti6Al4V_Delahay.xlsx` | `a67fbf23ff5ecd1e…` | `fd0e79f7845f76540d57319fa07b94be8b7c5ba47c6f4f5f38da3a2dd703df30` |
| `1_Ti6Al4V_Meneghetti.xlsx` | `86f0f71c50dffa3b…` | `78808b28fc8546bf3361b121c2f768dc5b4291be53b68b79d90e8cab1ece04dd` |
| `2_CX18.xlsx` | `0f8040cc6c00c363…` | `f9fd79fdfb657e41050be1c867eb7125f05795c45638d00d40f7226612ce9fc1` |
| `3_25CrMo4.xlsx` | `ba08322b49592323…` | `3fcc36daf35c12806b467b1005d4d5450d4284b618b758597705cc34c3afe17b` |
| `4_30NCD16.xlsx` | `debf822173d4914a…` | `0deaa15c8d667ec409483c78e9e28cd85a4af767f977ae9b2412e40ff049595e` |
| `5_34Cr4.xlsx` | `9352b72a54ddb872…` | `7f3e60c008e6449beb3f13ce0306f004c0e413ae2c8211f14ca895b648987edf` |
| `6_42CrMo4_Santus.xlsx` | `87f40c72a2e4d766…` | `1327f64f68305d4e4453e784803a5bccce7596dc17db0ab032125598a1fd93d6` |
| `7_982FA.xlsx` | `f786dc8e99f598dd…` | `cb91fc0b0c2a2f7ca88c44b7686cf68a389cc6b2a9d5c382fb754af731f8ac34` |
| `8_AISI316L.xlsx` | `26a97aec4603aa19…` | `f822e4c39deb6bacb26c2019bda4744ebaf4c7a327c808ccfc19c9b7358821ee` |
| `Al7075_T6.xlsx` | `2c250c383cfe6476…` | `2a378823426639986ba534f6fda4adefce621d1757def2531f157818306f94fc` |

## AISI316L tensile fatigue limit adjustment, decision d114 (18 November 2026)

Following Issue #102, the tensile fatigue limit $\sigma_{-1}$ in `8_AISI316L.xlsx` (Janssens row) was adjusted from the published $241 \times 1.1558 = 278.5\text{ MPa}$ to $271.6\text{ MPa}$ (the staircase load level $235\text{ MPa} \times 1.1558$, as used in the PSI calibration of Tveit) via a `set_summary` overlay operation in `8_AISI316L.overlay.json`.

The published value ($278.5\text{ MPa}$) exceeded 5 axial $R = -1$ failures (at $271.6$ and $277.4\text{ MPa}$). Adjusting to $271.6\text{ MPa}$ places 3 failures above the threshold and 2 directly on it.

The base workbook SHA-256 (`f822e4c39deb6bacb26c2019bda4744ebaf4c7a327c808ccfc19c9b7358821ee`) is unchanged. The updated post-overlay dataset fingerprint is:
- `5e2e99b9e3456f7d96a5dde8e66e4213e241cf88592a068d679506490824445d`


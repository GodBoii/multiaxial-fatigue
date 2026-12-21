# Development continuation checkpoint

## State on 21 December 2026: merges #192-#198, TVEIT2025 review, next #24

- `main` at `e300558`. Merged since the previous entries:
  - #192 (d153): Gates & Fatemi 2017 Tri tests and Kim 2004 (`26_Cr5_WorkRoll_Kim`) as polygonal
    paths; Gates Fig. 6 reproduced with FS (k = 1, Eq. 2, `_ext` plane); revision 2026-12-19.
  - #193: ranking life diagnostics on every assessed failure (`compute_life_stats`,
    `n_load`/`n_life`, `ranking_life_diagnostics.csv`).
  - #194 (d154): `RANKING_HOLD` keeps TVEIT2025 out of every ranking input.
  - #195: polygon reductions for CROSSLAND and SINES (`polygon_invariants.py`).
  - #196 (d155, T. Grossi): frozen v15 comparison cohort (`src/multifat/report/cohort.py`,
    `examples/freeze_v15_cohort.py`, `examples/data/v15_cohort/`), pinned to `788f5a0`.
  - #197 (T. Grossi): closes #14; calibration record schema 1.2 (per-constant `summary_manifest`,
    `censoring`), validation manifest 1.1, `--min-life`, full FIN/LI author-vs-scatter comparison.
  - #198 (d156): design basis. Tests behind a constant supplied in the Summary are design rows
    (Flag 0) for every method (`src/multifat/imp/design_basis/`, bound to the dataset
    fingerprint); first case the 8 Susmel torsion tests behind Taum1. Revision 2026-12-20; derived
    data regenerated (Susmel 36 -> 28 assessed tests in the homepage ranking, nothing else). The
    separate freeze tool drafted on that branch was dropped in favour of #196.
- TVEIT2025 (PR #114, A. Akay): reviewed in
  https://github.com/andreachiocca/multiaxial-fatigue/pull/114#issuecomment-7884743775; speed-up
  proposed in ...#issuecomment-7895107961 (branch `proposal/tveit2025-compiled-loop`: numba copy of
  the block loop, identical TveitLife, 25-40x faster, opt-in extra `fast`). The maintainer does not
  want TVEIT2025 in `main`, `--models all` or the snapshot for now; open question for the
  maintainer: whether non-calibration R = -1 axial failures should be scored.
- Backlog (maintainer, 19 December 2026): items 1-4 done (#193, #114 review, #196/#198, #197).
  Remaining: close #24 (batch audit: CX18 vs 30NCD16, AISI316L Janssens vs Braun, Delahay
  run-outs, 25CrMo4 run-outs, 42CrMo4_QT limits); Kim as a second polygon check; triage #65 and
  #13; arbitrary periodic loading phase 2 (Modified Wang-Brown counting). Proposals for new issues
  that other contributors can take are being prepared for the maintainer.
- #24 (branch `data/issue-24-batches`, 21 December 2026): d157 (25CrMo4 limit states at
  N_G = 2e6), d158 (importer aliases, batch suffixes, cross-author limit warning), d159
  (unsourced Benedetti R = 0.1 rows flagged), d160 (Braun plain wrought rows as
  `27_AISI316L_Braun`, checked on Fig. 13(i); notched rows left out). Revision 2026-12-21,
  derived data regenerated (AISI316L: MOREL on 11 Janssens tests instead of 25). Issues #200-#209
  opened for outside contributors.
- Remaining for #24: provenance reviews of `7_982FA`, `12_GGG60` and the unsourced rows 17-28 of
  `4_30NCD16`; S65A/SAE 52100 name warning kept (d124).
- Exact next action: merge the #24 PR when green; then the remaining #24 reviews or the backlog
  (Kim as second polygon check, triage #65/#13).

## Issue #14 closure: per-constant manifests, censoring, measured-life cut and full Findley/Li comparison (20 December 2026)

- Branch `feat/close-issue-14-calibration-manifests` from `main` (`c556f49`), completing backlog item 4 (closes #14).
- Production keeps `scatter` minimisation as the default, with `--calibration-mode author` as a labelled option; zero numerical change to default outputs, constants, or rankings.
- Record schema `1.2` (`src/multifat/cli/records.py`, `src/multifat/cli/pipeline.py`):
  - Added `describe_summary_constants()` (`summary_manifest`: per-constant provenance of `Summary`-supplied reference strengths `Sigm1`/`Taum1`/`Sig0`/`Tau0` and constants `sigma_f`, `b_fat`, `tau_f`, `b0`, `k_FS`, `k_FI`, etc., recording `fatigue_limit_sources`, `same_workbook_r_m1_case_ids`, and explicit `untraced_in_workbook` markers without inventing specimen IDs) and `describe_censoring()` (`censoring`: run-out and limit-state policies with `runout_case_ids`).
  - `procedures` now carries `design_case_ids` when present; `<MATERIAL>_validation.json` bumped to `multifat-validation-manifest/1.1` with explicit disjoint `observation_roles` (`master_curve_design_case_ids`, `calibration_design_case_ids`, `held_out_case_ids`, `runout_case_ids`, `polygon_case_ids`) and `censoring`.
- Findley author calibration (`src/multifat/eval/author_calibration.py`, `src/multifat/cli/calibrate.py`): inputs explicitly described and tagged as `fitted_reference_strengths` (`Sigm1`, `Taum1` at a common reference life) with `limit_sources` and `reference_cycles`.
- Expanded `examples/calibration_experiment.py` (parallelised across jobs with `ProcessPoolExecutor`, run on `Aurora`) to all 13 fatigue-life workbooks and 5 cross-batch transfers, comparing `FIN` and `LI` (`author` vs `scatter`) on identical held-out `Observation_id`s and exporting `examples/data/calibration_experiment/calibration_experiment_manifest.json`; updated `docs/calibration-validation-protocol.md` Section 7a, `docs/calibration-workflow.md`, `docs/calibration-source-audit.md`, and `CHANGELOG.md`.
- Added optional measured-life cut (`--min-life`, e.g. `10000` cycles) to `src/multifat/report/ranking.py` (`filter_measured_life`, `evaluate_ranking(..., min_life=...)`) and `src/multifat/cli/rank.py`, filtering assessed failures (`Flag == 1`) on measured life only and reporting both uncut and cut rankings when requested.
- Next action: open PR for Issue #14 closure; next backlog item is #24 (batch audit: CX18 vs 30NCD16, AISI316L Janssens vs Braun).

## Frozen v15 comparison cohort, shared assessment IDs and article tables (20 December 2026)

- Branch `feat/freeze-v15-cohort` from `main` (`788f5a0`), completing backlog item 3 (decision d155).
- Added `src/multifat/report/cohort.py` (`ObservationRecord`, `MaterialCohort`, `FrozenCohort`, `CohortEvaluation`, `freeze_cohort`, `score_frozen_cohort`) and `examples/freeze_v15_cohort.py`:
  - Pins exact Git commit (`788f5a0a100d88a1177e9b0e4e36ba2337a3c105`), `IMPLEMENTATION_REVISION` (`2026-12-19`), calibration mode (`scatter`), J2/shear rules (`mcc` / `default`), `RANKING_HOLD`, `UNDER_REVIEW`, workbook/overlay SHA-256 hashes, dataset fingerprints, and every specimen/observation ID (`assessed`, `reference_axial`, `reference_torsion`, `out_of_scope_polygon`, `runout`).
  - Scores every method on the exact shared assessment IDs per material (excluding pure R = -1 axial/bending and torsion reference tests and out-of-scope polygons for all methods: Susmel = 28 Tables 4-5 tests, Gates = 24 shared tests, Kim = 13 shared tests; complete-cell rule enforced; cross-batch strictly rejected from within-batch scoring and reported separately).
  - Recomputed from a full 23-material `--models all` pipeline snapshot on `WorkstationUniPi` (477 life CSVs, 407 fatigue-limit FI CSVs), NOT from the live gallery: 20/23 materials ranked (11 life, 9 limit; `AISI316L`, `Ti6Al4V_Meneghetti`, `Ti6Al4V_Delahay` excluded and recorded), 813 cells, 58 exclusions, paired dataset bootstrap (`paired_se_*.csv`, `paired_pairs_*.csv`), life diagnostics, separate cross-batch summary, and booktabs LaTeX tables in `examples/data/v15_cohort/tables/` with canonical LF SHA-256 verification (`artifact_hashes.json`, `--check`).
- Added `tests/test_cohort.py` (Susmel/Gates/exclusions pinning, shared-ID trimming, incomplete/non-finite/cross-batch/RANKING_HOLD exclusions, tamper detection, committed artifact integrity).
- Next action: review/PR `feat/freeze-v15-cohort`; next backlog item is #14 (calibration manifests & Findley author vs scatter on identical held-out IDs).

## Polygon reductions for invariant criteria: CROSSLAND and SINES (20 December 2026)

- Branch `feat/polygon-invariants` from `main` (`ea59775`).
- Extended polygon path support beyond the four CP criteria of PR #191 to the MCC invariant criteria:
  - Added `src/multifat/models/invariant_methods/polygon_invariants.py`: exact 5-D isometric $J_2$ map (`deviatoric_to_5d`), deterministic Welzl minimum enclosing ball (`enclosing_ball`), `polygon_sqrt_j2_amplitude` (`rule="mcc"` exact; `rule="mce"` raises `LoadingScopeError` per Q3), `polygon_hydrostatic_extrema`, and `polygon_peak_principal_stress`.
  - Enabled `path_support` on `CROSSLAND` and `SINES` (`"polygon"` when `np_j2_rule == "mcc"`, `"harmonic"` when `"mce"`), plugging directly into PR #191's `evaluate_case(..., path=None)` contract with zero change to harmonic numerics.
  - Added `tests/test_polygon_invariants.py` (Gates triangle & Kim diamond closed forms, quadratic $O(K^{-2})$ convergence to harmonic ellipses, Q3 `mce` skip with `Flag = 3`, end-to-end `Paths`-sheet workbook evaluation and `Error_load` round-trip) and updated `tests/test_paths_scope.py` (`SWT` out-of-scope, `MWCM` and `CROSSLAND` capable).
- Next action: open PR for invariant polygon reductions.

## Arbitrary periodic loading, phase 1 (d150-d153), and the maintainer's backlog (19 December 2026)

- Merged: #185 (design note), #186 (d149), #187 (checkpoint), #188 (literature dossiers A-E),
  #189 (d150: `mcc` shear rule beside `longest_chord`, no output change), #190 (d151: `Paths`
  sheet, closed polygonal paths, `Flag = 3` per-test skip), #191 (d152: polygon reductions for
  FS, MWCM, MATAKE, MCD; comparisons on the tests every method evaluates, `common_scope`).
- **In progress, branch `data/kim-gates-polygons` (no PR yet), d153:**
  - done and committed: Gates Tri tests in `23_Al2024_T3_Gates` (builder, overlay and MANIFEST
    repointed; 45 failures and 3 run-outs bitwise unchanged); new `26_Cr5_WorkRoll_Kim`
    (`tools/build_kim_work_roll.py`, overlay, MANIFEST, nu = 0.3 declared, Sigm1 536.6 /
    Taum1 650.8 MPa, t/f = 1.21); `tests/methods/test_gates2017_fig6.py` (FS, Eq. 2, k = 1:
    Fig. 6 lives reproduced on the plane of largest damage, `_ext`, +0.1/+1.9/+0.4 %; the
    max-shear-range plane `""` does not reproduce them); `tests/test_kim_dataset.py`; common-test
    rule applied in `examples/build_load_error_ranking.py` and `examples/np_errors.py`
    (`subsets.out_of_scope_observations`; np_errors now skips the `Comparison/` folder);
    `IMPLEMENTATION_REVISION` 2026-12-19; d153, CHANGELOG, PROVENANCE, README.
  - docs fixed after the maintainer's review: proportional-path timing stays in the workbook;
    fatigue-index output marks skipped polygons with `Validation_level = out_of_scope`.
  - running when this was written (scratchpad, may be lost): snapshot main vs branch on Santus
    and Gates (`snap153_*`), then derived-data regeneration (`regen153.sh`, results `rank153`,
    `j2m153`, `j2e153`, `batch153`).
  - run result (19 December 2026): regeneration stopped in `examples/np_errors.py`
    (`path_measures`/`_history`, line ~63) on the polygon cases of Gates and Kim, which refuse
    harmonic access: compute f_NP from the vertices or skip polygon cases there (and check the
    other derived scripts for the same access). The partial outputs were discarded. Snapshot
    Santus+Gates: 219/1162 outputs differ (Gates Tri rows, `polygon_path_results.csv`); still
    to be checked file by file (Santus must be unchanged).
  - **next action:** fix np_errors first, then rerun if lost: regression snapshot (Santus, Gates; expect only the Gates Tri
    rows and `polygon_path_results.csv` to change), regenerate derived data (ranking, NP errors,
    J2, batch, gallery) on this branch, check that Kim runs end to end and that existing
    materials' ranking rows are unchanged, full pytest, open the PR.
- **Maintainer's backlog (review of 19 December 2026), in this order:**
  1. *Ranking life diagnostics* (#183 follow-up): `report/ranking.py` drops a whole
     method/material cell from the load ranking when an assessed failure has a non-finite
     `Error_load`, and the loading-type report drops those rows. Keep the all-or-nothing load
     rule, but report life diagnostics separately, including valid +inf predictions of excluded
     cells; show `n_load` and `n_life`. Regression case: 4 failures, 1 infinite prediction
     without a load error, 2 within x3 -> life report 1 infinite and 2/4 (not 0 and 2/3).
  2. *TVEIT2025 stage 2 with Arda* (PR #114 open): rebase; check the same-batch reference
     strengths, the three axial calibration IDs, whether the other fully reversed axial failures
     are scored; direct inversion vs path interpolation on a few cases (a step, an unbracketed
     case); runtime for `--models all`. Until then keep stage 1 out of the inputs of the main
     ranking, not only out of the printed table. (Do not modify TVEIT2025 code ourselves.)
  3. *Freeze the v15 comparison cohort*: pin commit, workbooks/overlays, calibration mode,
     specimen IDs; compare methods on shared assessment IDs (start with Susmel Tables 4-5, the 8
     torsion tests inform the reference strength, and Gates, whose method cohorts differ);
     record exclusions, run-outs, coverage; keep cross-batch separate; recompute the article
     tables and paired bootstrap from that snapshot, not from the live gallery.
  4. *Close #14*: scatter minimisation stays default, author mode a labelled option; finish
     per-constant source and observation manifests (tests behind supplied Summary values,
     held-out IDs, censoring rules); Findley: author vs scatter on identical held-out IDs, and
     describe author inputs as fitted reference strengths.
  5. *Close #24* (batch audit): CX18 vs 30NCD16 (duplicated observations, borrowed limits),
     AISI316L (Janssens vs Braun, no cross-use of parameters without justification); keep open
     30NCD16 rows 17-28 (E.21 405 vs 450 MPa), 25CrMo4 run-outs below the reference life and
     pressure provenance, 34Cr4 legacy HRZ rows (HRZ15-17). Meneghetti/Delahay already recorded.
  6. *Polygons*: Kim as second experimental check after Gates; keep unsupported paths out of
     scope and the common-specimen rule; timing-dependent multi-loop counting stays separate.
  7. *Triage #65 (data) and #13 (methods)* after the release checks: verify waveform, control
     mode, endpoint, censoring; Lee SM45C on hold until the original confirms control mode and
     stress basis; new methods need a distinct formulation, traceable calibration, a numerical
     reference.
  - Do not redo: taxonomy #184, steel-only fallback guard #180, MGSE_ZHU coefficient source #181.
- Library: the 15 counting papers and the 8 variable-amplitude sources were received and read
  (dossiers A-G in `docs/research/periodic-loading-literature/`); still wanted: Wang & Brown
  1993/1994, Mamiya, Araújo & Castro 2009, Zenner et al. 1983/1985, Konstruktion 1980.

## Issue #61 completion: Taxonomy-driven CSV outputs and approach-grouped catalogue docs (18 December 2026)

- Branch `feat/issue-61-taxonomy-wrapup` (merged with `main` at `0315a39`).
- Completed the remaining Issue #61 deliverables (following PR #125):
  - Updated `src/multifat/report/export_csv.py`: `infer_method_family()` now resolves registered methods (including `_ext` and `.variant` labels) from `multifat.models.taxonomy` (`approach_label`) instead of code directories, falling back to module paths only for unregistered custom stubs. Added `infer_method_taxonomy()` and appended `Method_quantity` and `Method_approach` at the end of every exported CSV (preserving backward compatibility of all existing columns and zero numerical change). `multifat-compare` plot colouring by `Method_family` automatically follows the taxonomy.
  - Updated `tools/generate_method_docs.py`: grouped the `METHODS.md` progress overview, catalogue sections, and `docs/methods/<approach>.md` detail pages by evaluation approach (`Invariant`, `Critical plane`, `Integral`, `Incremental`, `Load path`, `Unclassified / pending review`), displaying the controlled taxonomy alongside the legacy `primary_family` field, and removing stale legacy family pages under `docs/methods/`.
  - Added tests in `tests/test_taxonomy.py` verifying `infer_method_family`, `infer_method_taxonomy`, and CSV column layout.
- Next action: PR #184 closing Issue #61.

## Issue #37 completion: Path-grouped native-life load error and per-loading-type life view (17 December 2026)

- Branch `feat/path-load-error-issue-37` (merged with `main` at `eae6987`).
- Completed the remaining Issue #37 deliverables:
  - Added `src/multifat/eval/path_load_error.py` implementing path-grouped S–N curve interpolation for native-life `Error_load` (`group_cases_by_path`, `build_path_sn_curve`, `interpolate_path_load_error`, `evaluate_native_load_errors_by_path`, `native_life_load_errors_by_path`):
    - Groups tests strictly by normalised stress (and elastic strain) harmonic tensors, never by text labels (verified: `42CrMo4_Santus` -> 3 paths, `Al7075_T6` -> 9 paths).
    - Interpolates linearly in $\ln N$ vs $\ln s$ on smooth finite segments with adaptive refinement near S–N knees (`max_log_life_gap = 0.6`, `dx <= 0.04`).
    - Bisects endurance-limit (`inf` -> finite) and sharp step transitions to `load_tol` (`1e-3`) and takes $s^*$ from the tight bracket, never drawing a straight line across a step.
    - Delegates singleton paths directly to `native_life_load_error`.
  - Extended `ComparisonCapabilities` (`src/multifat/models/comparison.py`) with `load_error_method: Literal["direct", "path"] = "direct"`; enabled `TVEIT2025` with `{"load_error": True, "load_error_method": "path"}` without modifying `tveit2025.py` (which has open PR #114).
  - Wired `--load-error-method {auto,direct,path}` through `multifat-run` (`src/multifat/cli/run.py`) and `multifat-pipeline` (`src/multifat/cli/pipeline.py`, `Job`), applicable to every native-life model (`MDC`, `MMCCM`, `MOREL`, `LIUMAHADEVAN`, `TVEIT2025`) while keeping existing defaults unchanged (0 numerical drift on non-TVEIT2025 models).
  - Added life-view metrics (`n_inf_pred`, `f3`) to `compute_cell_stats` / `compute_method_ranking` and per-loading-type breakdown (`compute_loading_type_stats`, including `sq_err_share`) in `src/multifat/report/ranking.py`, exported as `ranking_loading_type_stats.csv` by `multifat-rank`.
  - Added tests in `tests/test_path_load_error.py` (direct-vs-path parity within `2e-3` across `MOREL`, `MDC`, `MMCCM`, `LIUMAHADEVAN`; step-discontinuity bracketing; scope-edge NaN handling; singleton delegation; workbook path grouping; pipeline `--load-error-method path`) and `tests/test_ranking.py`.
  - Updated `docs/comparison-capabilities.md` and `tests/data/notation_allow.txt`.
- Next action: PR #183 closing Issue #37.

## HRZ 1984 check of 34Cr4 (d149) and arbitrary periodic loading note (18 December 2026)

- Merged: #182 (checkpoint), #185 (design note `docs/research/arbitrary-periodic-loading.md`:
  one period as a closed polygonal path given by its vertices, `path_support` capability, scope
  limited to convex planar single-loop paths until a multiaxial counting method is chosen,
  literature table with Crossref-verified DOIs), #186 (d149: Heidenreich, Richter & Zenner 1984
  Table 2 transcribed in `Experimental_Data/sources/HRZ1984/`, row-to-series map tested;
  `21_34Cr4_Zenner1983` row 27 = series 21, lambda_xy = 4, overlaid to 80 Hz and excluded as
  non-synchronous; `IMPLEMENTATION_REVISION` 2026-12-18).
- Maintainer decisions for the note: input as a `Paths` sheet of vertices; a criterion with no
  source definition for non-harmonic paths is skipped (also J2 by MCE); multiaxial cycle
  counting to be implemented from the literature (papers requested from the library). Open:
  implementation order (Q5).
- Evidence for d149: snapshot on `21_34Cr4_Zenner1983`, each of the 42 FI files loses only the
  series-21 row, fingerprint unchanged (run-outs only); derived data change only in that
  dataset's n (6 -> 5); full suite 4139 passed.
- Findings left as metadata: `22_34Cr4_FKM105` = series 27-41 (FKM-Heft 105 no longer needed);
  `5_34Cr4` HRZ15-17 not in the 1984 paper (likely Konstruktion 32:143-152, 1980), HRZ04/HRZ06
  are tentative tests, charges 1-2 are solid bars although the workbook says hollow; FatLim
  Hei16 = series 42.
- Library requests: Wang & Brown 1996 I-II, Meggiolaro & Castro 2012 I-II, Bibbo 2022, Anes
  2014, Papadopoulos 1998, Bernasconi & Papadopoulos 2005, Mamiya & Araújo 2002, Araújo 2011,
  Langlais 2003, Dong 2010, Susmel & Tovo 2011, Carpinteri 2017, Zenner, Heidenreich & Richter
  1983 and 1985, the 1980 Konstruktion report; still missing Bäumel & Seeger 1990, Li 2021
  uniaxial data, Su & Zhu 2022, Wang & Yao 2006, Lee 1985.
- Next action: Q5 decision, then phase 1 of the note (vertex input, exact reductions for
  convex planar single loops, sinusoid-convergence and closed-form tests, Gates Fig. 6
  reproduction for FS).

## Material class (d147) and k_MGSE (d148) (16 December 2026)

- Merged: #179 (checkpoint), #180 (d147, closes #176: Summary column `Material class`; the
  steel form of the uniform material law, Bäumel & Seeger via Zhao 2020, is used only for steel
  or undeclared classes, otherwise `MissingParamsError`; 25 overlays declare the class;
  affects MMCCM, and GSA and LIU2021 without supplied sigma_f, tau_f; `IMPLEMENTATION_REVISION`
  2026-12-16b), #181 (d148, closes #177: Zhu 2018 Eq. (12) takes sigma_f, b_fat, tau_f, b0 from
  the workbook first, the R = -1 fits otherwise; revision 2026-12-16c).
- Evidence for d148: snapshot on Gates, Reis, FABEST, FABEST_bar and Santus; only MGSE_ZHU and
  its master-curve row change. k_MGSE: Reis 2.080 -> 1.784, FABEST 1.056 -> 1.311, Gates
  1.862 -> 1.587; FABEST_bar (scatter search) and Santus unchanged. Full suite 4101 passed;
  ranking, NP, J2, batch and gallery regenerated.
- Noise note (d147): overlaid workbooks are re-saved in memory, so `15_Ti6Al4V_Berto` stresses
  move by < 1e-12 relative and its Case_id/Observation_id change; no printed value changes.
- The d147 CHANGELOG entry wrongly listed MGSE_YU and LI; corrected in #181.
- Library status unchanged: FKM-Heft 105 optional; still missing Heidenreich, Richter & Zenner
  1984, Li 2021 uniaxial data, Su & Zhu 2022, Wang & Yao 2006, Lee 1985, Bäumel & Seeger 1990
  (needed for an Al/Ti uniform material law).
- Next action: maintainer's choice among arbitrary periodic loading (Kim 2004, Gates triangular
  tests), remaining Chen candidates, Zenodo note update; article v15 later.

## Karolczuk dataset, record schema 1.1 and 25CrMo4 on Troost 1987 (16 December 2026)

- Merged: #173 (checkpoint), #174 (d145: `25_Al7075_T651_Karolczuk`, Karolczuk, Kluger &
  Palin-Luc 2021, 82 tests, Table 2 R^2 reproduced, limits from the authors' Kohout-Vechet curves
  at 1e6, declared nu = 0.33; invariant criteria skipped by their validity range, t/f = 0.54),
  #175 (issue #14: calibration record schema 1.1, `calibration_mode` and per-constant
  `procedures` with source-verification status and `used`; no output change), #178 (d146:
  `3_25CrMo4` E 127000 -> 217000 MPa and series 3/11 axial mean 170 -> 255 MPa from Troost, Akin &
  Klubberg 1987; `IMPLEMENTATION_REVISION` 2026-12-16).
- Issues opened: #176 (steel form of the uniform material law applied to aluminium and titanium
  datasets), #177 (k_MGSE from the repository Basquin fit while the models use the workbook
  constants). Both change numbers; decisions pending.
- Evidence: 25CrMo4 snapshot on `main` and branch (FI_load changes only on series 3/11; E moves
  the DP of strain-based criteria, not their indices); full suite 4043 passed on #175 and #178;
  ranking, NP, J2 and batch checks current.
- Troost 1987 also confirms the nominal FKM-105 description (Table 3, sigma_ya = sigma_xa, d141)
  and identifies FKM-Heft 105 (Heidenreich, Zenner & Richter, IABG-Vorhaben Nr. 59, Ottobrunn
  1983). The library offers it only as a paid loan from Germany after 7 January; reply draft
  given to the maintainer.
- Library status: received Troost 1987, Susmel & Petrone 2003, Kim 2004, Gates & Fatemi 2017,
  Karolczuk 2021, Li 2021 (already held). Still missing: FKM-Heft 105 (optional now),
  Heidenreich, Richter & Zenner 1984 (origin of HRZ rows 4, 6, 18 and HRZ15-17), the
  unpublished uniaxial data of Li 2021, Su & Zhu 2022, Wang & Yao 2006 and Lee 1985.
- Next action: see the maintainer's choice among #176/#177, the remaining Chen candidates,
  arbitrary periodic loading (for Kim 2004 and the triangular Gates tests) and article v15.

## Data provenance and new datasets from the Chen 2024 index (15 December 2026)

- Merged: #165-#168 (d140 follow-up, Zenodo and FatLim cross-checks, Chen 2024 assessment),
  #169 (d141: FKM-105 row 33 from FatLim Hei06, nominal FKM-105 stresses kept, origin of the six
  HRZ rows, `IMPLEMENTATION_REVISION` 2026-12-15), #170 (d142: Kim et al. 2004 transcribed, import
  deferred: triangular out-of-phase paths), #171 (d143: `23_Al2024_T3_Gates`, Gates & Fatemi
  2017, 48 tests, authors' Basquin limits at 1e6), #172 (d144: `24_Al6082_T6_Susmel`, Susmel &
  Petrone 2003, 44 tests, Fig. 13 reproduced, hybrid stresses, Sigm1/Taum1 from Fig. 13 at 2e6,
  declared nu = 0.33). Both new datasets are in the homepage ranking.
- Evidence: FKM-105 snapshot on `main` and branch (only the row-33 limit state changes); full
  suite 4032 passed on the Susmel branch; ranking, NP errors, NP sensitivity, J2 and batch
  checks current.
- Rule for future imports (d142): tests that are not single harmonics (triangular or general
  periodic paths) are transcribed but not imported until arbitrary periodic loading exists;
  limits from Basquin strengths at a stated life when a paper gives none, preferably the
  authors' own constants.
- Waiting on the library: Troost et al. 1987, FKM-Heft 105 (1983), Heidenreich, Richter & Zenner
  1984; Li et al. 2021 uniaxial data. Received and used: Susmel & Petrone 2003 (NILDE copy, not
  committed), Kim et al. 2004, Gates & Fatemi 2017.
- Next action: further stress-controlled Chen candidates (Karolczuk et al. 2021 7075-T651,
  Su & Zhu 2022 2198-T8, Lee 1985 SM45C, Wang & Yao 2006 LY12CZ) from their original papers;
  or the issue #14 calibration store; or article v15.

## LIU2025 cache, issue #14 levels and author calibration (14-15 December 2026)

- Merged: #161 (checkpoint), #162 (LIU2025 tie-exploration cache: 1725 s -> 366 s on every
  workbook, changes <= 4e-8), #163 (d139: `Validation_level` column, `<MATERIAL>_validation.json`
  with the R = -1 limit provenance), #164 (d140: `--calibration-mode author` for k_FI and L_LI,
  `examples/calibration_experiment.py`, results in `examples/data/calibration_experiment/`).
- Baseline: full regression snapshot of `main` at revision 2026-12-14 (before #162): differs from
  the d133 snapshot only in LIU2025. d139 verified on Santus and CX18 (`--models all`): every
  existing column unchanged.
- Maintainer decisions: levels design / within_batch / cross_batch / runout, ranking on
  within_batch; R = -1 limits are material properties, disclosed; author procedures stay
  optional (FIN and LI), production keeps scatter minimisation.
- Issue #14 open items: the immutable calibration store with per-constant selection manifests
  (protocol section 6a), author procedures for further criteria as their sources are checked, a
  cross-batch table beside the ranking in the article.
- Next action: plan with the maintainer (article v15 with the levels and the experiment, or the
  open data items).

## State after d134-d138 and article v14 (14 December 2026)

- `main` = fbe7058: #157 (d134), #158 (d136), #159 (d137), #160 (d135) and #151 (d125 note,
  d138) merged; `IMPLEMENTATION_REVISION` 2026-12-14; load-error ranking, NP errors, J2 and
  batch-comparison manifests and homepage figures regenerated. No open PR of ours; #114 (TVEIT2025,
  another contributor) is not ours to touch.
- Evidence: d135 was checked by running LIU2025 on every workbook, on the branch and on `main`
  (life datasets <= 4e-9; FI changes on 34Cr4, FKM-105 and Zenner 1983, one 34Cr4 case equal to
  the paper's surface-plane rule). The other PRs do not change outputs: d134 and d136 by
  construction, verified on the d133 snapshot for d136; d137 only adds files. No full regression
  snapshot has been run on revision 2026-12-14 yet.
- Article: zip v14 delivered (LIU2025 numbers, Table 5 paired comparison, ASTM sentence); the
  maintainer applies it on Overleaf. Shared files unchanged since v12.
- Known costs and limits: LIU2025 takes about six times longer on the fatigue-limit datasets
  (tie exploration at every trial load); on a flat tie key the plane is located to about 1e-4 rad
  (DP to about 1e-5).
- Open, needing material or a decision from the maintainer: FABEST_bar sigma_-1 (torsion strength
  from the tube specimen), the pressure columns of 25CrMo4 and 34Cr4, the FatLim item counts below
  the workbook rows (TAK 9 vs 11, Hei 8 vs 15, HRZ 12 vs 20), the Li et al. (2021) L weights not
  reproducible from Table 1, Yu et al. (2017) without tabulated predictions; issues #13, #14, #24,
  #37, #61, #65.
- Next action: run the full regression snapshot on `main` (new baseline for revision 2026-12-14),
  then the plan agreed with the maintainer.

## d125 decisions d134-d138 (14 December 2026)

- Maintainer decisions on the five d125 items, one branch and PR each:
  - d134 CARSPA specimen frame only (`requires_specimen_frame`, refused on FE and history
    inputs): `methods/carspa-specimen-frame`;
  - d135 LIU2025 ties to the larger normal stress peak, also on a 3-D cone (`tie_key_on_planes`,
    `explore_tie_key`): `methods/liu2025-tie`; LIU2025 moves by at most 4e-9 on the workbooks;
  - d136 flat-curve threshold on `dp_degree * k`: `eval/k-threshold-dp-degree`, no output change;
  - d137 dataset-level paired bootstrap beside the ranking (pairs on shared datasets):
    `report/paired-bootstrap`, new files only;
  - d138 regression direction kept (ln DP on ln N); ASTM E739 sensitivity reported in
    `docs/research/d125-open-items.md` (this branch).
- Merged: #157 (d134), #158 (d136), #159 (d137), #160 (d135, revision 2026-12-14; LIU2025 FI
  changes on the 34Cr4 fatigue-limit datasets, life datasets <= 4e-9). This PR (#151) closes
  d125 with the decisions and the ASTM sensitivity rerun after d133.
- Done: article v14 delivered (see the section above).

## MGSE_YU plane rule (d132), FatLim s0/t0 (d133) (11 December 2026)

- d132 merged (#154): MGSE_YU critical plane = maximum shear strain amplitude. Snapshot
  `snap_mgse -> snap_d132`: only MGSE_YU (not `_ext`) changes.
- d133 on `data/fatlim-s0-t0`: overlays add s0 (and t0 for FKM-105) of Böhme & Papuga (2024),
  Table 2. Snapshot `snap_d132 -> snap_d133`: on 25CrMo4, 34Cr4, 34Cr4_FKM105 only BP, CAIM, MMMH,
  MMP, OTT, RFB (and WANG2018 on 34Cr4) change; SIH now runs there (mean-stress cases need Sig0).
- Revision 2026-12-11; load-error ranking, NP errors, J2 manifest regenerated (e308658); batch
  comparison and gallery being regenerated.
- Article v13: with SIH on six datasets (K = 6 >= 4) it becomes the best integral criterion
  (Z = -0.77) and first for lambda < 0.30; on its six datasets BP scores -0.72. Maintainer
  decision (14 December 2026): SIH stays first, with the coverage caveat in the text.
- d133 merged (#155); zip v13 delivered.
- Next action: decisions on the open d125 items (#151).

## MDC mean-stress scope (d130), MGSE_ZHU plane rule (d131) (10 December 2026)

- Branches: `methods/mdc-mean-scope` (from `main` 326bfd9) and `methods/mgse-zhu-plane` (stacked).
- d130: MDC raises `LoadingScopeError` when the critical plane carries a mean normal stress
  (generic `scope_probe`/`check_scope` hook in `CPModelAdapter`); mean shear alone stays in scope.
- d131: MGSE_ZHU critical plane = maximum shear strain amplitude (Zhu 2018, p. 281), ties to the
  larger MGSE; `_ext` keeps the maximum MGSE. `k_MGSE` from Eq. (12) as printed; Table 3 is a
  strict xfail (not the 5e3-5e4 mean of Eq. 12). Citation fixed to IJF 112 (2018) 279-288.
- Checks: focused tests, lint, generators, check_docs, scientific reviews; regression snapshot
  main -> MDC -> MGSE (result in the PRs).
- Open from d125: MSWT history, CARSPA frame, LIU2025 tie, k > 15 threshold, regression direction,
  paired bootstrap, 34Cr4 row 2, AISI316L Table 4, FABEST_bar, pressure columns. Ranking, homepage
  and article data are not regenerated for d130/d131 yet.
- Next action: merge the two PRs in order when green; then regenerate the ranking if numbers moved.

## Scientific review, decisions d125-d127 (9-10 December 2026)

- Six reviews by independent agents (critical-plane A and B, invariant/integral/energy, eval and
  statistics, data, docs); each acted-on finding re-checked. Branch
  `review/scope-ties-ranking-data`, PR #145.
- Done: material scope (MaterialScopeError for inverted / singular criteria), conjugate planes in
  the plane search (frame invariance), complete-cell rule in the ranking, Santus limits (d126),
  30NCD16 duplicates (d127), smaller fixes, docs; ranking, NP, MCC/MCE and batch comparison
  regenerated; article v10 prepared from a full pipeline run.
- Open: the list in d125 (MDC mean stress, MGSE_ZHU Eq. 12, MSWT history, CARSPA frame, LIU2025
  tie, k > 15 threshold, regression direction, paired bootstrap, 34Cr4 row 2, AISI316L Table 4,
  FABEST_bar, pressure columns).
- Next action: merge #145 when green; deliver article v10.

## S65A = Bomas et al. 2010 SAE 52100, decision d124 (9 December 2026)

- Branch `data/bomas2010-s65a` from `main` (`c31714a`), `main` with #143 merged in.
- New overlay `13_S65A` (Summary = Bomas values, row 5 mean 1251 MPa), MANIFEST fingerprint,
  test `test_s65a_workbook_holds_bomas2010_sae52100`.
- Numbers: S65A fatigue-limit outputs change for every model (pipeline main vs branch on S65A;
  e.g. GSE RMS 0.36 -> 0.09, CROSSLAND 0.28 -> 0.39); LIU2025 and ZHANGYAO now run on S65A.
- Regenerated from a full ranking run (life + limit workbooks, `--models all`): load_error_ranking
  (only the S65A rows change, 39 -> 41), np_errors, np_sensitivity, np_tubes (S65A in the small
  solid group, maintainer 9 Dec), homepage ranking figure; MCC/MCE comparison from an extra
  `--j2-amplitude mce` run.
- Next action: j2_amplitude regeneration, full suite, PR; then the Overleaf update (zip of 9 Dec).

## 30NCD16 1989 rows, decision d123 (9 December 2026)

- Branch `data/froustey1989-bending` from `main` (`c31714a`). Papers supplied by the maintainer on
  9 Dec: Froustey 1989, Bomas 2010, Troost 1988 (Mat.-wiss. 19:406-407), Liu & Zenner 1993 Teil 1.
- Done: overlay on `4_30NCD16` (Summary row 3 `plane bending`, Dataset rows 29-39 `BENDING`); test
  updated; dataset fingerprints unchanged.
- Found: 30NCD16 rows 17-28 are not in the 1989 paper (source open).
- Other papers:
  - Bomas 2010: the S65A workbook is SAE 52100 bainitic (Rm 2467, Rp0.2 2115, E 202 GPa, S_D 866,
    T_D 541 MPa, 1e7, solid d = 6 mm, axial + torsion); its Summary holds other values, and row 5 has
    the mean of R = 0.6 for variant 6 (R = 0.5): next branch;
  - Troost 1988 is a two-page summary without the 25CrMo4 channels: Konstruktion 39 (1987) 479-488
    still needed;
  - Liu & Zenner 1993 gives the 34Cr4 data only normalised in figures: FKM-Heft 105 still needed for
    the geometry.
- Next action: PR; then the S65A branch (Bomas 2010).

## CX18 / 30NCD16 bending label, decision d122 (3 December 2026)

- Branch `data/lasserre-bending` from `main` (`74913a0`).
- Overlays `2_CX18` and `4_30NCD16`: `BENDING` on the 1992 rows, Summary `Axial fatigue limit
  loading` = `bending`. 1989 rows of 30NCD16 left as supplied (paper not checked).
- Test `test_lasserre1992_limits_are_bending`; dataset fingerprints unchanged (no number moves).
- Modified: the two overlays, `tests/test_dataset_overlays.py`, decision log, PROVENANCE, CHANGELOG.
- Next action: PR. Open: the 1989 paper (doi:10.1016/0142-1123(89)90436-2), 34Cr4 (FKM-Heft 105),
  S65A (Bomas 2010), 25CrMo4 (Troost 1987).

## WANG2018 zero-sum sign (3 December 2026)

- Branch `fix/wang2018-zero-sum` (from `main`). The Windows CI of PR #140 (F4, TenTor) showed
  that `weighted_plane_angle` took the sign of a signed sum that vanishes by symmetry (Bai004,
  SiB016 differed between Linux and Windows). Over the workbooks, 353 of 623 tension-torsion paths
  have |signed| <= 1e-9 x magnitude.
- Fix: `SIGN_RTOL = 1e-9`; such a sum counts as zero, phi_hat >= 0 (the documented rule). Test
  `test_zero_signed_sum_gives_positive_angle` (15 pure-tension cases gave -45 or +45 deg before).
- Regression: `multifat-pipeline --models WANG2018` on every workbook, `main` against the branch:
  only GGG60 rows 4-5 `FI_load` change (2.38784 -> 2.38945, 3.01662 -> 3.01694); all other
  outputs equal to 3e-15.
- Modified: `wang2018.py`, `tests/methods/test_wang2018.py`, `docs/method-guides/WANG2018.md`,
  `docs/method-sheets/sheets/WANG2018.tex`, `docs/method-audit.md`, CHANGELOG.
- Next action: PR; then merge `main` into `data/cizova2021-tentor` (#140) and re-check the WANG
  cross-check tests on both platforms.

## F4: KHALIJ, WANG2018, MDC, SIH on the 163 FatLim TenTor cases (3 December 2026)

- Branch `data/cizova2021-tentor` from `main` (`7de8fd5`). F2 is PR #139, approved for merge
  when CI is green.
- Done:
  - `tests/data/papers/cizova2021_tentor.csv` (xlsx = Results_TenTor.mat to 5e-12);
  - `tests/methods/test_cizova2021_tentor.py`: 11 tests;
  - audit notes, CHANGELOG.
- Findings:
  - KHALIJ exact;
  - WANG2018 within sampling, plus 13 undefined-plane cases; on these the repository's sign was
    platform-dependent (Windows CI), fixed by PR #141 (`SIGN_RTOL`), merged into this branch;
  - MDC exact with the thesis tie rule and ill-conditioned out of phase. This is relevant for the
    article: the thesis reports Margetin as worst on brittle out-of-phase cases, and that is
    partly this effect.
- Not compared:
  - Böhme: the thesis form is from a 2020 submitted paper; the repository's BP is Böhme &
    Papuga 2024, another formulation;
  - PCN: not implemented;
  - LZ is compared after all: SIH equals the thesis LZ on 42 zero-mean rows (1e-8 / 2.1e-5).
## F2: FatLim cross-check (3 December 2026)

- Papuga authorised the FatLim data (maintainer, 3 Dec). Branch `data/cizova2021-fatlim` from
  `main` (`7de8fd5`, #138 merged).
- Done:
  - `tests/data/papers/cizova2021_fatlim.csv` and `cizova2021_dummy.csv`, built from the appendix
    .mat files with the scratch script `f2/extract.py`;
  - `tests/methods/test_cizova2021_fatlim.py`: 19 passed, 2 strict xfails;
  - docs/shear-amplitude.md section, CHANGELOG.
- Article: the v7 zip has been uploaded by the maintainer (verified 3 Dec). The co-authors removed
  the PCR row of table3_models.tex. Next is the v8 delta: the MCC/MCE paragraph and table in
  ResultsDiscussion.
- Open:
  - F4 (163 TenTor cases with IDs: KHALIJ, WANG2018, MDC);
  - MOI and the new criteria wait for their papers.

## F1b: sqrt(J2,a) rule in the pipeline and MCC/MCE comparison (3 December 2026)

- Branch `feat/j2-amplitude-pipeline` from `main` (`879323b`, #137 merged).
- Done:
  - `multifat-pipeline --j2-amplitude` on the life and fatigue-limit paths, with labelled outputs
    and the setting recorded only when selected;
  - default identical to `main` (52 CSVs);
  - `examples/j2_amplitude_comparison.py`, CSV, manifest, figure, guide section, tests.
- Result (strong NP tests):
  - Crossland bias -0.21 -> +0.07 (failures) and -0.13 -> +0.01 (limits); RMS 0.23 -> 0.14 and
    0.18 -> 0.13;
  - Sines better on failures, worse on limits.
- Pipeline runs used: scratchpad `j2p_def` (MCC) and `j2p_mce` (MCE).
- Next action: full suite (running), commit, PR. Then the article material (MCC/MCE paragraph),
  then F2 when Papuga answers.

## F1: sqrt(J2,a) rule of CROSSLAND and SINES (3 December 2026)

- Branch `feat/j2-amplitude-option` from `main` (`b412e6a`, PRs #134 and #135 merged). #136 (tubes)
  is approved for merge once CI is green.
- Done:
  - `sqrt_j2_amplitude(rule=)`, `np_j2_rule` on CROSSLAND and SINES (default "mcc");
  - `eval/j2_amplitude_option.py` and `multifat-run --j2-amplitude`, which writes the label
    `<MODEL>.j2_mce` and a sidecar;
  - tests (Eq. 81, proportional coincidence, CLI);
  - docs: guides, audit, shear-amplitude.md, CHANGELOG; `rule` allow-listed.
- Regression: `multifat-pipeline --models CROSSLAND,SINES` on every workbook, `main` against the
  branch; the 52 result CSVs are identical, and only timestamps and paths differ.
- Not in F1: a `multifat-pipeline` option (fatigue-limit path). The article comparison of MCC and
  MCE comes in F2 or with the article material.
- Next action: full suite (running), then commit, PR and CI.

## Non-proportionality on thin-walled tubes (3 December 2026)

- Branch `feat/np-thin-tubes` from `main`. PRs #134 (PCR) and #135 (F0) are open and watched.
- Maintainer decisions:
  - Jan Papuga's idea of a tube-only study, with small solid specimens apart and attributed to him;
  - common Basquin slope for short series;
  - tau read at the outer surface, with the mean-radius effect quantified.
- Done:
  - `np_sensitivity(method="common_slope", tau_scale=...)`; defaults unchanged
    (`np_sensitivity.py check` passes);
  - `examples/np_tubes.py`, `specimens.json`, `np_tubes.csv`, `np_tubes.png`;
  - guide section, tests, CHANGELOG.
- Results:
  - FABEST 1.021 (0.989-1.052);
  - Wang 1.033 / 1.036 / 1.063 at 30 / 45 / 90 deg;
  - 34Cr4 limits 0.996-1.057;
  - Reis: slopes differ (p = 0.003), overlap value 1.062;
  - the radius moves lambda by 3-8 % and eta by < 1e-4.
- Excluded:
  - 25CrMo4: pressure copied into the radial columns; Troost 1987 to check;
  - AISI316L: no in-phase reference.
- Open:
  - an overlay for the 30NCD16 / CX18 "AXIAL" label (bending-torsion per Lasserre 1992): done,
    d122 (branch `data/lasserre-bending`);
  - checks of the 34Cr4 geometry (FKM-Heft 105) and of S65A (Bomas 2010).
- Next action: the article material for the maintainer's zip (sections not touched by Koen).
## Stress-path processing, Cízová (2021) and Papuga et al. (2021): F0 (2 December 2026)

- NP work (PRs #131-#133) is merged in `main`; branch `feat/papuga2021-path-verification` from
  `main` (`074af50`).
- Maintainer request: review the Cízová thesis, Papuga, Cízová & Karolczuk (2021),
  doi:10.3390/ma14010206, and the MATLAB appendix for what the repository can use. The plan was
  agreed on 2 December:
  - F0: page-level verification of the harmonic MCC/MCE identities;
  - F1: `np_j2_rule` for sqrt(J2,a) in CROSSLAND/SINES, with MCC as the default (Papadopoulos
    1997), MCE opt-in (`CROSSLAND_mce`, `--j2-amplitude`) and the rule stored in the calibration
    record;
  - F2: benchmarks:
    - the 455 synthetic sensitivity cases;
    - FatLim ΔFI row by row against `FatLimResults*.mat`, whose means equal thesis Tab. 6.1-6.3
      and article Tab. 2-3;
  - F4: cross-checks of KHALIJ, WANG2018, MDC and CROSSLAND on the 163 TenTor cases with IDs;
  - F7: the article.
- Deferred:
  - MOI, until Meggiolaro & Castro 2015 and Meggiolaro et al. 2016 arrive;
  - QCP, PCN and PIN 2019, after F2, each from its original paper.
- FatLim data: the maintainer reports that Papuga authorises them in the repository. The email
  asking for the written confirmation is drafted; cite it in the CSV headers.
- F0 done:
  - `tests/methods/test_papuga2021_path.py` (47 passed);
  - `docs/shear-amplitude.md` verification section;
  - bibliography line and CHANGELOG.
  No source changed, so outputs are unchanged by construction.
- The thesis inputs and results are outside the repository, in the session scratchpad
  (`papuga_phd/priloha`). They are read with `python -I`.
- Next action: F1. It adds `rule` to `sqrt_j2_amplitude`, the `np_j2_rule` attribute, the
  `CROSSLAND_mce`/`SINES_mce` variants and the option mirroring `eval/shear_amplitude_option`,
  followed by the full regression snapshot (default unchanged).
## PCR withdrawal (2 December 2026)

- Branch `withdraw/pcr` from `main` (`074af50`).
- Maintainer request: J. Papuga regards PCr (Papuga & Růžička 2008, Eq. 17) as intrinsically
  incorrect, so it is removed, with a warning if anyone implements it again.
- Done:
  - `references.WITHDRAWN_METHODS` and `WithdrawnMethodWarning`; requests are skipped, and a
    registration by name or by source equation warns and fails a test;
  - catalogue status `withdrawn` (G01); guide and sheet removed; docs regenerated;
  - ranking, `np_errors` and batch comparison regenerated from full runs. The per-method rows are
    identical; only cross-method aggregates move (README numbers updated).
- Full suite: before regeneration only the stale-data checks failed. The focused suites pass after
  regeneration.
- Not done:
  - a full `regression_snapshot` (removal only, other model code unchanged);
  - `docs/batch-comparison.md` offsets table (already from an earlier run; within 0.004 of the
    current CSV);
  - the article.
- Next:
  - PR when the maintainer asks;
  - then the tube-only NP study (FABEST, Wang, 34Cr4, 25CrMo4; Reis as small solid), agreed on
    2 December.
- The F0 branch `feat/papuga2021-path-verification` is pushed, with no PR yet.

## Non-proportionality: Itoh et al. (1995) path measure, phase 1 (30 November 2026)

- Branch `feat/itoh-np-factor` from `main` (`f18f866`, PR #131 merged).
- Maintainer request: use the supplied NP papers to study the non-proportionality effect in the
  different materials. Plan agreed (30 Nov): (1) NP path measures in `history/`; (2) material NP
  sensitivity eta_NP = von Mises amplitude OP / IP at equal life, N_ref = 1e6, no extrapolation;
  (3) relation with material indicators (beta = Rm/Rp0.2 - 1, tau_-1/sigma_-1, class);
  (4) per-test f_NP descriptor joined to the errors; (5) docs and article. Savchuk et al. (2026)
  only cited. Itoh's criterion (Eq. 9) and Shamsaei-Fatemi alpha not implemented (low-cycle,
  strain-controlled; no cyclic curves in the workbooks). Sonsino 2009 (welds) and Susmel-Taylor
  2011 (notched, uniaxial VA) out of scope.
- Phase 1 done: `history/np_factor.py`, `tests/methods/test_itoh_np_factor.py` (40 passed, 8 strict
  xfails: Table 2 at 0.8 %), paper CSVs, notation rows, load-histories section, audit bullet,
  catalogue N52 (original paper and DOI), CHANGELOG. No source outside `history/` changed, so
  model outputs are unchanged by construction (no regression snapshot needed).
- Waiting for the maintainer: Kanazawa, Miller & Brown 1979 (doi:10.1111/j.1460-2695.1979.tb01357.x)
  for the factor F; Borodii & Shukaev 2007 (doi:10.1016/j.ijfatigue.2006.06.014) for beta.
- Phase 2 done (same branch): `eval/np_sensitivity.py`, `examples/np_sensitivity.py`, CSV in
  `examples/data/np_sensitivity/`, figure `docs/images/np_sensitivity.png`, guide
  `docs/np-sensitivity.md`, `tests/test_np_sensitivity.py` (10 passed, includes the CSV currency
  check). 41 pairs, 27 compared on 7 datasets. Rules added while reading the data: limits paired at
  equal absolute mean stress and reference life (34Cr4 mixes 1.5e6 and 2e6 cycle sources),
  lambda within 3 %, a path with limits more than 10 % apart is skipped (30NCD16 rows 12-16 hold
  the XC18 values, issue #24). Results: QT/low-alloy steels 0.92-1.06, Al7075_T6 1.12
  (1.08-1.18), Ti6Al4V_Delahay 1.29, 982FA 1.02-1.09, S65A 0.83-0.95.
- Open for the maintainer: the 30NCD16 rows 12-16 and CX18 give different phases for the same XC18
  limits (0/45/90 vs 60/90/90 deg), issue #24.
- Phase 3 done (same branch): Kanazawa et al. 1979 rotation factor F (definition and Eq. 10,
  `tests/methods/test_kanazawa_np_factor.py`), Borodii & Shukaev 2007 Eqs. (4)-(5)
  (`tests/methods/test_borodii_shukaev.py`, Table 3 beta, 800H strict xfail), descriptors in the
  eta_NP CSV, figure `docs/images/np_sensitivity_materials.png`, guide section. Result: no
  descriptor orders the materials (Spearman 0.39 with beta, -0.32 with tau_-1/sigma_-1, n = 7).
- The NP branch was cut before d121 (branch `data/xc18-lasserre1992`): after that PR is merged,
  merge `main` here and rerun `examples/np_sensitivity.py run` (CX18 gains 0/45/90 deg pairs).
- d121 merged (PR #132) and `main` merged here; eta_NP regenerated: 40 pairs, 30 compared on 8
  datasets (30NCD16 at zero mean and CX18 now compared).
- Phase 4 done: `examples/np_errors.py`, CSV and manifest from the pipeline outputs of the d121
  snapshot (models identical to `main`), figure, guide section, `tests/test_np_errors.py`. Median
  RMS ratio strong/proportional: integral 0.93/1.32, critical plane 1.09/1.64, invariant
  1.33/1.84 (failures/limits).
- Next action: PR of `feat/itoh-np-factor`.
## XC18 / 30NCD16 data of Lasserre & Froustey 1992, decision d121 (30 November 2026)

- Branch `data/xc18-lasserre1992` from `main` (`f18f866`). Paper supplied by the maintainer.
- Overlays: CX18 Summary takes the XC18 values (Tables 2 and 4), phases 0/45 deg for the two
  230/133 MPa limits (new `set_case` by row); 30NCD16 rows 12-16 (XC18) cleared.
- Maintainer (30 Nov): CX18 enters the homepage ranking.
- Regression snapshot `main` vs branch: after masking worktree paths, commit and ids, only the
  CX18 and 30NCD16 outputs differ (the branch snapshot stopped at the 2 h limit before the last
  transfer run, which was rerun by hand with the same arguments, and before writing its manifest,
  computed with the tool's own `stable_bytes`). Ranking rebuilt from those outputs: 607 rows
  unchanged except 42 of 30NCD16, 46 CX18 rows added.
- Next action: PR, then merge `main` into `feat/itoh-np-factor` and regenerate the NP outputs.

## 34CrNiMo6_Pallares dataset, decision d120 (23 November 2026)

- Branch `data/34crnimo6-pallares`, stacked on `feat/carspa-criterion` (PR #129).
- Maintainer request: import the data of the papers of the review's former Table 2. Imported:
  Pallares-Santasmartas et al. 2018 (Metals 8:213 axial, IJF 113:54-68 torsion), 9 strengths at
  2e6 cycles, `20_34CrNiMo6_Pallares.xlsx` from `tools/build_pallares_34crnimo6.py`. Not imported:
  Karolczuk 2015 (figures only), Sahadi 2017 (normalised stresses, R = 0.05 only), Benedetti 2022
  plain GJS (defect-driven).
- Test reproduces the Crossland column of the Metals Table 5 with the registered CROSSLAND and the
  no-effect column of the IJF Table 4 (tau_m = 500 printed -28.2 vs -28.30: strict xfail).
- Homepage ranking: 25 rows added (new material), existing rows unchanged. No source code changed,
  so existing model outputs are unchanged by construction.
- Next action: full suite, PR (base `feat/carspa-criterion`).

## CARSPA re-implemented from the source (23 November 2026)

- Branch `feat/carspa-criterion` from `main` (`1440c18`).
- Sources (PDFs from the maintainer): Carpinteri & Spagnoli 2001 (criterion, Tables 1-4),
  Carpinteri et al. 1999 (Euler angles, two-stage reduction, weight functions), Carpinteri,
  Brighenti & Spagnoli 2000 (notation: direction 1 = third column of matrix (2); cases (a1)-(c2)).
- Maintainer decisions (23 Nov): mirror the fixed frame so that direction 1 at the instant of
  largest weight is in the first octant, mirror the normal back (the published 2nd reduction is a
  reflection and made tau -> -tau change I from +3.1 % to -1.7 %); `m_sigma` optional, fallback
  -1/b_fat, MissingParamsError only when the weighted principal frames differ.
- Own choices, documented: w = cos(delta) 1^ + sin(delta) 3^ (fixed by Tables 2-4); 720 instants;
  right-limit directions at equal principal stresses; peak-instant directions below the c sigma_af
  window; MaterialScopeError outside 1/sqrt(3) <= tau_af/sigma_af <= 1 (GJS600, Al7075-T651 Wang,
  AISI316L skipped); LoadingScopeError for N_m < -N_a.
- Tables 2-4: I from the printed eta_cal 30/30; eta_cal within 1.5 deg and end-to-end I 27/30.
  Hard 10, mild 8, cast 6 (beta = 90, tau_a/sigma_a = 0.2) print eta_cal = 0 against 2.3-3.5 deg:
  strict xfails, unexplained (no time step, threshold or exponent gives these zeros and the 12 deg of
  hard 11).
- Files: `models/cp_methods/car_spa.py` (rewritten, case-level), registry, references (removed from
  DISABLED_METHODS), taxonomy, notation, catalogue I_CARSPA/R01 and generated docs, guide, LaTeX
  sheet and bib, audit row, bibliography, CHANGELOG, roadmap text, `tests/methods/test_carspa.py`,
  `tests/data/papers/carpinteri2001_tables2_4.csv`, model count 55.
- Regression snapshot `main` (`1440c18`) vs branch: no existing output changed; only CARSPA files and
  the per-material comparison plots/tables that include it differ. CARSPA runs on Reis, FABEST,
  FABEST_bar, Santus, Berto; MaterialScopeError on Al7075_T651_Wang and AISI316L; MissingParamsError
  (m_sigma) on Al7075_T6; Meneghetti "master curve not identifiable" in the script stage for every model.
- Ranking: only CARSPA rows added (FABEST RMS 0.078, Reis 0.156, Santus 0.142, Berto 0.137,
  FABEST_bar 0.594: series bias +0.37/+0.72/-0.32/-0.79 from N_max = N_m + N_a, as NINIC). Batch
  comparison regenerated; README medians -8 % (Reis -> Santus) and +11 % (Reis -> FABEST).
- Marques et al. (2020), doi:10.1111/ffe.13273 (spectral CSV): states the clockwise rotation about 2^,
  which is the sense fixed by Tables 2-4; cited. It announces no correction; the maintainer is asking
  the authors which error they meant.
- Full suite: 3637 passed, 131 xfailed.
- Next action: PR review; revisit if the authors' correction concerns the 2001 formulation.

## Method taxonomy, issue #61 (23 November 2026)

- Branch `feat/method-taxonomy` from `main` (`fcdc683`, includes PR #124).
- Maintainer decisions (23 Nov): article rule with 5 approach classes; mesoscopic as a tag;
  explicit NP sensitivity as an attribute; hybrids by their final reduction; additive now.
- Catalogue fields added to all 164 records, validated in `tools/generate_method_docs.py`;
  runtime table `models/taxonomy.py` (54 registered models), test `tests/test_taxonomy.py` keeps
  it equal to the catalogue; generated `docs/METHOD_TAXONOMY.md`; ranking and complexity table
  grouped by approach.
- Remaining for #61: `Method_approach`/`Method_quantity` CSV columns appended (needs the
  regression snapshot), homepage colours by approach without the DANGVAN override, retire the
  free-text `secondary_classifications`.
- Full suite: 3525 passed. Model outputs untouched (no model code changed).
- Next action: PR, then the CSV columns and homepage colours.

## BOLCHOUN, roadmap N53 (22 November 2026)

- Branch `feat/bolchoun-criterion` from `main` (`f3f23d5`).
- Maintainer decisions (22 Nov): out-of-phase curve fitted on the dataset's most populated fully
  reversed out-of-phase path (its tests are design points); axial and torsion curves = Basquin
  without knee, Eq. (11) at N_k = 1e6; minus-sign variant of Eq. (15) when out of phase is less
  damaging; mean stresses out of scope.
- Implemented `models/integral_methods/bolchoun.py`, `eval/material_fits.out_of_phase_fill`
  (mean tau_a/sigma_a and phase of the group, not the rounded key), constants fill in
  `cli/calibrate.py`, suppliable keys in `cli/pipeline.py`, registry, references, notation rows,
  guide, LaTeX sheet, audit row, catalogue N53, load-histories row, CHANGELOG.
- Results: runs on 42CrMo4_Reis and 42CrMo4_FABEST only. On the calibration path the model
  returns the out-of-phase curve exactly (1e-10). Reis: one out-of-phase design test gets an
  infinite life, because the minus variant cancels (out-of-phase life about 50 times the
  in-phase one at 465 MPa) and its tau_a/sigma_a differs slightly from the group mean. Reported to
  the maintainer as an open point.
- Regression snapshot `main` (`f3f23d5`) vs branch (`11b0129`): no existing output changed. Only
  the new `BOLCHOUN*` CSVs (Reis, FABEST) differ, together with the appended out-of-phase keys in
  `<MAT>_calibration.json` and the volatile fields (paths, timestamps, ids, timings).
  Al7075_T6 has an identifiable out-of-phase curve, but BOLCHOUN is skipped there as
  `LoadingScopeError`, because the workbook contains tests with a mean stress. The script stage
  exits 1 for BOLCHOUN without the calibrated out-of-phase constants, as FS/FIN do.
- Full suite: 3514 passed; the 2 failures were the homepage ranking and the batch-comparison data,
  regenerated with the commands in their docstrings. Ranking: only the two BOLCHOUN rows are added
  (FABEST RMS 0.033 over 18 tests, Reis 0.044 over 8 tests). Batch comparison: the per-cell bias,
  SD and RMS of the existing models are unchanged. The bootstrap bounds and the two-way residuals
  move, because they pool all the models. The README median Reis -> FABEST is now +12 % (was +13 %).
- Next action: open the PR.

## Issue #38 completion: Palmgren and Bastenaire master-curve models (18 November 2026)

- Branch `feat/sn-palmgren-bastenaire` from `main` (`b3c2da3`, includes PR #122).
- Implemented Decision d117:
  - Added Palmgren ($\mathrm{DP} = a(N + B)^b + \mathrm{DP}_\infty$, $p = 4$) and Bastenaire ($N = \frac{A}{\mathrm{DP} - \mathrm{DP}_\infty}\exp[-\alpha(\mathrm{DP} - \mathrm{DP}_\infty)]$, $p = 3$) master-curve models to `multifat.eval.sn_curves`.
  - Implemented closed-form evaluation of Bastenaire damage parameter $\mathrm{DP}(N)$ using the principal branch of the Lambert $W$ function: $\mathrm{DP}(N) = \mathrm{DP}_\infty + \frac{1}{\alpha} W_0\left(\frac{\alpha A}{N}\right)$, achieving machine-precision round-trip inversion ($< 10^{-15}$).
  - Supported both bounded nonlinear least squares and Tobit-type censored log-likelihood MLE with design run-outs across all four nonlinear models (`kohout_vechet`, `stromeyer`, `palmgren`, `bastenaire`), maintaining the physical bound $\mathrm{DP}_\infty \le \min(\mathrm{DP}_{\text{failures}}) - 10^{-6}$.
  - Enforced strict identifiability guards: Palmgren requires $\ge 2p = 8$ tests and low-cycle data to identify the offset $B$; on datasets without low-cycle observations (e.g. AISI 316L HCF data) the fit is rejected with singular covariance or parameter on bound, never silently falling back to Basquin.
  - Added comprehensive unit tests in `tests/test_sn_curves.py` (all 13 tests passing).
- Checks: `ruff`, `black`, `tools/generate_method_docs.py --check`, `tools/generate_workbook_docs.py --check`, `tools/check_docs.py`, `pytest tests/test_sn_curves.py tests/test_notation.py -q`.
- Next action: PR closing Issue #38.


## Issue #57: Relative RMS load error ranking, complexity axis and family-wise selection rule (18 November 2026)

- Branch `feat/ranking-kpi-complexity` from `main` (`003b94d`, includes PR #121).
- Implemented Decision d116:
  - Added `multifat.models.complexity`: standard characterization classes (`CHARACTERIZATION_CLASSES`), `ModelComplexity(p_in, p_fit, input_classes, fitted_constants)`, `get_model_complexity()`.
  - Added formal `fitted_constants` and `input_classes` declarations to registered models (`FS`, `FIN`, `LI`, `MGSE_ZHU`, `MSWT`, `PDS_FS`, `MOREL`, `TVEIT2025`, `MDC`, `MMCCM`, `LIUMAHADEVAN`) and forwarded through `CPModelAdapter`.
  - Added `r.complexity_table()` and `r.model_complexity()` to `multifat.models.registry`.
  - Implemented the ranking calculation engine in `multifat.report.ranking`:
    - Per-cell metrics $R_{mk}, z_{mk}, \bar e_L, s_{e_L}, w10, w20, \mathrm{noncons}, R^{\mathrm{design}}_{mk}$;
    - Aggregated accuracy KPI $Z_m$, coverage $K_m / K_{\mathrm{total}}$, generalisation gap $\Delta_m$;
    - Test-level bootstrap standard error $\mathrm{SE}(Z_m)$ (deterministic with seed);
    - Equivalence class detection across shared materials (e.g. GSE ≡ MGSE_YU);
    - Family-wise 1-SE selection rule (candidates within $Z_{\mathrm{best}} + \mathrm{SE}_{\mathrm{best}}$, simplest model picked by lowest $(p_{\mathrm{in}}, p_{\mathrm{fit}}, Z_m)$);
    - Leave-one-material-out pick stability evaluation.
  - Added CLI tool `multifat-rank` in `src/multifat/cli/rank.py` (registered in `pyproject.toml`) and `--rank` flag in `multifat.cli.compare`.
  - Added documentation in `docs/comparison-capabilities.md`.
  - Added comprehensive test suite in `tests/test_ranking.py` (all 6 tests passing).
- Checks: `ruff`, `black`, `tools/generate_method_docs.py --check`, `tools/generate_workbook_docs.py --check`, `tools/check_docs.py` (2027 links OK), `pytest tests/test_ranking.py tests/test_notation.py -q` (702 passed).
- Next action: PR addressing Issue #57.

## Issue #38 follow-up: DP_inf refactor and censored S–N fitting with run-outs (18 November 2026)

- Branch `feat/sn-censored-runouts` from `main` (`35401a8`, includes PR #120).
- Implemented Decision d115:
  - Refactored master-curve fatigue limit parameter from `sigma_inf` to `DP_inf` (with `sigma_inf` kept as a backward-compatible alias in `params` and `param_se`). Recorded in `docs/notation.md` and `docs/method-audit.md`.
  - Added extraction of design run-outs from `data[material]["runouts"]` in `extract_uniaxial_tension()` and `extract_pure_torsion()`, stored in `out[material]["runouts"]`.
  - Added `source_key` parameter (defaulting to `"cases"`) in `extract_tensor()`.
  - In `collect_uniaxial_series_and_fit()`, evaluate both failure cases and design run-out cases, passing `N_runout` and `DP_runout` to `fit_sn_curve()`.
  - Implemented Tobit-type censored log-likelihood optimization via `scipy.optimize.minimize` (L-BFGS-B with `log_ndtr`) in `_fit_nonlinear()` when design run-outs are present.
  - Enforced the physical upper bound `DP_inf < min(DP_failures)` in `sn_curves.py`.
  - Verified on AISI316L: all 11 design failures receive finite life predictions, `DP_inf = 271.57 MPa < 271.60 MPa`, eliminating the selection bias artifact where lower-stress failures were predicted as infinite lives.
  - Added unit tests in `tests/test_sn_curves.py` (all 9 tests passing).
- Checks: `ruff`, `black`, `tools/generate_method_docs.py --check`, `tools/generate_workbook_docs.py --check`, `tools/check_docs.py`, `tools/check_scientific_reviews.py`, `pytest tests/methods -q` (1564 passed), `pytest tests/test_notation.py tests/test_sn_curves.py -q`.
- Next action: PR addressing Issue #38 remaining deliverables.

## Issue #102: AISI316L tensile fatigue limit adjustment (18 November 2026)

- Branch `data/aisi316l-fatigue-limit` from `main` (`e6fa3f7`, includes PR #101).
- Implemented Decision d114:
  - Adjusted Janssens row tensile fatigue limit $\sigma_{-1}$ in `8_AISI316L.xlsx` via `set_summary` in `8_AISI316L.overlay.json` (from $278.5$ to $271.6\text{ MPa}$, staircase load level $235 \times 1.1558$, consistent with PSI Tveit calibration).
  - Updated `expected_fingerprint` in `8_AISI316L.overlay.json` and `dataset_fingerprint` in `Experimental_Data/MANIFEST.json` to `5e2e99b9e3456f7d96a5dde8e66e4213e241cf88592a068d679506490824445d`.
  - Bumped `IMPLEMENTATION_REVISION` to `2026-11-18` in `src/multifat/models/references.py`.
  - Updated tests in `tests/test_dataset_import.py` (asserting $271.6\text{ MPa}$) and `tests/test_material_scope.py` (RFB reason expecting ratio $0.530$).
  - Regenerated AISI316L rows in `examples/data/load_error_ranking.csv` and refreshed `load_error_ranking.manifest.json` and batch comparison manifests (`2026-11-18`). 21 models that depend on $\sigma_{-1}$ moved (improved RMS load error on AISI316L); 23 models without $\sigma_{-1}$ dependence and all other materials remain identical.
- Checks: `ruff`, `black`, `tools/generate_method_docs.py --check`, `tools/generate_workbook_docs.py --check`, `tools/check_docs.py` (2026 links OK), `tools/check_scientific_reviews.py`, `examples/build_load_error_ranking.py --check`, `examples/batch_comparison.py check`, `pytest tests/methods -q` (1564 passed), `pytest tests/test_notation.py tests/test_dataset_classification.py -q` (683 passed).
- Next action: PR closing #102.

## PR #101: Unresolved decay warning at block limit (18 November 2026)

- Merged in PR #101 into `main`: asserted `pytest.warns` on case-level evaluation when `max_blocks_TVEIT` is reached in `tests/test_tveit2025_end_rule.py`.

## Issue #81: Extension points, registry accessors and FatPy mapping (17 November 2026)

- Branch `refactor/issue-81-extension-points` from `main` (commit `4d46d39`).
- Replaced private cross-package imports with public registry APIs: `available_cp_methods()`,
  `available_direct_models()`, `base_models()`, `model_names()`, and `PROBE_PARAMS`.
- Replaced model-name branches in `src/multifat/cli/run.py`:
  - `ComparisonCapabilities.load_error: bool = True` added; TVEIT2025 overridden to `False` in
    `models/comparison.py` without touching `tveit2025.py`.
  - Added `effective_strengths()` method to `BohmePapuga` (inherited by `CAIM`) replacing
    `_strengths` imports and name branching.
- Replaced 11-field job tuple in `src/multifat/cli/pipeline.py` with frozen `Job` dataclass.
- Added frozen `RowGroup` dataclass in `src/multifat/report/export_csv.py` with backward compatibility.
- Added FatPy correspondence table `src/multifat/data/fatpy_keys.json` and `src/multifat/data/fatpy.py`
  (`to_fatpy`, `from_fatpy`, `load_fatpy_mapping`), with unit conversion for Young's modulus $E$
  (GPa <-> MPa).
- Excluded ambiguous `Sig0`/`Tau0` per maintainer guidance.
- Guard tests in `tests/test_fatpy.py`: round-trip conversions, markdown table drift check against
  `docs/notation.md`, no private cross-package imports in `cli/`, `tools/`, or `examples/`, and no
  model-name branching in `cli/run.py`.
- Checks: `ruff`, `black`, `tools/generate_method_docs.py --check`, `tools/generate_workbook_docs.py --check`,
  `tools/check_docs.py`, `tools/check_scientific_reviews.py`, `pytest tests/methods -q` (1563 passed),
  `pytest tests/test_fatpy.py tests/test_notation.py -q` (684 passed).
- Merged in #117 (closing #81).

## Issue #13, new methods from the supplied papers (16 November 2026)

- Merged: KHALIJ, KAKUNO, MATSUBARA, PDS_SWT/PDS_FS (#103-#106). Open: #107 (homepage
  cross-batch figure), #108 (LaTeX method sheets, `docs/method-sheets/`; 46 models pending).
- Second batch of papers: Zenner, Simbuerger & Liu 2000 (SIH, N15), Bolchoun, Baumgartner &
  Kaufmann 2017 (N53), Wang, Shang, Sun & Chen 2018 (N17). Maintainer decisions (16 Nov):
  - WANG2018: tension-torsion only; life on the torsion S-N curve; add Tables 3-5 (7075-T651,
    52 tests) as a new workbook in a separate data PR.
  - SIH: shear amplitude = the method's original rule, otherwise longest chord (MCC for one
    harmonic); Sig0 required for mean stresses, Tau0 from Eq. (7).
  - A user option must select the shear amplitude (longest chord, MCC, MCE) for every method that
    uses one (generalise `--shear-amplitude-algorithm`, now FIN only).
  - Bolchoun deferred: Eq. (15) is garbled in the accepted manuscript, and the method needs an
    out-of-phase S-N curve as input.
- Branch `feat/wang2018-criterion` (stacked on `docs/method-sheets`): WANG2018 implemented, guide,
  sheet, catalogue, audit, ranking regenerated (6 life + 6 limit datasets).
- WANG2018: PR #109 (stacked on #108).
- Branch `feat/sih-criterion` (stacked on #109): SIH implemented with the longest chord. Evidence:
  Section 3 phase independence holds only with rss; the maintainer confirmed the longest
  chord (16 Nov). Runs on 5 datasets; others lack Sig0 or are outside 0.577-0.866.
- SIH: PR #110 (stacked on #109); longest chord confirmed by the maintainer (16 Nov).
- Branch `feat/shear-amplitude-option` (stacked on #110): `--shear-amplitude-algorithm` of
  multifat-run / multifat-calibrate for every model exposing `np_shear_rule` (all CP methods, SIH);
  pipeline guard generalised; pipeline itself still method_default.
- #107-#111 merged (16 Nov). Branch `data/al7075-t651-wang`: workbook 18_Al7075_T651_Wang,
  45 models run, ranking regenerated.
- #112 merged. Branch `docs/method-sheets-backfill`: 46 sheets written (four parallel groups),
  bibliography merged, PENDING emptied. Inconsistencies found between guides, docstrings, audit
  and code are listed in the PR for the maintainer.
- #113 merged (all 53 models have a sheet). Maintainer decisions (17 Nov): MATAKE and MCD to
  the circumscribed circle (others stay RSS, documented exception); EK range enforced; docs-only
  cleanup PR.
- Branch `fix/matake-mcd-longest-chord`: done (pipeline before/after on all workbooks, ranking and
  batch comparison regenerated, revision 2026-11-17; merged in #115).
- Branch `fix/ek-mean-stress-scope`: done (enforced -1.06 to 4.4 mean-stress ratio as LoadingScopeError;
  0 outputs differ across workbooks; merged in #116).
- Branch `docs/consistency-cleanup`: done (guides, docstrings, and bibliography references aligned;
  merged in #118).

## Issue #18, Observation type (decision d113, 12 November 2026)

- Branch `data/observation-type`: Dataset column `Observation type`, added to all 17 workbooks
  (XML-only edit, `tools/add_observation_type.py`; FABEST/Delahay rebuilt); importer, classification
  and pipeline read it; mixed life workbooks also get the fatigue index of declared limits.
  Overlays re-pinned, MANIFEST and PROVENANCE updated; #71 closed (decision A).
- Evidence: fingerprints with run-outs, workflows, roles, reasons and diagnostics identical to main
  on all 17 workbooks; LibreOffice and openpyxl open the edited files; other ZIP members unchanged.
- Next action: PR closing #18 (role-aware statistics move to #14, maintainer decision 4).

## Issue #78, load-error evaluations (12 November 2026)

- Branch `fix/load-error-evaluations`: cached scaled evaluations in `run.load_errors`; the load
  factor rejects only a sign change against +inf (scope edge), keeps finite jumps; NaN native life
  fails the search. `IMPLEMENTATION_REVISION` 2026-11-12.
- Evidence: run CSVs of every model and life workbook against main differ only in
  ZHANGYAO_Ti6Al4V_Berto (9 scope-edge values -> NaN); fatigue-index CSVs 0 of 311 differ.
  A first, stricter check (|DP(s*) - target| <= 1e-6 target) also dropped 3 finite plane-switch
  crossings (NINIC 25CrMo4, MMP 34Cr4) and was replaced.
- Open PRs: #97 (#73 snapshot pipeline stage), #98 (#77 design-test selector), this one.
- Next action: CI and maintainer merge decisions.

## Batch names, decision d112 (12 November 2026)

- Branch `data/batch-names`: `42CrMo4_QT` -> `42CrMo4_Santus` (file, `Calibrations/42CrMo4_Santus/`,
  upstream record material_id), `Ti6Al4V` -> `Ti6Al4V_Meneghetti` (TVEIT constants moved to
  `Calibrations/Ti6Al4V_Meneghetti/`, workbook path only). Historical records keep the old names.
- Evidence: homepage ranking identical to main after name substitution (488 rows, all statistics
  equal); batch comparison point statistics identical, bootstrap bounds move <= 0.05 (seed drawn in
  name order). Ranking figure drops materials with < 2 scored methods.
- Stacked: `docs/readme-visual-system` (README visual system) on top of this branch.
- Next action: CI on both PRs; maintainer merge decisions (this one first).

## Al7075_T6 Summary review, decision d111 (11 November 2026)

- Branch `data/al7075-summary`. The curator's archive held no Al7075 tests: its "original" workbook
  pairs the Al7075 Summary with the 60 Ti6Al4V rows of `1_Ti6Al4V`, and the template holds an older
  Ti6Al4V subset. The repository Al7075 data (87 failures, 14 run-outs) match Pedranz Appendix B.
- Overlay `Al7075_T6.overlay.json` (limits 143.8 / 100.9 MPa at 5e6; eps'_f, c measured; name
  Al 7075-T6). Snapshot on Al7075_T6 vs main: limit-based methods move, others unchanged; MDC,
  MMCCM, LIUMAHADEVAN checked through the pipeline. Ranking CSV regenerated (Al7075 rows only).
- Next action: CI; then batch renaming and README visual pass (separate PRs).

## Fatigue-limit datasets in the load-error ranking, decision d110 (11 November 2026)

- Branch `analysis/limit-ranking` from main `07bd8b1` + #90. `build_load_error_ranking.py` reads
  `FatigueLimit/*_FI.csv` (Error_load = ln(1 + FI_load); pure R = -1 axial references left out;
  CX18 and GGG60 left out until #24); figure in two column blocks with separate mean ranks;
  `dataset_fingerprint(block, runouts=True)` opt-in for the limit datasets of the manifest.
- Life rows of `load_error_ranking.csv` identical to main (254 rows, checked frame-equal); batch
  comparison (#71) unchanged by decision.
- Next action: CI on the PR; maintainer merge decision.

## Ti6Al4V Meneghetti-only Summary, decision d108 (11 November 2026)

- Branch `data/ti6al4v-meneghetti-summary` (from main `297068b`). Overlay
  `src/multifat/imp/overlay_files/1_Ti6Al4V.overlay.json` drops the Delahay 2006 Summary row and sets
  Average to the Meneghetti 2018 values (Su 980, Sy 915, Sigm1 500, Taum1 422.5 MPa), SD to 0.
  `Experimental_Data/MANIFEST.json` fingerprint updated.
- Regression snapshot main vs branch: only Ti6Al4V outputs differ. MOREL_Ti6Al4V finite (RMS e_L
  0.186, 4 tests); FS calibration STD 1.759 -> 1.259; other methods still skipped (#74).
- Regenerated: batch comparison (Ti6Al4V family, `check` current), load-error ranking CSV, manifest
  and figure. `plot_load_error_ranking` leaves out of the ranks a material with < 2 scored methods.
- Checks: black, ruff, doc generators, check_docs, scientific reviews; full pytest 3091 passed.
- d109 (same PR): `drop_case` overlay operation; the 4 Delahay rows leave `1_Ti6Al4V` (Table 2 of
  Delahay & Palin-Luc 2006: mislabelled endurance limits of another batch). Snapshot on 1_Ti6Al4V:
  failures and calibration unchanged; only MOREL run-out rows and their plots differ. Batch
  comparison regenerated (GOLOS now in the Berto -> Ti6Al4V transfer).
- PR #88 merged. Branch `data/ti6al4v-delahay`: `17_Ti6Al4V_Delahay.xlsx` built by
  `tools/build_delahay_ti6al4v.py` from `Experimental_Data/sources/Delahay2006/ti6al4v_tables.csv`
  (Sigm1 = plane bending 652, Taum1 = 411 MPa; tension 583 and rotating bending 602 as information).
  Full regression snapshot (merged #88 head vs branch): 0 of 2711 outputs differ; calibrate.log only
  adds the new dataset. 40 methods run, 6 skipped; Crossland 0 deg FI_load -0.065 checked by hand.
- PR #89 merged: `compare` no longer crashes on fatigue-limit-only runs (checked on this dataset).
- Next action: CI on the Delahay PR; maintainer merge decision.

## Issue #69 completion: Replace `np.frompyfunc` in `pypow2` (11 November 2026)

- Root cause / scope: replaced `np.frompyfunc(lambda x: x**2, 1, 1)` in
  `src/multifat/models/utils/batch.py` (`pypow2`) with a comprehension over
  `np.asarray(x, dtype=float).ravel().tolist()` reshaped to `arr.shape`. Preserves bitwise
  parity with CPython `float ** 2` (including `OverflowError` on overflow and `(-0.0) ** 2` sign)
  while avoiding `np.frompyfunc` object-dtype ufunc state linked to intermittent
  `python312.dll` (`0xc0000409`) crashes on Windows Python 3.12 + `numpy==2.5.4`
  (30/30 pipeline stress runs passed after patching vs. 1/12 and 1/24 failures on `main`).
- Modified files: `src/multifat/models/utils/batch.py`, `tests/test_batched_planes.py`,
  `CHANGELOG.md`, `docs/audit-checkpoint.md`.
- Verification (`fix/issue-69-pypow2` off `main` `330782e`):
  - `black --check .` (`266` files unchanged), `ruff check .`,
    `tools/generate_workbook_docs.py --check`, `tools/generate_method_docs.py --check`,
    `tools/check_docs.py` (`1932` local links, `23` tool commands OK), and
    `tools/check_scientific_reviews.py` passed.
  - Full `pytest` on `WorkstationUniPi` (`Python 3.11.15`, `numpy==2.4.6`, `--extra fe` with
    `h5py==3.16.0`): `3178 passed, 25 skipped, 125 xfailed, 61 subtests passed` in `373.98s`.
  - Full `pytest` on `WorkstationUniTN` (`Python 3.12.12`, `numpy==2.5.4`, without `h5py`):
    `3039 passed, 67 skipped, 125 xfailed, 61 subtests passed` in `406.44s`.
  - `tools/regression_snapshot.py` (`--jobs 12`) comparing `main` (`330782e`) vs
    `fix/issue-69-pypow2` on `WorkstationUniPi`: `outputs: 2760 files, 0 differ`;
    `logs: 646 files, 0 differ`.
  - After merging `origin/main` (`3162fd9`, adding PRs `#72`, `#83`, `#84`): `black --check .`
    (`273` files unchanged), `ruff check .`, `tools/check_docs.py` (`1955` local links OK),
    docs/review generators, and full `pytest` (`--extra fe`, `WorkstationUniPi`) passed:
    `3220 passed, 25 skipped, 125 xfailed, 61 subtests passed` in `378.04s`.
- Remaining / next action: wait for GitHub CI on PR `#87` and merge `fix/issue-69-pypow2` to `main`.

## Cross-batch comparison, issue #71 (10 November 2026)

Branch `analysis/batch-comparison` from `main` at `c09dc4c`. Maintainer decisions on #71:
Santus 2018 and Benedetti 2022 are one batch (d101); cross-batch transfer wanted (d102); Reis
fatigue limits as for FABEST (d100); a standalone example pipeline for the article, regenerated
whenever a method or the data change.

- **Reis limits (d100):** overlay `14_42CrMo4_Reis.overlay.json` adds a Summary source row with
  Sigm1 = 452, Taum1 = 372 MPa (Anes IJF 62 Table 5 at 1e6). Test in `tests/test_dataset_overlays.py`.
- **Transfer (d102):** `evaluate_model(..., design_data=)`, `run.load_transfer`,
  `run_workbook(..., design_workbook=)`, `multifat-pipeline --design-material`. Tests:
  `tests/test_transfer.py` (design rows and master curve identical to the design batch's own run).
- **Standalone pipeline:** `examples/batch_comparison.py` (run / analyse / all / check), families in
  `examples/data/material_families.json`, results in `examples/data/batch_comparison/42CrMo4/`,
  figures `docs/images/batch_comparison_42CrMo4_{bias,transfer}.png`, guide
  `docs/batch-comparison.md`. `tests/test_batch_comparison.py` checks the statistics on synthetic
  data and fails when the committed results are stale (models, revision, dataset fingerprints).
- **Regression snapshot** (`main` c09dc4c against the branch, calibration included): outside
  42CrMo4_Reis no run output differs. On Reis 27 outputs are new (methods that needed the limits)
  and 28 differ only in the `Dataset_fingerprint` column (the fingerprint hashes the Summary);
  the aggregated Comparison files change accordingly.
- **Homepage:** `load_error_ranking.csv` Reis rows rebuilt from the full own-batch run (QT and
  FABEST rows reproduced exactly; 19 -> 43 Reis methods); `load_error_ranking.png` redrawn.

Follow-up (maintainer answers on #71): PR opened; SSF published constants accepted in a transfer
from 42CrMo4_Reis only (d103); batches are author groups, Santus + Benedetti one (d101 revised);
Ti6Al4V family added. `eval/load_error.py` secant bounded (|ln s| <= 10, bisection fall-back):
snapshot of the branch before and after, 0 of 2991 outputs differ. Results regenerated for both
families.

Statistical redesign (same day, decision d104 proposed): `examples/batch_reference.py` (method-free
strengths, relative strengths, FABEST yardstick), joint-bootstrap offsets, censored run-out check,
transfer prediction and load factor in `examples/batch_comparison.py`, figures in
`examples/batch_plots.py`; Kruskal-Wallis/BH removed. No pipeline or model code changed, so no
regression snapshot was needed; results regenerated from the runs of the previous step (same
commit of `src/`). Tests: `tests/test_batch_comparison.py` (11). Findings: batches differ mainly
in axial strength; the transfer shift is method-free (observed = predicted to 0.001); Santus and
Benedetti axial series differ by 10 %; Meneghetti tau/sigma is about 1 (data question, #24).

Maintainer answers (11 November): FABEST is one material batch (d105); d104 active; Santus and
Benedetti decided on the data (one batch, two series); master curves that cannot be identified
are skipped and the scatter uses n - 2 (#74, branch `fix/master-curve-identifiability`, stacked on
this one); the any-R calibration fallback is accepted but flagged and documented (#77, branch
`fix/calibration-r-fallback-flag`). Papers requested: Meneghetti 2018, Benedetti 2022 (ref. [17]).

Remaining: maintainer review of the PR; #24 decision on the `1_Ti6Al4V` Summary, which averages
Meneghetti and Delahay properties although every failure is Meneghetti's (limit-based methods: RMS
0.29 with it, 0.04 with Berto's limits).

## Issue #32 completion: All method guides and module docstrings (11 November 2026)

Completed all remaining deliverables for Issue #32 on branch `docs/issue-32-method-guides`
(branched off `main` at `c016c77`):

- **All 16 remaining registered method guides added under `docs/method-guides/`:**
  - Batch 1 (`bff58ab`): `LI`, `LIU2021`, `MGSE_YU`, `MGSE_ZHU`, `MSWT`.
  - Batch 2 (`9e53aff`): `MDC`, `MMCCM`, `SWTD`, `OTT`, `EK`.
  - Batch 3 (`b33aa44`): `RFB`, `VHN`, `PBP`, `COIN`, `MMMH`, `TVEIT2025`.
  - Every one of the 46 registered criteria in `src/multifat/models/registry.py` now has a
    9-section guide matching `docs/method-guides/TEMPLATE.md`, indexed in
    `docs/method-guides/README.md`, with runnable Python examples and CLI invocations.
- **All 19 remaining method module docstrings completed:** Added line-1 module docstrings
  containing literal equation blocks and `Repository choices:` sections across all remaining
  pending files (`cp_methods/mgse_zhu`, `cp_methods/mswt`, `cp_methods/mdc`,
  `cp_methods/mmccm`, `energy_based_methods/swtd`, `invariant_methods/ottosen`,
  `energy_based_methods/ellyin_kujawski`, `integral_methods/robert_fogue_bahuaud`,
  `invariant_methods/vu_halm_nadot`, `invariant_methods/pbp`, `invariant_methods/coin_liwi`,
  `invariant_methods/mmmh`, `cp_methods/car_spa`,
  `invariant_methods/papadopoulos_panoskaltsis`, `integral_methods/doudard`,
  `integral_methods/flaceliere_morel`, `energy_based_methods/banvillet`,
  `energy_based_methods/sed_berto_lazzarin`, `energy_based_methods/zhu_edp`), emptying
  `PENDING_DOCSTRINGS` (`set()`) in `tests/test_method_guides.py`.
- **Guide ratchet and documentation updates:** Tightened `test_guides_exist` in
  `tests/test_method_guides.py` to assert `REGISTERED <= {p.stem for p in _guides()}`. Updated
  `docs/method-guides/README.md`, `README.md`, `docs/user-guide.md`, `CHANGELOG.md`, and
  `docs/audit-checkpoint.md`.
- **Checks (`WorkstationUniTN` `DESKTOP-8EMS1B6`, `MPLBACKEND=Agg`, isolated bundle clone, `uv sync --offline` without optional `fe`/`ansys` extras):**
  - `uv run pytest tests/methods -q`: `1454 passed, 2 skipped, 120 xfailed, 2 warnings in 65.47s`
  - `uv run pytest --ignore=tests/methods -q`: `1583 passed, 65 skipped, 5 xfailed, 5 warnings, 61 subtests passed in 361.48s` (43 skips from omitted `h5py`, 2 from omitted/opt-in `ansys`, 20 helper modules without module docstrings in `tests/test_notation.py`)
  - Local post-edit gates verified in final commit pass (`black`, `ruff`, generators, `check_docs.py`, `check_scientific_reviews.py`, `tests/test_method_guides.py`, `tests/test_notation.py`).
- **Remaining / next action.** Push `docs/issue-32-method-guides` to `origin`, open a PR referencing `Closes #32`, and close Issue #32 upon authorization/merge.

## PR #82 extension: Issues #76 and #80 (11 November 2026)

Issues #76 and #80 added to branch `fix/docs-and-workbook-integrity` (PR #82, after merging
`origin/main` at `c09dc4c` with PR #70):

- **Issue #76 (`IMPLEMENTATION_REVISION` bump and archival policy).** Bumped
  `IMPLEMENTATION_REVISION` in `src/multifat/models/references.py` from `"2026-10-07-audit1"` to
  `"2026-11-11"`. Documented the bump rule in `CONTRIBUTING.md`, `docs/method-audit.md` and
  `.github/pull_request_template.md`. Kept `check_record_compatibility` rejecting prior-revision
  pipeline sidecars (`"params"` in record) and updated `load_constants` in
  `src/multifat/cli/pipeline.py` to append a provenance warning when an upstream `Calibrations/`
  record carries a mismatched `implementation_revision`. Verified rejection and flagging in
  `tests/test_calibration_history.py`, `tests/test_pipeline.py` and
  `tests/test_calibration_records.py`. Follow-up after PR #72 merges: `examples/batch_comparison.py`
  exists on `origin/analysis/batch-comparison` (#72), not on this branch.
- **Issue #80 (homepage data manifests, staleness checks and overlay error tests).** Added
  `examples/homepage_data.py` to write and check `.manifest.json` provenance sidecars alongside
  `examples/data/load_error_ranking.csv` and `examples/data/42CrMo4_QT_predictions.csv` (recording
  canonical LF CSV SHA-256, `IMPLEMENTATION_REVISION`, enabled registered models and post-overlay
  `dataset_fingerprint`s). Updated `examples/build_load_error_ranking.py` and
  `examples/build_predictions_csv.py` with `--check` and `lineterminator="\n"`. Ran
  `uv run multifat-pipeline` across all 7 ranking materials on `WorkstationUniTN` (`--models all
  --no-compare --jobs 4`): `load_error_ranking.csv` reproduced all 263 rows with 0 numeric
  differences and `42CrMo4_QT_predictions.csv` reproduced all 2,072 rows across 37 valid methods
  within `5.7e-8` relative difference on `Nf_expected`, so both CSVs were kept unmodified in Git
  and paired with new `.manifest.json` files. Added `test_committed_homepage_data_is_current` and
  `test_homepage_manifest_detects_staleness` in `tests/test_gallery_figures.py`, plus invalid
  operation, schema-version and duplicate `base_sha256` tests in `tests/test_dataset_overlays.py`.
  Follow-up after PR #72 merges: `test_transfer_native_life_model` belongs in `tests/test_transfer.py`
  on PR #72 (`load_transfer` does not exist on this branch).
- **Modified / new files.** `.github/pull_request_template.md`, `CHANGELOG.md`, `CONTRIBUTING.md`,
  `docs/audit-checkpoint.md`, `docs/method-audit.md`, `examples/build_load_error_ranking.py`,
  `examples/build_predictions_csv.py`, `examples/homepage_data.py`,
  `examples/data/42CrMo4_QT_predictions.manifest.json`,
  `examples/data/load_error_ranking.manifest.json`, `src/multifat/cli/pipeline.py`,
  `src/multifat/models/references.py`, `tests/test_calibration_history.py`,
  `tests/test_calibration_records.py`, `tests/test_dataset_overlays.py`,
  `tests/test_gallery_figures.py`, `tests/test_pipeline.py`.
- **Checks (`WorkstationUniTN`, `MPLBACKEND=Agg`, private `--basetemp`).**
  - `uv run ruff check .`: passed
  - `uv run black --check .`: `266 files would be left unchanged.`
  - `uv run python tools/generate_method_docs.py --check`: `162 records; 118 counted method/scoped candidates; 51/51 review entries; registry, paths, DOI evidence and generated files OK`
  - `uv run python tools/generate_workbook_docs.py --check`: `docs/workbook-format.md OK`
  - `uv run python tools/check_docs.py`: `1834 local documentation links and 23 tool commands OK (external links and frozen provenance excluded)`
  - `uv run python tools/check_scientific_reviews.py`: `1 scientific review dossier(s); required files and benchmark JSON OK`
  - `uv run python examples/build_load_error_ranking.py --check`: `load_error_ranking.csv is current`
  - `uv run python examples/build_predictions_csv.py --check`: `42CrMo4_QT_predictions.csv is current`
  - `uv run pytest tests/methods -q`: `1454 passed, 2 skipped, 120 xfailed, 2 warnings in 58.76s`
  - `uv run pytest --ignore=tests/methods -q`: `1656 passed, 25 skipped, 5 xfailed, 5 warnings, 61 subtests passed in 339.62s` (single-process runs hit intermittent hardware access-violation/stack faults on the UniTN workstation around 50%; the overlapping transition run `tests/methods` through `tests/test_dataset_classification.py` passed on rerun with `1559 passed, 2 skipped, 120 xfailed, 6 warnings, 12 subtests passed in 162.36s`).
- **Remaining / next action.** Commit verified changes on `fix/docs-and-workbook-integrity`, push to
  `origin`, update PR #82 title/body and clean temporary remote directories.

## PR #64 review response (9 November 2026)

Maintainer review of #64 (six points), addressed on `feat/fe-and-time-history-inputs`:

- **Reverted `main` content restored.** Commit `a28f3c2` had rewritten the G32 and N32 catalogue
  records back to "obtain original paper" / `available_not_scheduled`, and the 6 November section
  "Issue #13 methods from the second paper batch" was missing from this file. Both are back as on
  `main`; `METHODS.md`, `docs/methods/*`, `docs/catalogue/methods.csv`, `docs/COUNT_RECONCILIATION.md`
  and `docs/METHOD_INDEX.md` were regenerated with `tools/generate_method_docs.py`.
- **`origin/main` merged** (`baee2f4`, includes #67), by merge commit; both sides kept in this file.
  Outside the FE and history work, the branch now differs from `main` only in `CLAUDE.md` and
  `AGENTS.md`.
- **FE benchmark figure.** `examples/plot_fe_benchmark_maps.py` evaluates FIN, SWT, CROSSLAND and FS
  (and von Mises); TVEIT2025 is refused on FE histories (native life law,
  `docs/load-histories.md`). The #67 change cannot alter the figure, so it was not regenerated.
- **Regression snapshot** (`tools/regression_snapshot.py run --jobs 4`, calibration included, run on
  WorkstationUniTN): `main` at `baee2f4` against the merged branch: 2,273 output files and 554 log
  files, 0 differences. The source outside `fe/` and `history/` is identical to `main`.
- **Project instructions.** `CLAUDE.md` and `AGENTS.md` gain the FE and history layout and the FE
  adapter rules. The text pointing at the removed `axis-fem` fixtures was stale and now says that
  no real Abaqus output is in the repository.

Remaining: update the PR description, push the merge, and ping the maintainer (point 6). The merge
stays with the maintainer's last read.

## Milestone, solver importers and review fixes (6 November 2026)

Approved scope: `docs/superpowers/plans/2026-11-06-solver-importers-handoff.md`;
execution plan: `docs/superpowers/plans/2026-11-06-solver-importers.md`.
Started on clean branch `feat/fe-and-time-history-inputs`, HEAD `7ea8a7d`, no open PR.
Ruling: use this checkpoint as the only ledger and retain the existing branch, as the repository
and handoff require; no separate skill ledger/worktree or approval pause. The approved handoff
is the design authority; write the small execution plan and proceed inline.
Pre-flight: all three adapters share canonical row validation/atomic output; no numerical
module outside fe/history is changed. Result-state ordinals map solver step/increment identities
into ascending CSV steps; original identities and times remain in notes. Step-time resets are
refused instead of guessed into total time. Flat explicit INP nodes only; transformed part/assembly
coordinates and shell section points are refused.

Task 1: Abaqus adapter and shared output validation added test-first (initial collection failed
on missing adapter). Real MIT axis-fem RPT/INP preserved with license/source, eight nodes checked
against file values and the axial expectation. Component sentinels, separate/concatenated frames,
unit and strain declarations, conflicting element-node values and atomic refusal tests included.
Focused tests plus notation: 627 passed, 22 existing skips; black and ruff pass.
Native probe succeeds: ansys-mapdl-reader 0.56.0 imports
under Python 3.12 with numpy 2.5.4 in uv's isolated environment. No project numpy downgrade.
UniTN reachable for final full suite. Public MITC_python Ansys shell output inspected but unsuitable
as a PRNSOL stress fixture (section-point strains only); text parser will be explicitly sample-tested.
Task 1 committed as `3bed7ec`.
Task 2: PRNSOL/NLIST and complete Workbench tensor-table conversion implemented test-first;
targeted tests plus notation: 646 passed, 22 existing skips. Text Ansys support uses hand-written
samples only; the inspected real shell output is intentionally unsupported. Native source/data
inspection continues (first RST has no stresses; second is modal, to be refused by the adapter).
Next exact action: native RST compatibility/frame verification, tests, documentation and final gate.

Task 3: native adapter added after successful isolated Python 3.12/numpy 2.5.4 probe.
Real MIT pymapdl-reader `tests/testfiles/vol_test.rst` (uncommitted, 2.6 MB) converted and
re-imported; 11 native tests passed including independent global element-stress averaging.
Default suite of adapters plus notation: 661 passed, 23 skips (22 existing; one opt-in real RST).
Dependency emits one upstream PyVista offset deprecation warning. Native scope: default-option
SOLID185/186/187, one material, real static/transient, small displacement, stress only. Refuse
modal/complex/cyclic, shell/beam, layered/nondefault options, non-finite unselected midside data
and multi-material global averaging. Source verifies global stress rotation before averaging;
strain is not rotated the same way and therefore not exported. Extra `ansys` bounds the reader
to the inspected 0.56 API; project numpy remains unconstrained upward. No binary fixture committed.
Next exact action: documentation, mutation test, final quality gate on UniTN and fresh review.

Task 4 in progress: guides, README, AGENTS and decisions d093-d097 updated, with explicit real
versus sample-only evidence and unsupported DAT/ODB/Workbench variants. S13/S23 process-local
mutation fails the sentinel test (expected); clean process restored automatically. Two additional
refusals were RED then GREEN: mixed Step/Total Time and flat INP reuse across multiple instances.
User approved a local merge of origin/main PR #62; merge `1695f5b` is conflict-free. Its new native
LIUMAHADEVAN needed one method-matrix documentation row (isolation test RED then GREEN).
Protected-source diff against origin/main `d0e11c1` is empty. No regression snapshot is required:
all branch source changes remain inside fe/history, including after the upstream merge.
Focused adapter/notation/history integration checks: 682 passed, 23 skips. Documentation links,
scientific dossiers and both generators pass. A downloaded upstream Python source inside ignored
scratch was included by black's scan; retain it with a text suffix and repeat the final check.
Full suite and whole-branch reviewer remain outstanding; do not report completion yet.

Resumed after model quota: the first UniTN suite reached 100% without failure markers, but pytest
raised WinError 5 while cleaning the shared `pytest-current` temporary link; exit 1, no valid green
full-suite claim. Peak capped job memory 1,948,860,416 bytes. Repeat using a fresh private basetemp,
without deleting or altering the workstation's shared temporary directory.
The first fresh reviewer (gpt-6-astra) hit quota before completing. It found two Important history
bridge bugs: repeated node labels selected the first location silently, and timed unit cases were
read as time samples. Both are reproduced RED then GREEN with identity-provenance coverage;
`history/signal.py` now refuses ambiguous IDs and unit cases, directing users to `node_histories`.
Focused signal/nodes/notation: 661 passed, 22 existing skips; black/ruff/docs/diff checks pass.
These guard-only changes are uncommitted while a replacement fresh whole-branch reviewer
(gpt-6.1-sol, the available model after quota) completes the review. No existing-main numerical
source changed; protected-source diff remains empty. Next action: remaining reviewer findings,
one test-first fix pass, isolated full-suite rerun, final checkpoint/local commit; no push.

Whole-branch replacement review completed on `d0e11c1..d7ad4b3`: no Critical findings;
five further Important findings, seven total including the first review's two history guards.
All entered one test-first fix pass: strict CSV row width before pandas projection; atomic CSV/PVD
output and refusal of all source aliases; report-wide Abaqus local/section/material checks before
the first frame; a normalized joint stress/strain scalar-load test (also refuses constant-stress
cycling strain); and descending numeric solver-step refusal. Each new failing test was observed
before its fix. The new atomic helper preserves sources and preexisting destinations.
Ruling: the review declined scientific criterion validity, unsupported solver layouts and native
reader compatibility beyond recorded evidence; those remain explicitly outside claimed scope.
No new deferred Minor findings were reported. Focused combined checks running; full rerun pending.
The static-history regression exposed mean-subtraction roundoff in the new joint gate; subtracting
the first sample before centering preserves exact constant histories. No valid calculation changes
outside fe/history. The fix pass remains uncommitted until the isolated full-suite gate succeeds.
Focused fix-pass verification: 883 passed, 23 skips; black, ruff, documentation links,
scientific dossiers, both generated-document checks and protected-source diff pass.
Next exact action: archive the staged tree, run the full suite with private basetemp on UniTN,
then record its actual result and commit this verified fix pass locally. No further review
findings remain to implement; no second reviewer pass is needed after these covering tests.
The private-basetemp full rerun completed: 2 failed, 3066 passed, 26 skipped, 120 xfailed,
61 subtests passed (291.93 s). Failures were the two node-history life comparisons, reproducible
on UniTN alone. Investigation traced lost small-strain decimal digits to pandas' default float
parser. A new bit-exact strain round-trip test failed first; `float_precision="round_trip"` fixes
it without relaxing assertions. Local CSV/node tests: 81 passed; all 14 node tests on UniTN now
pass under the same cap. NumPy/pandas versions match across machines (2.5.4/3.0.6).
CLAUDE.md now carries the solver/history guidance corresponding to AGENTS.md (cross-agent parity).
The final frozen-tree confirmation run on WorkstationUniTN (fresh basetemp `pytest-confirm-6be012`, peak capped memory 1.91 GB) passed completely:
3069 passed, 26 skipped, 120 xfailed, 7 warnings, 61 subtests passed in 289.27 s (0:04:49).
The transient calibration callback failure in unchanged core code did not reproduce on the isolated rerun or across the full confirmation suite.
All quality gates pass: `black --check .`, `ruff check .`, `tools/check_docs.py` (1832 links OK), `tools/check_scientific_reviews.py`, `tools/generate_method_docs.py --check`, `tools/generate_workbook_docs.py --check`, and `git diff origin/main --stat -- src/multifat ':!src/multifat/fe' ':!src/multifat/history'` is empty.
Repository purged of external repository fixtures (`axis-fem` deleted). Ansys MAPDL 2026 R1 batch mode on WorkstationUniTN generated an in-house 2D plane stress holed-plate fatigue benchmark (`PLANE183`, `KEYOPT(3)=3`) under a 2-step alternating fatigue cycle ($Y$-tension 100 MPa then $X$-tension 100 MPa, rotating principal stress axes by 90 degrees). Refined FE mesh (64 hole divisions, 1.5 mm ligament sizing, 2,864 corner nodes) verified against Howland (1930) finite-width analytical solution: peak stress matches within +0.41% (304.48 MPa vs 303.22 MPa), sub-1% error across entire notch influence zone, global force equilibrium verified to +0.009% (10000.87 N vs 10000.00 N). `rst.py` updated to support PLANE182/183; both `.rst` and `.out` convert into exchange CSV and HDF5. All 46 criteria tested on FE history (38 ok, 8 safely refused). Gallery script `examples/plot_fe_benchmark_maps.py` and 6-panel 300 DPI damage map with inset zooms added (`docs/images/hole_plate_fatigue_damage_maps.png`). Real Abaqus output tests marked with xfail TODO pending Abaqus license/installation. Decision d099 recorded. Local branch `feat/fe-and-time-history-inputs` ready for user review/push instruction.

## Milestone, FE CSV exchange format (6 November 2026)

Branch `feat/fe-and-time-history-inputs`, local and not pushed. Design spec and plan:
`docs/superpowers/specs/2026-11-06-fe-csv-exchange-design.md` and
`docs/superpowers/plans/2026-11-06-fe-csv-exchange.md`; documentation `docs/fe-csv-format.md`;
decisions `d086`-`d092`. This answers the maintainer's CSV proposal on issue 19: the CSV is now the
recommended user-facing format, the HDF5 file (version 1.1) the internal store.

New or extended, all inside `multifat.fe` and `multifat.history` (no existing module changed):
`fe/model.py`, `store.py`, `select.py`, `tensors.py` (file version 1.1: instance and material labels,
split strain, temperature, step numbers, analysis metadata, US-customary and strain unit tables, Hooke
helper); `fe/csvio.py` (header, column aliases for Abaqus and Ansys, streaming `import_fe_csv`);
`fe/csvwriter.py` (standard library only); `fe/synthetic.py` (`write_tube_csv`, `--csv`);
`history/signal.py` (`from_csv` accepts the node-CSV names); `history/nodes.py` (`node_histories`,
unit-case superposition, `assess_nodes` with per-node status). Committed example
`docs/examples/fe-csv/tube_two_steps.csv`.

Verified: full pytest 2640 passed, 25 skipped, 76 expected failures (10 min 42 s); black, ruff, `check_docs`, `check_scientific_reviews` and both generators `--check` pass.
`git diff 84ea401 --stat -- src/multifat ':!src/multifat/fe' ':!src/multifat/history'` is empty (no
existing source file changed since the merge-base), so no regression snapshot was run for this
milestone; the last one (UniTN, 0 differences) covers the existing code. No whole-branch review of the
CSV work was run (model quota); a fresh review is the first task of the next session. `origin/main` has
moved on (`96de6ad`, upstream PRs #55-#59 adding criteria): merged into the branch on 6 November (`b1df4d8`, no conflicts); full pytest on the merged tree 2942 passed, 25 skipped, 111 expected failures. Two history tests needed adapting to the new criteria: the method table in `docs/load-histories.md` now lists ZHANGYAO, KUJAWSKI2021, WANG2022, MMP and SSF, and the all-methods end-to-end test gives MMP valid limits. Finding for upstream: the registry probe constants (`_PROBE_PARAMS`) break MMP's condition Sigm1 < Sig0 < 2 Sigm1, so `stress_only_models()` lists MMP as needing strain (conservative; not changed here).
Software checks only: the importer reproduces the analytical tube for
every flavour, shear convention, unit, row order and strain mode; two deliberate mutations (swapped
`S13`/`S23`, halved stress shear) fail the tests. Nothing here validates a fatigue criterion.

Deviations from the plan, recorded: x, y, z are required columns (the store needs coordinates); the
asymmetric-tensor test became a non-finite test (six components cannot be asymmetric); `TimeHistory.
from_csv` accepts `E_*` or `Eel_*` together with `Epl_*`, and refuses `Eel_*` alone (it is not the total
strain under plasticity); `Eel_*` alone is accepted by the importer for linear-elastic files only.

Open: reply to the maintainer (questions in `docs/fe-csv-format.md`); tested Abaqus and Ansys export
scripts and one real file each; automatic solver importers (Abaqus reports, Ansys result files) tested
on public data; harmonic reduction of a sampled non-proportional cycle; the pull request decision.

Next exact action: run the handoff prompt `docs/superpowers/plans/2026-11-06-solver-importers-handoff.md`
in a new session (Abaqus reports, Ansys listings, optional native `.rst`, tested on public data), a fresh
whole-branch review, then merge `origin/main` and decide on the pull request.

## Milestone, load-history bridge, issue 20 (5 November 2026)

Branch `feat/fe-and-time-history-inputs`, local and not pushed, merged with `origin/main` (`84ea401`). Design
spec and plan: `docs/superpowers/specs/2026-11-05-load-history-bridge-design.md` and
`docs/superpowers/plans/2026-11-05-load-history-bridge.md`; documentation `docs/load-histories.md`;
decisions `d079`-`d085`.

New package `src/multifat/history/`, imported by no existing module: `signal.py` (time-history contract
from arrays, CSV, `fe` file or a documented function, with a hashed record), `channels.py` and
`proportionality.py`, `rainflow.py` (ASTM E1049 three-point, `half` or `rearrange` residue),
`events.py`, `accumulate.py` (caller-supplied Basquin `SNCurve`, Miner, endurance), `eligibility.py`
(method matrix, `IneligibleHistoryError`), `assess.py` (result record) and `example.py`
(`python -m multifat.history.example`). Exact for proportional histories; a non-proportional history is
refused unless an explicit, recorded approximation flag is set. Multiaxial counting and the
equivalent-range extractors are follow-up tasks F1-F8 (sources: Zotero collection `4J6FG4BS`, 42 papers,
PDFs not fetched). The ASTM E1049 example counts are confirmed by two secondary sources only.

Verified: full pytest 2476 passed, 25 skipped, 76 expected failures, plus one isolation test of the FE
work that forbade any outside import of `multifat.fe` and was corrected to name `history` as its
intended consumer (the two isolation files rerun green); black, ruff, `check_docs`,
`check_scientific_reviews` and both generators pass. Regression snapshot (`--skip-calibrate`,
WorkstationUniTN): `origin/main` (`84ea401`) against the branch at `1be7d8b`: 2,062 output files and 481
log files, 0 differences; later commits change only a test; no existing source file changed. A
whole-branch review (0 critical, 3 important, 12 minor) led to fixes with failing tests first: settable
proportionality tolerance, `rearrange` as the default residue for a repeating block (`half` under-counts
it by about a factor 2 and is noted), `event_damage_parameters` for native-life methods, a strain-path
proportionality check, a scope-restricted column in the method matrix, and hardening of the record,
counting guards and overflow handling. Deferred minors: strain units other than dimensionless are not
converted; `record()` with a `.json` suffix writes `x.json.json`. The ASTM E1049 example counts rest on
secondary sources only.

Next exact action: the pull request decision, and the FE CSV exchange format proposed by the maintainer
(issue 19 comment), see the discussion with the maintainer.

## Milestone, FE local-history interface, issue 19 (5 November 2026)

Branch `feat/fe-and-time-history-inputs` (renamed from `feat/fe-input-interface`) from `main` (`538ebc3`), merged with `origin/main` (`84ea401`) on 5 November, local and not pushed. Design spec and
plan: `docs/superpowers/specs/2026-11-05-fe-local-history-interface-design.md` and
`docs/superpowers/plans/2026-11-05-fe-local-history-interface.md`; format specification
`docs/fe-input-format.md`; decisions `d072`-`d078`.

New package `src/multifat/fe/`, imported by no existing module: `tensors.py` (component orders,
shear convention, units, frames), `model.py`, `store.py` (HDF5 file, chunked reading), `select.py`,
`vtk.py` (`.vtu`/`.pvd` importer), `ranges.py` (explicit pair, longest chord), `bridge.py` (two-state
bridge, `requires_nonlocal` eligibility), `synthetic.py` (analytical thick-tube oracle and
`python -m multifat.fe.synthetic`). `h5py` is the optional extra `fe` (`pyproject.toml`, `uv.lock`;
the CI test job installs it). No existing source, workbook, calibration record or result changed:
`git diff main --stat -- src/multifat ':!src/multifat/fe'` is empty.

Verified: the new tests (tensors, model, store, select, synthetic, vtk, ranges, bridge, isolation,
large input) pass; the opt-in test of 1,000,000 locations by 16 load cases (float32, 64 MB chunk
budget) passed in 81 s with peak memory below four times the budget. The tube is checked against
its boundary conditions, radial equilibrium and torque and axial resultants, and every importer
convention is recovered to 1e-10 relative. These are software checks, not validation of a fatigue
method. Full pytest after the review fix pass and the minor fixes: 1835 passed, 28 skipped, 41 expected failures (the documented
misprints); black, ruff, `check_docs`, `check_scientific_reviews` and both generators pass. A first full
run caught three retired-synonym findings in the new modules (`mat`, `spec`, `dataset`), renamed
before the first docs commit. A whole-branch review then led to five fixes with failing tests first:
the VTK base64 layout VTK actually writes (one stream; the separate-header layout is still read),
a `complete` attribute so a crashed export is refused instead of read as zeros, refusal of
strain-needing methods on a stress-only history, required stress and length units, and an HDF5 chunk
size that follows the number of load cases (the former default failed above about 21,800 load cases).
The review's minor findings were fixed too (rotation arrays validated, multi-part `.pvd` rejected,
source conventions recorded, newer 1.x metadata fields tolerated, unchunked foreign files read,
duplicate IDs refused on open, NaN screening values ignored, finite component check); the byte
budget wording, the hydrostatic blind spot of the longest chord and the dropped per-location kind and
surface flag are documented instead.

Regression snapshot (`tools/regression_snapshot.py run --skip-calibrate --jobs 4`, run on
WorkstationUniTN): `main` (`538ebc3`) against the branch at `8d02c5c` (the later commit changes only
`fe/`, tests and docs): 1,708 output files and 409 log files, 0 differences; no existing source file
changed. The calibration stage was skipped, so calibration records are not re-derived by that run.
Remaining: the pull request, decided by the maintainer. Follow-ups, not started: PyAnsys/DPF, Abaqus `.odb`, CalculiX and Exodus adapters;
issue 20 (time-history contract, remaining range rules, maxima over all load cases).

Next exact action: review the branch, then decide on the snapshot run and the pull request.

## TVEIT2025 end of the block integration (9 November 2026)

Branch `tveit2025-end-rule` from `main` at `0cf9091`, by the model's owner (issue #66, approved
by the maintainer). Only `invariant_methods/tveit2025.py` changes in the source:

- **Shakedown and steady state.** A block without damage increment is a shakedown (infinite life);
  a cyclic steady state needs no net back-stress drift over 200 blocks and a stable mean damage
  per block. It replaces the consecutive-block test, which stopped during slow shakedowns.
- **Within-cycle failure time.** It now counts i - 1 + f increments (the open point recorded
  below under PR #27 is resolved).
- **Settings.** The defaults of the five numerical settings change, and the four
  `TVEIT2025_stage1.json` files carry the new values.

Checks:
- 16 of 16 histories integrated to 50,000 blocks are reproduced (`tests/test_tveit2025_end_rule.py`);
- the Figs. 5-6 paper curves still hold within 1 %;
- the regression snapshot shows no change outside TVEIT2025.

Open: #60 (TVEIT2025 constants rejected by `--constants`). If #64 is merged first, re-merge `main`
here.


## Issue #13 methods from the second paper batch (6 November 2026)

Merged, each with paper tests, guide, catalogue record, audit row, regression snapshot (no change
to existing outputs) and refreshed homepage figures:

| PR | Method | Paper check |
| --- | --- | --- |
| #54 | ZHANGYAO (N06) | Tables 3-8: 50/66 within 0.3 points; tied-plane and mean-stress rows strict xfails |
| #55 | WANG2022 (N05) | Tables 4-5 lives within 1 %; mean normal stress out of scope (printed Eq. 18) |
| #56 | KUJAWSKI2021 (N26) | closed forms only; equals SWT on every supplied workbook |
| #58 | MMP (G05) | Table 11, 24 cases within 0.1 point |
| #59 | SSF (N24) | Tables 5-8 from Table 4; published 42CrMo4 surface only (in-sample) |
| #62 | LIUMAHADEVAN (N16) | Eq. (19), both limits exact; Figs. 2-5 reproduced in part (strict xfails, unresolved) |

Also: `--constants` accepts published-constants records (SSF); the native-life load error is NaN
when a trial load leaves the model's scope.

Postponed by maintainer decision (catalogue `source_review`): G32 Stefanov 1993 (off-radial
R-function only in the 1980 dissertation) and N32 Lu & Martinez-Esnaola 2021 (reference plane chosen
against observed lives, in-sample coefficients, no per-test data).

Open: #60 (TVEIT2025 constants rejected by `--constants`, assigned to its owner), #61 (family
taxonomy).

Next exact action: implement the next #13 batch listed in the 6 November comment on #13 as the
papers arrive (N34, G24, G38, N36, G29, G11, N09, N17, N15, N53, G04, N19).


## Issue #13 methods merged; integration audit (5 November 2026)

PRs #45 to #49 (GAM, NINIC, GOLOS, MWHS, LIU2025) and #50 (homepage figures) are merged into
`main`.

An integration audit, `--all` with the new models, found four problems, all fixed before merging:
1. GOLOS was misclassified as needing strains.
2. Load-scaling searches failed on trial loads beyond a criterion's domain. Such loads now count
   as +inf damage and the bracketing accepts an infinite end.
3. LIU2025 could divide by zero in the Serensen branch. It now raises `LoadingScopeError`.
4. MWHS was fitted on tension tests although its source calibrates on torsion. It now uses the
   new `design_loading = "torsion"` option.

Checks: full suite green and CI lint green. The regression snapshot shows no change to existing
model outputs.

Next exact action: implement further #13 candidates as their papers arrive, refreshing the
homepage figures each time (rule in `docs/adding-methods.md`). Meanwhile, continue the #32
guides.

## Issue #13 new methods from maintainer-supplied papers (5 November 2026)

Five criteria were implemented from the original PDFs, each with a guide, a paper test, a catalogue
record and an audit row. They are stacked PRs; merge them in the order listed.

| Order | Method | PR | Branch | Paper check |
| --- | --- | --- | --- | --- |
| 1 | GAM (N08) | #45 | `feat/gam-criterion` | Tables 1-4: in-phase rows exact; out-of-phase rows used a phase-free peak, contrary to Eq. (11) (xfail) |
| 2 | NINIC (N11) | #46 | `feat/ninic-criterion` | Tables 2-4: 29/32 rows within 0.08; Eq. (4) valid only for S_e/T_e >= sqrt(2) |
| 3 | GOLOS (N13) | stacked | `feat/golos-criterion` | Eq. (30) identities |
| 4 | MWHS (N28) | stacked | `feat/mwhs-criterion` | Fig. 14 reproduced, except 90 deg of (b) |
| 5 | LIU2025 (new record N58) | stacked | `feat/liu2025-criterion` | Fig. 3 reproduced, except 2 points |

Notes on the GOLOS and LIU2025 branches:
- The GOLOS branch adds `LoadingScopeError`. The pipeline reports a model that raises it as
  skipped, with eligibility `out_of_scope`.
- GOLOS is out of scope on every supplied workbook.
- LIU2025 is out of scope on 42CrMo4_QT and Ti6Al4V_Berto because of the estimated Tu.

Checks: full suite green, apart from one shear-rule registry test, which was fixed and re-run.
Regression snapshots show no change to existing model outputs.

Next exact action: implement the remaining #13 candidates as their PDFs arrive. Requested:
- Zhang & Yao 2010;
- Wang et al. 2022;
- Kujawski 2021;
- Papuga & Fojtík 2017;
- Anes et al. 2014;
- Lu & Martínez-Esnaola 2021;
- Stefanov 1993;
- Liu & Mahadevan 2005.

Meanwhile, continue the #32 guides (LI, LIU2021, MGSE_YU, MGSE_ZHU, MSWT, MMCCM).

## Issue #32 guides MKBM, VSE, GSE, GSA; issue #13 candidates (5 November 2026)

- PR #44 (`docs/guides-strain-energy`) adds four guides: MKBM, VSE, GSE and GSA.
  - It completes the `mkbm`, `liu_vse` and `gsa` docstrings; 19 modules remain in
    `PENDING_DOCSTRINGS`.
  - Checks: guide, notation and method tests pass (536); black, ruff and `check_docs` are clean.
  - Documentation only; the regression snapshot was not run.
- Issue #13: the prioritised candidate list is posted as a comment on the issue.
  - Batch 1: N08, N06, N11, N05, N13, N28, N26.
  - Batch 2: G05, N24, N32, G32, N16.
  - Blocker: coding waits for the original PDFs from the maintainer.

Next exact action: #32 guides for LI, LIU2021, MGSE_YU, MGSE_ZHU, MSWT and MMCCM, then the
invariant and integral families. Implement the #13 candidates as their PDFs arrive. TVEIT2025
stays untouched.

## Open work after PR #33 (5 November 2026)

Open PRs, each from `main` at `2efee9f` and independent:

- #34 (`claude/multiaxial-fatigue-repo-ml3b4w`): calibration integrity. Design flags of the tests
  behind calibrated plane constants; `k_MGSE` from Zhu Eq. (12) regardless of the model selection;
  L_LI searched in [0, 20]; constants stopped by an arbitrary search bound are `unidentified` and
  not used; run-report notes for flat master curves. Changes calibration outputs (see CHANGELOG,
  *Changed numerically*); `regression_snapshot.py` outputs identical, `calibrate.log` differs as
  documented.
- #35 (`docs/method-guides-batch2`): guides for BP, CAIM, PCR, PI, MOREL (15/35 methods).
- #36 (`feat/survival-probability`): issue #16, `--survival-probability`; closes #16.

Each branch was checked with the full suite, black, ruff, `check_docs` and the regression snapshot
against `5cd5124`. Issues #14 and #32 carry progress comments; #16 is closed by #36.

Open scientific points, not changed:
- `zhu_k_mgse` averages Eq. (12) over N = 1e4..2e6, whereas `docs/calibration-source-audit.md`
  records 5,000-50,000 cycles for metals in Zhu et al. (2018), Section 4.1. Needs the paper.
- Flat scatter minima (e.g. Ti6Al4V k_MGSE on [2, 5], a_MSWT on [0.5, 1]) still take the smallest
  point of the plateau; they could be treated as `unidentified` like bound hits.
- TVEIT2025 within-cycle failure interpolation (see below): owned by another contributor.

Next exact action: after the three PRs are merged, continue #32 with GSE, GSA and VSE, then the
remaining critical-plane energy methods; then issue #18 (fatigue-limit vs fatigue-life workflows).

## Issue #32 method guides, first ten methods (5 November 2026)

Branch `claude/multiaxial-fatigue-repo-ml3b4w`, from `main` at `5cd5124`. Documentation only;
TVEIT2025 is deliberately untouched (another contributor is working on it).

Done: `docs/method-guides/` with a template, an index of the shared conventions and guides for
FIN, FS, SWT, MATAKE, MCD, MWCM, CROSSLAND, SINES, DANGVAN and PAPADOPOULOS. Each separates the
published formulation from the repository implementation (`Repository choices`), states the
original and the repository calibration, and has a worked example whose numbers are asserted
against hand calculations and whose printed output is compared by `tests/test_method_guides.py`.
Module docstrings were added or completed for the same ten modules. The new test also ratchets the
`Repository choices:` paragraph of the method modules: 25 modules are listed as pending.
README, user guide (FAQ and test counts), `adding-methods.md` and CHANGELOG link the guides.

Verified: the guide CLI commands run on `Al7075_T6` (all ten models `ok`; `--constants` reuse of
the sidecar works); full test suite, black, ruff, `check_docs`, `generate_method_docs --check`;
`regression_snapshot.py` against `5cd5124`: 0 differing outputs and logs.

Design flags of calibrated plane constants (affects issue #14), fixed after PR #33 was merged:
the tests of the scatter objective behind `k_FI`, `k_FS`, `L_LI`, `k_MGSE`, `a_MSWT`, and the
Basquin tests behind a Zhu `k_MGSE`, were exported as `Flag = 1`. They are now design rows; 410
rows of the five life datasets change flag, nothing else (6.7e-14 relative rounding). The guides
no longer carry the warning.

Remaining (issue #32): guides for the other registered methods (next: BP, CAIM, PCR, PI, GSE,
GSA, VSE, MOREL, then the rest; TVEIT2025 only after its owner's work lands), and the 25 pending
docstrings. Next exact action: write the BP and CAIM guides from the template.

## Main after Tveit integration (29 October 2026)

PR #28 was merged into PR #27, and PR #27 was merged into `main` at
`3555826`. PR #21 was closed without merge; no overlapping PR remains open.
The documentation follow-up starts from this merge. It records the current
CLI, registry and comparison-capability flow, distinguishes the historical
`output_quantity` proposal from the implemented API, and corrects generated
catalogue wording for active, partially implemented TVEIT2025. No model,
calibration record, experimental dataset, benchmark or numerical result is
changed. The within-cycle Tveit failure-interpolation question recorded below
still requires scientific approval before any numerical correction.

## PR #27 native-life reporting review (29 October 2026)

The focused follow-up branch `fix/pr27-native-reporting-review` starts from
PR #27 head `05fa153`. It evaluates native life even when no reversed-axial
design set is available, while retaining Morel's explicit insufficient-design
diagnostic. The native-life summary now distinguishes calibration/design rows,
assessment failures and run-outs. Focused regression tests cover both cases.
The Tveit continuum equations, numerical constants, scientific benchmarks,
material records and dataset files are unchanged.

The Tveit within-cycle failure interpolation in
`src/multifat/models/invariant_methods/tveit2025.py` appears to add one sampled
increment to the elapsed fraction. Correcting it would change native numerical
results and requires Scientific Reviewer or numerical-owner approval and
updated reference checks. PR #27 and the overlapping original PR #21 must not
both be merged.

## Issue #17 comparison-error reporting (29 October 2026)

The focused follow-up starts from merged `main` at `3555826`. It adds
`summary_error_stats_by_role.csv` to distinguish design residuals from other
assessed failures while leaving the existing aggregate statistics and CSV
fields unchanged. Analytical tests cover the DP error's base and sign,
nonpositive/nonfinite masking, role means and counts, and run-out exclusion.
`Flag=1` is an assessment row, not proof of source- or batch-independent
validation. Issue #14 retains the held-out validation protocol. No fatigue
equation, calibration record, experimental data or numerical benchmark changes.

## Janssens final workbook (28 October 2026)

The final author-supplied AISI316L workbook replaces the previous file. The R = -1 tensile fatigue limit is 278.5 MPa, the first uniaxial run-out is 17,225,000 cycles, and the non-proportional torsional phases are 90 degrees. The overlay has been reduced to 15 independent operations. The updated dataset fingerprint is `a63f9325d41155bb7611b2c6272e0bbee9a46e33fefe4bc33faa47f8470f4750`. Older checkpoint notes describe superseded source revisions.


## Issue #22, approved fatigue-limit selection policy (28 October 2026)

The maintainer confirmed that fatigue-limit values measured at the same stress ratio
should be averaged, separately for tensile and torsional loading. The implementation
on PR #23 already follows this policy. For each available R = -1 parameter,
`Sigm1` or `Taum1`, the revised Summary importer calculates an equal-weight
arithmetic mean of eligible positive, finite source values. It does not average
across different stress ratios or loading modes. Entries representing bounds rather
than measured values are not used as exact limits. The selected value retains its
contributing Excel rows, references, authors, stress ratios and reference cycle
counts. Missing usable R = -1 data cause a warning and leave the property
unavailable. The original workbook and calibration JSON records are not edited.

On the final Janssens-supplied AISI316L workbook, the selected values are
278.5 MPa in tension and 144 MPa in torsion at R = -1. Braun's R = 0 stress
range (387.8 MPa at 10^6 cycles) is excluded from these averages. The author-
corrected workbook and its 15-operation overlay yield 39 failures and 13
run-outs. Both push and pull-request CI runs passed on commit `2178636`,
including lint and the complete test matrix (Ubuntu 3.10-3.13 and Windows
3.12). The previous AISI316L overlay remains available as a historical record.

The source identity and batch-compatibility limitations remain separate data
review questions. In particular, the CX18 Summary names 30NCD16, and a Ti6Al4V
source uses a different material label. The importer retains their source
provenance and reports identity conflicts but does not establish metallurgical
equivalence. Fatigue strengths reported at incompatible reference lives or as
stress ranges must not be interpreted as independently validated endurance
limits. No unverified Goodman conversion or other mean-stress correction is
automatically applied. Issue #18 remains separate and concerns distinct
fatigue-limit and fatigue-life assessment workflows.

## Milestone, multifat architecture integration (22 October 2026)

Branch `dev/tg-developments`, local and not pushed. Upstream `main` at `ba84152` (PRs #10 and #11)
is merged as `aca31b0`. Further commits on this branch: the overlay layer for the five workbooks
edited after supply (`5b1a852`), the explicit Findley assessment for FIN and FIN_ext (`994981e`),
and this combined `AGENTS.md` with the checkpoint. The default paths are unchanged.

Carried over: the N04 scientific dossier (five files, check tool, CI step). Susmel N04 stays
implemented here with the MWCM record (enabled, tested), as decided by the user; upstream records
it as `not_implemented`, so the catalogue differs from upstream on that record. The explicit
Findley option `--shear-amplitude-algorithm` for FIN and FIN_ext, with its five tests rewritten
against this architecture. Not carried: the upstream calibration store
(`fatigue/eval/calibration_store.py`), because this code calibrates Findley inside each run.

Verified on the final code (base `206748c`, the pre-round HEAD; new `6243442`, code-identical to the
final commit `84edf55`, which changes only this file):

- Full pytest at `84edf55`: 1633 passed, 27 skipped, 41 expected failures (documented misprints).
  Black, ruff, `check_docs`, `check_scientific_reviews` and both generators pass at `84edf55`.
- Calibration through the multifat-calibrate CLI, including single-workbook copies: identical to the
  base for all 15 workbooks. Overlays follow the workbook by content, so a copied `8_AISI316L` gives the
  base constants.
- Pipeline over all 15 workbooks (folder import): every calibrated constant and run report identical.
  The differences are the expected categories only: timestamps, git revision, the five overlaid
  workbooks' hashes, the new `assumptions_applied` field, timing, output paths and the new
  `[--no-overlay]` usage text.
- Regression snapshot: 1,021 run logs identical after traceback-frame normalisation; exit codes
  identical; the five overlaid workbooks identical cell by cell.
- Plots: 78 run outcomes identical after path normalisation.
- Differential harness: 34,070 cases, no value, warning or message differences.

An earlier parity run on `882d662` (before the overlay relocation) gave the same results.

Done in this round: MIT licence (step F, `f590efa`), the Calibrations loading test (step E, `bb546e1`),
the explicit Findley option with rewritten tests (step B, `994981e`), the [project decision log](decision-log.md)
recording `d001`–`d071`.

Still open: pushing and the draft PR (decided by the maintainer, not done here);
`docs/workbook-migration-evidence.json` is not regenerated (no generator found in the tree).

Next exact action: review the draft PR text and decide whether to push
dev/tg-developments and open the PR.

Path map: `fatigue/` is `src/multifat/` (see `AGENTS.md`).

## Current status, Findley Phase 3B and Susmel N04 documentation

Updated 20 October 2026. Findley Phase 3B was merged into `main` through
[PR #11](https://github.com/andreachiocca/multiaxial-fatigue/pull/11) at
`356357bf162991fb24583b3376490049c9655ef0`. Its numerical implementation,
regression tests and checkpoint remain intact. The Susmel N04 scientific dossier
is in [PR #10](https://github.com/andreachiocca/multiaxial-fatigue/pull/10),
which remains open for human review. This merge reconciles the two checkpoint
entries without changing the five dossier files, Findley numerical source,
calibration records, experimental data or reference results. Susmel remains
`not_implemented` and `not_tested` in the method catalogue. No Phase 4 or Susmel
implementation is started here.

The next action is human review of PR #10 after its documentation, regression
and GitHub quality checks pass. Do not merge automatically.

## Completed phase, Findley production amplitude assessment (Phase 3B)

Updated 20 October 2026. Branch `feat/findley-amplitude-assessment` starts from
main `ab0e828a216622bc8a26ed39c04b1377ebf8aeae`, the merge of PR #9. PRs
#7, #8 and #9 are merged. The baseline 101-test suite passed locally, with
three pre-existing skips. PR #10 is open for the independent Susmel N04
documentation and has no overlapping Findley source ownership. Direct Git
transport is unavailable in this container; source files were reconstructed
from verified GitHub blobs, with exact-byte checks on the numerical files and
four archived workbooks needed by the tests. No Susmel file is modified.

Phase 3B integrates Script 1 only for FIN/FIN_ext. Its omitted
`--shear-amplitude-algorithm` option uses the unchanged production FIN model
and verified legacy MCE calibration path. Explicit `mcc_harmonic`,
`mce_harmonic` and `rss` use the Phase 2 evaluator through the established
Findley calibration callable. The original stress sine/cosine tensors are
required before endpoint extraction; unsupported cases are excluded with a
diagnostic. RSS resolves to harmonic MCE. Other methods reject an explicit
override. No automatic calibration or general registry override is introduced.

Assessment lookup now optionally requires the recorded evaluation path as well
as the resolved algorithm. Default requires `legacy`; explicit choices require
`harmonic`. This is an additional strict assessment constraint, not a
fingerprint exception or a change to the calibration API's existing default
lookup. Material, failure-input, grid, fitting, procedure, version and source
checks remain in force. The production FIN, harmonic evaluator, shared
evaluator, adapter, registry and amplitude library remain byte-identical to
main, preserving their stored formulation identities.

Default CSV names, columns and numerical values are unchanged. Explicit CSVs
use `FIN.mcc_harmonic`/`FIN.mce_harmonic` in the filename and `Method` field;
the `_ext` suffix remains available. Each Findley CSV has a `.meta.json`
sidecar with selected option, resolved algorithm/version, evaluation path,
calibration ID, input/formulation provenance, settings and CSV checksum.
The existing comparison reader accepts these files without schema changes.

Five new focused assessment tests pass. They cover path-specific record
selection and ID rejection, legacy-record isolation, MCC/MCE/RSS output
metadata, FIN_ext labels, unsupported methods and unknown identifiers, raw
history rejection before fallback, comparison-reader compatibility and an
independent per-plane SVD reference for non-proportional production assessment.
The complete suite passes 106 tests, with the same three expected skips.
Default AISI316L FIN CSV and unrelated FS CSV each compare byte-for-byte with
the original main runner on the archived workbooks. Documentation checks pass
1,396 local links; the generated method catalogue check passes 161 records,
117 counted candidates and 51/51 review entries. `git diff --check` passes;
a protected-source diff confirms unchanged model, evaluator, adapter, registry,
experimental, calibration, result and scientific-review paths.

Temporary Script 0 and Script 1 CLI runs on AISI316L and Al7075_T6 produced
separate compatible MCC/MCE records and result files at the production
522-plane grid. AISI316L exported 44 rows and Al7075_T6 101 rows. Both
algorithms selected `k_FI=0.75` for each material under the coarse
five-point, one-refinement calibration search. Their production-grid selected
damage values coincided on all exported rows, despite distinct algorithm and
record identities. A matched `n1=3, n2=6` Al7075_T6 integration check found
19 differing rows; `Plain_multi_32` gave MCC 170.000000 MPa and MCE
195.830052 MPa. The latter case is independently checked by per-plane SVD.
These are grid-dependent numerical observations, not experimental predictive
validation or evidence that the amplitude definitions are interchangeable.

Ruff 0.14.2 is not installed and package download was blocked by the container's
HTTP proxy. Local Ruff was not run; the GitHub quality workflow passed Ruff,
tests and catalogue/documentation checks. No source workbook, historical
calibration JSON or saved result CSV was modified. Changed tracked files are
Script 1, the calibration store, eligibility, CSV exporter, README, the
shear-amplitude, calibration-workflow and architecture guides, this checkpoint,
and the new `tests/test_findley_assessment.py`.

The first verified commit is `3cbcb3722b6930d6bdbf175e910efbc18c035097`
on [PR #11](https://github.com/andreachiocca/multiaxial-fatigue/pull/11).
The published tree matches all ten tested local file blobs and differs from
main only in those files. Both GitHub quality workflows passed for this
commit, push run 39387667205 and PR run 39387737462. This following
checkpoint-only status update changes no numerical source, test or calibration
fingerprint. PR #11 was subsequently merged into `main` at
`356357bf162991fb24583b3376490049c9655ef0`. Phase 4 has not started.

## Documentation phase, Susmel N04 scientific review

Updated 20 October 2026. This documentation branch starts from verified `main`
`ab0e828a216622bc8a26ed39c04b1377ebf8aeae`, the merge of Findley Phase 3A
PR #9. No open repository PR was found at the baseline. The earlier Phase 3A
section below is retained as a historical record; its statement that PR #9 is
open is superseded by the merge. Findley Phase 3B and other numerical development
are outside this task.

The supplied N04 dossier is integrated as five byte-identical files under
`docs/scientific-reviews/N04-susmel/`. The new reviews index explains the common
LaTeX, Markdown, BibTeX, JSON and PDF convention. The catalogue source links N04
to the dossier, records the original-paper review and independent B1-B8 analytical
benchmarks, and retains `not_implemented` and `not_tested`. Only its derived
catalogue documentation is regenerated. A dependency-free dossier check and CI
step validate required files, method identity and distinct benchmark IDs. Temporary
LaTeX outputs are ignored. No fatigue criterion, calibration record, benchmark
value, experimental data or numerical reference result is modified.

Publication screening found no private PragTic code, third-party article PDF,
private experimental data, embedded PDF attachments, internal paths or credentials
in the five public files. The four citations and DOI metadata were checked against
the supplied source register and publisher records. The source dossier describes
the repository at an earlier commit; its dated implementation assessment is
preserved, not presented as a current code audit.

Local checks completed before publication: `python tools/generate_method_docs.py`
and `--check` passed for 161 records; `python tools/check_scientific_reviews.py`
passed for one dossier; a structured JSON check confirmed B1-B8, both B7 outcomes
and undefined B8 values. `latexmk -pdf -interaction=nonstopmode -halt-on-error
-outdir=/tmp/wg43-n04-build N04-susmel.tex` completed with BibTeX and no
unresolved citations or references. The supplied and rebuilt five-page PDFs have
identical extracted text and rendered pixels, so the supplied PDF is retained.
The first published documentation commit is
`bdd72e0657c78b142bafbe3b225c3702c1dabd65`. Its branch
[Quality checks run](https://github.com/andreachiocca/multiaxial-fatigue/actions/runs/39385413635)
passed both jobs. GitHub Actions ran `python tools/generate_method_docs.py
--check`, `python tools/check_docs.py`, `python tools/check_scientific_reviews.py`,
`python -m pip check`, `python -m ruff check .` and `python tools/run_tests.py`.
These are documentation and software regression checks, not independent Susmel
predictive validation. A protected-path review of the 16-file commit confirmed
that numerical source, calibration records, experimental inputs and reference
results were untouched.

PR #10 was subsequently opened for review. Its documentation branch is now
updated against the Findley Phase 3B merge. Do not merge automatically or begin
Susmel development.

## Previous phase, configurable Findley calibration (Phase 3A)

Updated 19 October 2026. Branch `feat/findley-amplitude-calibration` starts at
verified main `1ffb8896d1447e9f9f40f37f0c8c7dd08a563251`, the merge of PR #8.
The initial working tree was clean and no Phase 3A PR was open. Phase 1 library,
Phase 2 interface and experimental-data changes are present. PR #8 is merged;
its historical open-PR status below is superseded. Baseline suite passed all
83 tests before editing (12.8 s, no skips).

The objective is selectable Findley calibration in Script 0, method-scoped JSON
provenance and compatibility, while production assessment remains MCE. Reviewed
Script 0, calibration/fitting, store, eligibility, all loader call sites and the
verified Findley evaluator. FatPy contributing, testing and code-style pages and
current repository were reviewed. Adopt explicit typed configuration, focused
components, unit/integration checks and concise API/theory documentation. No
FatPy source, dependency or package/test-framework migration is introduced.

Implemented at this milestone:

- `fatigue/eval/findley_calibration.py` resolves default/RSS to canonical MCE,
  validates method scope and original stored histories, and adapts the Phase 2
  evaluator for both coefficient optimisation and master-curve fitting.
- Script 0 accepts `--shear-amplitude-algorithm`. Default numerical branches and
  observation selection remain intact. Explicit requests check raw case histories
  before `extract_tensor` can synthesise proportional coefficients. Batch preflight
  skips unsupported methods or missing axial histories; selected coefficient cases
  are also checked before optimisation.
- `calibration.py` uses the configured model and persists its effective identity.
  `calibration_store.py` adds optional FIN-scoped amplitude metadata within schema
  1, includes it in record signatures, validates optimisation/curve consistency
  and checks algorithm compatibility before choosing the newest record.
- The original formulation hashes are preserved. Explicit harmonic records add
  dependencies on the calibration adapter, Phase 2 evaluator and shared amplitude
  library. Metadata-free MCE is accepted only for the verified historical FIN hash
  `f65f1330...953acb7b`, matching current source plus all previous provenance/input/
  settings checks. Removing MCC metadata cannot confer legacy MCE compatibility.
- Ordinary loader calls require MCE. Script 1, production FIN, evaluator, adapter,
  registry, other criteria, historical JSON and Excel inputs are unchanged.

The first verified milestone is published as
`36ff0a12225ca9bfeb6ebb4d146f3dfdf4112132`. Actual final checks: all 18 new
`tests/test_findley_calibration.py` tests pass. The full suite passes all 101 tests
(83 existing plus 18 new, 15.7 s, no skips). Repository Ruff, documentation links
(1,394), generated method catalogue, CLI help and diff checks pass. New checks include actual historical JSON acceptance,
unknown-provenance rejection, canonical metadata/record reuse, coefficient and
curve consistency, independent non-proportional objective SVD, dependency/version
changes, batch skips, and exact Script 1 CSV comparison with a newer MCC present.
An explicitly selected MCC ID and an MCC-only store cannot supply MCE assessment.
Missing coefficient-subset histories also produce a safe batch skip. Explicit
coefficient reuse checks amplitude compatibility and equivalent reruns reuse IDs.
The first attempt at the new missing-torsion test used an obsolete case number
from a historical numerical fixture; the test now selects an actual failed torsion
observation. No scientific selection rule or saved reference value was changed.

Complete Script 0 runs used current `Al7075_T6`, n1=3, n2=6, n_grid=5, n_refine=1,
plane_stride=1, parameter_stdnum=2 and master_stdnum=0 in a temporary directory.
All three selections (default, explicit MCE, MCC) gave k_FI=0.75; final master
A=A_surv=724.2113871168674, b=-0.10692522368903569 and STD=0.5061625852437134.
Coefficient fitting used 23 failures (11 axial, 12 torsional); the master curve
used 11 axial failures. Fourteen run-outs were excluded. Selected observations
and master-curve damage series agree exactly between algorithms on these
proportional calibration cases, while their metadata/record identities differ.
The coefficient-stage default diagnostic fit has A=634.6482916208016,
b=-0.10977780510589384, A_surv=445.01621466900093 and STD=1.6167214068576232.
Original-main Script 0 and calibration collector source were separately executed
on these same data/settings. Coefficient result, selected cases, master fit and
damage series match the new default exactly. Production lookup selects MCE even
with a newer MCC in that temporary archive; an explicit MCC ID is rejected.

Modified files are Script 0, calibration.py, calibration_store.py, eligibility.py,
the new Findley calibration adapter, its tests, docs/shear-amplitude.md,
docs/calibration-workflow.md, docs/architecture.md and this existing checkpoint.
A protected-path diff confirms unchanged Script 1, other production/review scripts,
all models, shared evaluator, importer, plane sampling, historical calibrations,
Excel inputs, results and numerical fixtures. All method formulation fingerprints
on the original path remain unchanged. The documentation records exact metadata,
compatibility rules, coarse example and the FatPy development/interoperability note.

Phase 3A is complete in [PR #9](https://github.com/andreachiocca/multiaxial-fatigue/pull/9),
open and unmerged on `feat/findley-amplitude-calibration`. The verified implementation
and documentation commit is `0105b695ca42b6f73995b089cced0bd8f3797230`. The published
tree matches the tested local tree exactly. Both GitHub workflows passed for this
commit: push run 39268373284 and PR run 39268498442. This following checkpoint-only
status commit does not change numerical source, tests or metadata identities.

Next action is human review of PR #9. No Phase 3A tests remain outstanding. Keep
the PR open without merge. Only complete single-harmonic histories and finite
plane grids are supported; existing float64 normal-extrema limitations remain.
The example uses a coarse verification grid and does not establish predictive
validation. No stored calibration or reference result is replaced. Phase 3B,
including MCC production life prediction, requires separate explicit approval.

## Previous phase, controlled Findley harmonic amplitudes

Updated 19 October 2026. Branch `feat/findley-shear-amplitude` starts from verified
main `71eaac38ef619144c7ea055edf3b5ef3835ed7fe`, the merge of Phase 1 PR #7.
PR #7 is merged; the historical open-PR status below is superseded. There was
no existing Phase 2 implementation or open PR. The initial working tree was clean.
The dataset work from PR #6 and independent amplitude library remain present.

The objective is Findley-only numerical damage evaluation with explicit MCC/MCE,
without changing production life prediction or calibration compatibility. Review
of `fin.py`, `cp_adapter.py`, `evaluator.py` and calibration fingerprints found
that editing any shared production source would invalidate stored curves, even
for unchanged algorithms. The smallest safe interface is therefore the separate
`fatigue/models/cp_methods/fin_harmonic.py::evaluate_findley` function. It uses the
existing case arguments and returns `CaseResult`. No registry entry is added.

Omitted selection delegates exactly to the unchanged FIN adapter. Explicit MCC,
MCE or RSS selections require both harmonic stress tensors. They rotate the actual
coefficients on every candidate plane, call the shared amplitude library, reuse
the existing signed harmonic normal-stress extrema, and maximise Findley damage.
FIN and FIN_ext consequently return the same maximum. No algorithm is hidden in
material parameters. No other method can receive this option through its adapter.

Verification at this milestone: all 70 baseline tests passed before editing.
The 13 new tests in `tests/test_findley_harmonic.py` first failed on the missing
module, then passed; focused Ruff checks also passed. Tests include analytical
circles/ellipses, a two-plane ranking reversal, independent SVD/projection checks
on 30 random planes, proportional equality, phase/basis invariance, mean shear
and signed mean normal stress, endpoint fallback and explicit-request rejection,
extreme shear scales, identical FIN variants, captured main outputs for FIN/FS/
Matake/McDiarmid and unchanged formulation fingerprints for these four methods.

The first verified milestone is published as
`176ce53600a427865b9822e6294a641af087381b`. The changed files are the new Findley
diagnostic module, its tests, `docs/shear-amplitude.md` and this checkpoint.
The complete post-change suite passed all 83 tests (70 existing plus 13 new),
without skips, including the final float64 conversion rejection tests. Focused
tests, repository-wide Ruff, documentation links, the generated method catalogue
and diff checks passed. A protected-path diff confirms that these four files are
the entire change: JSON records, experimental inputs, numbered scripts, registry,
other criteria, production FIN, evaluator, adapter and calibration store are
unchanged. Production FIN/FS/Matake/McDiarmid fingerprint snapshots pass exactly.

The numerical note documents inputs, selection, example damage values and the
calibration boundary. Circular/elliptical prescribed-plane damage is 12.4/16.542136
and 12.4/13.580340 (MCC/MCE). In the ranking example MCC selects normal x with
13.806248 and MCE selects normal z with 15.542136. Default proportional and
non-proportional snapshots match main exactly; explicitly selected MCE agrees
within float64 rounding. FIN and FIN_ext agree for both algorithms.
Known limitations are complete single-harmonic histories and the supplied finite
plane grid; normal-extrema float64 arithmetic retains existing limitations. No
experimental validation or compatible MCC damage-life calibration is claimed.
Phase 2 is complete in [PR #8](https://github.com/andreachiocca/multiaxial-fatigue/pull/8),
open and unmerged on `feat/findley-shear-amplitude`. Verified implementation and
documentation commit is `50dabaf1c7f7c38b0af34ec8074d1f60758d0093`. The published
Git tree matches the tested local tree exactly. Both GitHub quality workflows
passed for that commit: push run 39248633505 and PR run 39248694751. This later
checkpoint-only status commit does not alter numerical code or test definitions.

Next action is human review of PR #8. Keep it open without merge. No tests remain
outstanding for Phase 2. Phase 3 requires separate approval and resolved algorithm/
definition-version metadata with dependency-scoped calibration compatibility
before production life prediction can use alternative amplitudes. Do not edit
JSON records, enable a global option or apply MCE curves to MCC damage.

## Previous phase, independent harmonic shear amplitudes

Updated 19 October 2026. Branch `feat/shear-amplitude-harmonic` starts at
`1154f86`, the stable main merge of dataset PR #6. The working tree was clean.
Experimental inputs, JSON records and previous implementation are preserved.
No existing independent two-component amplitude API was found. Existing private
RSS range and BP major-semiaxis expressions remain untouched.

Current objective is a standalone MCC/MCE library, analytical and reference-code
tests, and one short technical note. No production integration or configuration
change is authorised in this phase.

Reference inspection found active MCC and commented MCE expressions in the two
algebraic MATLAB Ca.m files. MOI/Ca.m uses path-length quadrature and is a different
definition. PragTic MCCM_IM/MCEM_IM process sampled polygons iteratively and are
not the harmonic solver to port. The full PDF is absent; supplied equation
transcriptions and MATLAB sources are available. Do not claim a full PDF review
or native MATLAB execution.

Baseline `1154f86` passed all 58 existing tests before implementation. The new
`fatigue/models/utils/shear_amplitude.py` supplies vectorised `shear_amplitude`
with explicit mcc_harmonic/mce_harmonic identifiers and the rss alias. It uses a
scaled closed-form Gram eigenvalue for MCC and the scaled Frobenius norm for MCE.
It rejects incompatible shapes, non-real/non-finite inputs and unrepresentable
outputs; exact zero is the only zero threshold. No production import was added.

The 12 tests in `tests/test_shear_amplitude.py` passed. They cover analytical
values, degeneracy, rotations/reflections and phase shifts, mean translation,
time sampling and LCM, batched inputs, SVD cross-checks, float64 extreme scales,
input rejection, existing RSS/engineering-strain conventions, BP equivalence,
and two MATLAB-equation load reconstructions. Ruff passed for both new files.
Tests first failed on the absent module, then passed after implementation.

The tested numerical milestone is published as `88229e93e2a2fb3527f23164537e2ab0c513351f`.
The technical note is [Independent harmonic shear amplitudes](shear-amplitude.md).
The complete suite passed all 70 tests (58 existing plus 12 new), without skips.
Ruff, documentation links, generated method catalogue and diff checks passed.
A final input-validation check also rejects nonzero extended-precision values
that would silently become zero when converted to float64.

A protected-path diff against `1154f86` confirmed unchanged production helpers,
numbered scripts, methods, criteria, requirements, calibrations, Excel inputs and
reference results. Only the new module, tests, note and this checkpoint belong to
this phase. The new module is not imported by any production file. Thus the
existing numerical implementation and its calibration fingerprints are preserved.
No new independent experimental fatigue validation is claimed.

The algebraic MATLAB files have identical SHA-256 `e96f70827fc0ce5c158ab56ade21af3a9eb8e4b72e47f205c5f3c93ab08092e5`.
Their active expression and commented alternative were reconstructed in two test
cases. Neither native MATLAB/Octave nor the PragTic application was executed.
The appendix MAT comparison array was inspected for scope, not used as a pure
amplitude benchmark. A 100,000-path timing comparison measured about 0.020 s for
scaled MCC versus 0.062 s for NumPy SVD; it is a local observation only.

Phase 1 is complete in [PR #7](https://github.com/andreachiocca/multiaxial-fatigue/pull/7),
open without merge. Verified implementation commit is
`2a17791d06e951a557c3d8707c2d156dbbb49f09`; a later commit only records this status
and clarifies a test comment. Both GitHub workflows passed, push run 39242032913
and PR run 39242046649. The published tree matches the tested local tree exactly.
The PR contains only four files: the amplitude module, its tests, the technical
note and this existing checkpoint. The previous experimental-data work remains
preserved on main and is not part of the PR diff.

Next action is human review of PR #7. Keep it open without merge. Do not integrate
these algorithms into a criterion until that separate phase is authorised. Phase 2 must separately review method-specific
integration, effective-algorithm metadata and dependency-scoped compatibility.
The following dataset checkpoint is a retained record of completed earlier work.

## Previous dataset workflow checkpoint

Updated 19 October 2026. Branch `feat/dataset-eligibility`, based on `022b6c0`.
PR #5 was merged into main before this session. The recovered JSON/run-out
implementation is preserved. No uncommitted changes existed at session start.

## Current objective and actual status

The revised dataset importer, method preflight, safe batch skips and observation
subset reporting are implemented. Draft PR [#6](https://github.com/andreachiocca/multiaxial-fatigue/pull/6) is open without merge. JSON history, formulations and family labels
are preserved. The remote branch exists; its first importer milestone
is `dfb514da82bd2792dd1d4da86fc0bb9dc9891e79`. Direct Git push has no credentials;
publication uses the GitHub connector. Local milestone history is retained.

- The tested local migration used 12 revised workbooks plus unchanged Al7075_T6, absent from
  the revised collection. The user explicitly approved publication on 19 October 2026; the revised collection is now installed locally for publication on the same PR. Four previous active files remain byte-identical in
  `Experimental_Data/archive/pre-dataset-migration` for reproducible regressions.
- Header aliases are explicit. Stress columns remain authoritative; force and
  moment columns are preserved metadata, never silently substituted. Phases are
  relative to the axial phase. Missing elastic properties leave strain undefined.
- Per-method input, conditional approximation, calibration and case checks are in
  `fatigue/eval/eligibility.py`. Script 0 skips each failed pair independently;
  Script 1 issues a controlled warning; Script 3 exports the matrix and can run
  compatible combinations. No automatic recalibration occurs during assessment.
- `fatigue/report/subsets.py` and Script 2 intersect identified failure
  observations separately for life and damage metrics. Individual results remain
  intact. Dataset fingerprints prevent mixing changed inputs; ambiguous IDs and
  duplicate results cannot enter a common comparison.
- New tests cover missing inputs/results, run-out-only data, conditional method
  requirements, batch continuation, and pairwise/group matched observations.

## Verification executed

`MPLBACKEND=Agg python tools/run_tests.py` passed 58 tests. Ruff, documentation
links, method catalogue and `git diff --check` passed. The original numerical
fixtures run against the archived original active workbooks, not substituted
new data. The attached previous collection was compared with the new collection
using `tools/audit_dataset_migration.py`; the detailed structured audit was
generated locally and can be regenerated from the supplied source files. All 56 shared 42CrMo4_QT and 44 AISI316L
observations retain the supplied stresses. AISI316L properties changed.

Script 0 with n1=3, n2=6, grid=7, refine=2 explicitly generated/reused all 15
method calibrations on revised 42CrMo4_QT under `/tmp/wg43-new-calibrations`.
Script 3 assessed all 15 base methods plus FS_ext and skipped 48 unsupported
pairs in the selected four-material batch. BP/SWT common life comparison used
45 failure observations per method. Eleven run-outs per method remain in
individual outputs with undefined conventional errors. These are software and
regression checks, not independent scientific validation or final calibration.
Temporary example records are not installed as default production calibrations.

The exact published implementation `904c61994e1bb10e5808ac3dd73f99ac794b53b7`
was checked in `/tmp/wg43-public-check`. The suite passed with 58 discovered
checks, 55 executed successfully and 3 full-collection tests skipped because the
withheld workbooks were absent. Ruff, documentation links and catalogue passed.
GitHub Actions succeeded for both push run 39235075215 and PR run 39235140578.
The archived-input end-to-end runner completed 60 combinations and 4,290 rows
(3,646 failures, 644 run-outs); four GSA/LIU2021 combinations on Al/Ti were
explicitly skipped because the steel empirical estimate is unsupported there.
This runner checks execution, counts and recomputed errors. The frozen numerical
fixtures separately check unchanged coefficients and method results; a new exact
full-table comparison against main was not performed this session.
The common parity plot was inspected visually. The installer dry run, byte
preservation, legacy snapshot retirement and conflicting archive checks passed.

## Scientific limitations and precise next action

Do not silently correct measured source data. CX18 declares 30NCD16 in Summary;
Ti6Al4V includes a Summary name Ti64Al4V. Both identity conflicts are flagged.
AISI316L averages fatigue strengths at different R, so methods requiring its
reversed axial fatigue strength are blocked until that input is resolved.
En3B/GJS600 have only notched observations in the revised files and remain in
storage outside the current plain-specimen scope. Missing nu blocks strain
methods; run-out-only observations do not define an S–N curve. Steel empirical
estimates are blocked for non-steels unless the required fatigue properties are
supplied. Published historical results are unchanged.

The previous raw-workbook publication block was resolved by the user's explicit
"si autorizzo" on 19 October 2026, answering the request to publish all twelve
workbooks, raw observations and embedded content in the public repository.
The same PR #6 is used without merge. The supplied ZIP was installed with
`tools/install_revised_dataset.py --apply`; the detailed migration audit and
eligibility snapshots are regenerated. Original workbook bytes are preserved.
The complete pre-publication recovery history remains at local branch
`recovery/revised-dataset-local-20261019` (`4111686`).

Automatic review accepted workbook publication under this approval but rejected
the additional detailed audit of source-property data. That optional JSON export
is excluded from the publication; its generator remains available. Do not publish
that extra report without separate approval. This does not block publishing the
explicitly authorised twelve workbooks.

The fresh 58-test run passed without skips after installation of the authorised
collection. Ruff, documentation links, the method catalogue and diff checks
passed. The eligibility snapshot was regenerated. Commit
`52b061b87d351be310d4e10127c085a5c985b24b` publishes the twelve workbooks on PR #6.
Every published workbook was compared byte for byte with `New_Exp_data/` in the
supplied ZIP. The public migration excludes only the additional detailed
source-property audit. Historical workbooks, JSON records and reference results
remain preserved. GitHub CI passed for the data commit on both the push
(run 39237587054) and PR (run 39237595131) workflows, with the complete revised
collection available.

Current publication is complete and verified. PR #6 remains open without merge.
Next action is human review of PR #6; no further dataset publication step is pending. Future scientific
work should address the source identity and mixed-fatigue-strength restrictions
above before interpreting affected method/material comparisons. No repeated
implementation or further permission for the twelve workbooks is required.
Resume from here, not the historical audit.

## Historical scientific audit, 7 October 2026

## Completed

- Resumed the existing working tree and preserved the previously published Böhme–Papuga and CAIM implementations and their tests. BP and CAIM are distinct formulations and remain separately selectable.
- Reviewed all 20 registered base methods. Corrected engineering shear factors, Findley plane selection, Li mean shear, Liu's removable zero-shear singularity, harmonic strain decomposition, zero-shear cancellation, and critical-plane ties. See [method-audit.md](method-audit.md) for equation-by-equation scope and limitations.
- Disabled CARSPA, DANGVAN, OTT, SWTD and ZHU_EDP, including direct evaluation guards, with reasons and restoration requirements. Removed obsolete ZHU_EDP calibration.
- Added source metadata and a [bibliography](bibliography.md) for every method. CSVs identify the method reference and implementation revision; comparisons exclude disabled and pre-audit results by default.
- Added `Error_log10_dp = log10(DP_e/DP)` to export, statistics and plots for all slopes, including exactly flat curves. Fitting no longer inverts nearly flat curves. Invalid fits/calibration objectives fail explicitly.
- Preserved experimental workbooks and historical result CSVs. Corrected results must be regenerated; fitted method constants need recalibration before quantitative model rankings.

## Verification completed

- `MPLBACKEND=Agg python -m unittest discover -s tests -q`: **20 tests passed**, including the existing BP/CAIM reference cases and new numerical/reporting regressions.
- `MPLBACKEND=Agg python tests/run_material_validation.py /tmp/fatigue-audit`: **64 runs / 3,936 rows passed**, covering 15 retained base models plus FS_ext on all four supplied materials. Checks include finite damage/log ratios, source metadata, ratio recomputation and suppressed life predictions in DP_DIFF mode.
- `MPLBACKEND=Agg python 2_compare_results.py --results_dir /tmp/fatigue-audit --out_dir /tmp/fatigue-audit-plots`: passed, **21 PNG plots**, plus TikZ and statistics. All four materials have log10 damage statistics for 16 variants; the three with usable negative slopes also have life statistics. AISI316L has 496 damage-space rows and no life predictions. Inspected its damage boxplot visually.
- An exactly-flat synthetic curve passed CSV export, plotting and statistics; legacy CSVs missing DP_fit passed the explicit opt-in path without crashing.
- Five retained parameter calibrations passed a coarse-grid smoke check on 42CrMo4_QT: FS, FIN, LI, MGSE_ZHU, MSWT. This is an execution check, not final recalibration of workbook constants.
- Python parsing/compilation and `git diff --check` passed. Final diff reviewed; no raw data or archived Results changes.
- Non-failing warnings: empirical steel-property fallbacks where material coefficients are missing; existing Matplotlib deprecation/marker warnings.

## Unresolved evidence and exact next action

Full original-equation/plane-rule verification is still incomplete for **LIU2021, MGSE_ZHU, MKBM and LI**. MSWT is associated with the reported scalar modified-SWT form and is not claimed to implement Jiang's complete incremental model. These limitations are explicit in the audit; passing implementation tests is not independent scientific validation.

**Next action:** obtain an accessible full original Liu et al. article (DOI `10.1016/j.ijpvp.2021.104532`), inspect Eq. (27) and the definitions of its normal strain and shear ranges, and compare them with `fatigue/models/cp_methods/liu2021.py`. Add an independently calculated published load case, then correct or disable the model if necessary. Continue in order with Zhu 2018 (MGSE_ZHU/MSWT), Li 2011 (MKBM), and Li 2021 (LI), using the DOI mapping already saved in the bibliography. Do not repeat completed BP/CAIM integration or the general audit. Then recalibrate affected parameters and regenerate comparisons before interpreting rankings.

No pending test failure is known. The unresolved item is source completeness, not a failed test. The shared elastic, harmonic and finite-plane-grid limitations are documented in the audit.

## Files changed in this audit

- `0_calibrate_material_params.py`
- `1_run_material.py`
- `2_compare_results.py`
- `README.md`
- `docs/adding-methods.md`
- `docs/architecture.md`
- `docs/audit-checkpoint.md`
- `docs/bibliography.md`
- `docs/method-audit.md`
- `fatigue/eval/evaluator.py`
- `fatigue/eval/fitting.py`
- `fatigue/eval/metrics.py`
- `fatigue/models/cp_methods/car_spa.py`
- `fatigue/models/cp_methods/dangvan.py`
- `fatigue/models/cp_methods/fin.py`
- `fatigue/models/cp_methods/fs.py`
- `fatigue/models/cp_methods/gsa.py`
- `fatigue/models/cp_methods/gse.py`
- `fatigue/models/cp_methods/li.py`
- `fatigue/models/cp_methods/liu2021.py`
- `fatigue/models/cp_methods/mgse_yu.py`
- `fatigue/models/cp_methods/mgse_zhu.py`
- `fatigue/models/cp_methods/mkbm.py`
- `fatigue/models/cp_methods/mswt.py`
- `fatigue/models/energy_based_methods/swtd.py`
- `fatigue/models/energy_based_methods/zhu_edp.py`
- `fatigue/models/invariant_methods/ottosen.py`
- `fatigue/models/references.py`
- `fatigue/models/registry.py`
- `fatigue/models/utils/plane_history.py`
- `fatigue/report/export_csv.py`
- `tests/run_material_validation.py`
- `tests/test_method_audit.py`



# Decision Log

This log records architectural, numerical, and data decisions made during the development of
`multifat` (the carry-forward of `andreachiocca/multiaxial-fatigue`). Each decision is assigned a stable
reference identifier (`d0NN`) cited across commit messages, code docstrings, data overlays, and audit
ledgers.

---

## Decision Index

| Ref | Date | Status | Topic | Summary |
|---|---|---|---|---|
| [`d001`](#d001) | 2026-10-15 | **Active** | Fork baseline | Established `dev/tg-carry-forward` based on upstream `e70a8af`. |
| [`d011`](#d011) | 2026-10-15 | **Active** | IP boundary | Third-party GPL code (CPOpt, FS-Sol, etc.) may not be ported directly; implementations must be independently derived from papers. |
| [`d036`](#d036) | 2026-10-18 | **Active** | Provenance N1 | Corrected 42CrMo4 `Plain_multiaxial_9` torsional phase to $0^\circ$ (proportional PP loading). |
| [`d037`](#d037) | 2026-10-18 | **Active** | MSWT weighting | Converted parameter $a_{\mathrm{MSWT}}$ via $a' = a / (2 - a)$ to match Jiang (2000) / Zhu (2018) printed weighting without altering predicted lives. |
| [`d038`](#d038) | 2026-10-18 | **Active** | Provenance N6/N8 | Corrected AISI 316L non-proportional phase to $90^\circ$ and appended 8 omitted Janssens Table 4 test specimens. |
| [`d040`](#d040) | 2026-10-18 | **Active** | Reference outputs | Archived historical reference CSVs into `Results/archive/pre-audit/` rather than committing 170+ regenerated files. |
| [`d041`](#d041) | 2026-10-18 | *Reversed* | Maintenance logs | Originally deleted `docs/audit-checkpoint.md`; reversed when upstream maintainer requested tracking it. |
| [`d042`](#d042) | 2026-10-18 | *Superseded* | MMMH mean stress | Kept MMMH unregistered pending Mertens references; superseded when endurance limit formulation was verified and registered. |
| [`d043`](#d043) | 2026-10-18 | **Active** | Banvillet G26 | Implemented closed-form tension-torsion index; kept unregistered pending rotating-bending limits and specimen geometry in workbooks. |
| [`d044`](#d044) | 2026-10-18 | *Superseded* | Project licence | Held licence choice open between MIT, BSD, Apache, and GPL-3.0; superseded by `d071`. |
| [`d046`](#d046) | 2026-10-18 | **Active** | Output paths | Configured `multifat-run` default results directory to `Results/current/`. |
| [`d047`](#d047) | 2026-10-18 | **Active** | Point kernels | Retained uncalibrated models (G24, G26, G29, G30, N34) as modular functions with missing inputs recorded in the catalogue. |
| [`d050`](#d050) | 2026-10-18 | **Active** | Release readiness | Closed Phase 4 public-release preparation milestone. |
| [`d052`](#d052) | 2026-10-19 | **Active** | Pipeline design | Retained unified pipeline architecture (evaluating missing constants in one pass) rather than upstream stateful multi-script workflow. |
| [`d054`](#d054) | 2026-10-19 | **Active** | Dataset merge | Integrated upstream revised collection (`71eaac3`, 12 numbered workbooks) while retaining unnumbered `Al7075_T6.xlsx`. |
| [`d055`](#d055) | 2026-10-19 | **Active** | Batch workbooks | Created `14_42CrMo4_Reis.xlsx` and `15_Ti6Al4V_Berto.xlsx` to isolate distinct metallurgical batches and printed constants. |
| [`d056`](#d056) | 2026-10-19 | **Active** | AISI 316L data | Restored bulk $E = 193\,\mathrm{GPa}$, $\nu = 0.30$, cleared XRD lattice constants, fixed $90^\circ$ phase, and appended Table 4 tests. |
| [`d057`](#d057) | 2026-10-19 | *Refined* | Fatigue index error | Defined fatigue index error for run-out-only datasets ($FI = DP/DP_{\mathrm{ref}} - 1$, Böhme & Papuga 2024); refined by `d063`. |
| [`d058`](#d058) | 2026-10-19 | **Active** | Calibration records | Supported upstream `Calibrations/` JSON records via `--constants FILE`. |
| [`d059`](#d059) | 2026-10-19 | **Active** | Steel Poisson ratio | Set $\nu = 0.30$ (Dubbel 2004) for steels missing Poisson's ratio in Summary tables (`2_CX18`, `3_25CrMo4`, `4_30NCD16`, `7_982FA`). |
| [`d061`](#d061) | 2026-10-19 | **Active** | Braun mean stress | Restored $\sigma_m = \sigma_a$ on Braun $R = 0$ plain rows in `8_AISI316L.xlsx` to prevent exclusion under revised-format loader. |
| [`d062`](#d062) | 2026-10-19 | **Active** | Compute platform | Shifted numerical snapshot benchmarks to WorkstationUniPi due to i9-14900K hardware instability on WorkstationUniTN. |
| [`d063`](#d063) | 2026-10-19 | **Active** | Load-scaled index | Implemented load-scaled index $FI_{\mathrm{load}} = 1/s - 1$ where $DP(s \cdot \text{case}) = DP_{\mathrm{ref}}$ for quadratic/energy criteria (SWT). |
| [`d065`](#d065) | 2026-10-19 | **Active** | Branch management | Fast-forwarded main development line to `0e87e95` and pruned transient synchronization branches. |
| [`d066`](#d066) | 2026-10-19 | **Active** | Pipeline edge cases | Resolved deferred edge cases (Excel lock files `~$*`, duplicate material IDs, non-finite values). |
| [`d067`](#d067) | 2026-10-20 | **Active** | Upstream PRs #8-#9 | Integrated harmonic Findley evaluation (`fin_harmonic.py`) and configurable calibration options. |
| [`d068`](#d068) | 2026-10-20 | **Active** | Findley amplitude | Added `--shear-amplitude-algorithm` to `multifat-calibrate`; default remains legacy production MCE. |
| [`d069`](#d069) | 2026-10-20 | **Active** | MCC plane rule | Routed Findley MCC calibration through the refined plane search (`FindleyMCC`, `longest_chord` rule). |
| [`d070`](#d070) | 2026-10-20 | **Active** | Calibration guard | Enforced rejection of non-MCE calibration records when loading through `--constants` in production pipeline. |
| [`d071`](#d071) | 2026-10-22 | **Active** | MIT licensing | Formally relicensed `multifat` under the MIT License, superseding `d044`. |
| [`d072`](#d072) | 2026-11-05 | **Active** | FE interface scope | Issue 19 delivers the local-history contract, a file format, one importer and the range-strategy interface; further range rules and criteria for general histories belong to issue 20. |
| [`d073`](#d073) | 2026-11-05 | **Active** | FE file format | HDF5 is the universal FE history file; `h5py` is the optional extra `fe`. |
| [`d074`](#d074) | 2026-11-05 | **Active** | First FE adapter | VTK XML (`.vtu`, `.pvd`) is the first third-party importer, built on the standard library and numpy; ANSYS and Abaqus adapters are follow-up issues. |
| [`d075`](#d075) | 2026-11-05 | **Active** | FE conventions | MPa, mm, tensor shear, total mechanical strain, global Cartesian axes, six components in a fixed order; nothing is inferred by an adapter. |
| [`d076`](#d076) | 2026-11-05 | **Active** | FE eligibility | A method declares `requires_nonlocal`; the bridge refuses it on a local-only history; no registered method needs more than local data. |
| [`d077`](#d077) | 2026-11-05 | **Active** | FE test oracle | The synthetic thick tube is written from the textbook Lame and Saint-Venant equations, not from GPL code, and serves as analytical oracle. |
| [`d078`](#d078) | 2026-11-05 | **Active** | FE two-state bridge | Selecting a pair of load cases reduces a history to the two-step model inputs; this is exact only for two-state paths and is documented as lossy otherwise. |
| [`d079`](#d079) | 2026-11-05 | **Active** | History bridge scope | Issue 20 delivers the time-history contract, scalar rainflow, longest-chord events, damage per event through the existing models and Miner accumulation into a life; multiaxial counting and equivalent-cycle extractors are specified follow-ups. |
| [`d080`](#d080) | 2026-11-05 | **Active** | Proportional domain | The basic implementation is exact for proportional histories; a non-proportional history is refused unless an explicit, recorded approximation flag is set. |
| [`d081`](#d081) | 2026-11-05 | **Active** | Caller-supplied curve | The Basquin curve of the damage parameter is supplied by the caller (`SNCurve`, from the pipeline's in-memory `A_surv` and `b`); no record or CSV changes. |
| [`d082`](#d082) | 2026-11-05 | **Active** | Counting channel | The default scalar channel is the dominant singular direction of the mean-removed stress path, affine in the load factor; signed von Mises is explicit only. |
| [`d083`](#d083) | 2026-11-05 | **Active** | Block semantics | The history is one block repeating until failure; residue policy `rearrange` is the default, `half` (ASTM E1049) is selectable with a note; the choice is recorded. |
| [`d084`](#d084) | 2026-11-05 | **Active** | Native-life refusal | Methods with their own life law (`native_life`) are refused for accumulation; loading-scope errors are reported as ineligibility, never skipped. |
| [`d085`](#d085) | 2026-11-05 | **Active** | History package | New package `multifat.history`, imported by nothing existing, reusing `multifat.fe`; literature corpus in the Zotero collection `4J6FG4BS`, PDFs to be fetched later. |
| [`d086`](#d086) | 2026-11-06 | **Active** | FE CSV exchange format | A CSV file with a commented header is the recommended way to bring FE results in (the maintainer's proposal on issue 19, tightened): one row per location and step, named columns matched case-insensitively with Abaqus... |
| [`d087`](#d087) | 2026-11-06 | **Active** | Location identity and file version 1.1 | A location is the triple `(instance, node_id, material)`; keys `(instance, node_id, material, step)` are unique and the grid is complete. |
| [`d088`](#d088) | 2026-11-06 | **Active** | Strain composition and derivation | Total `E_*` is the total mechanical strain; `Eel_*` with `Epl_*` are stored and summed; `Eel_*` alone is the total strain for a linear-elastic file and refused for an elastic-plastic one; `Epl_*` alone needs... |
| [`d089`](#d089) | 2026-11-06 | **Active** | Step order and step role | Steps ascend; non-contiguous numbers are allowed and recorded; `time` must be strictly increasing along ascending steps and is never re-sorted. |
| [`d090`](#d090) | 2026-11-06 | **Active** | Node assessment | `assess_nodes` takes one `MaterialSetup(model, params, curve, E=None, nu=None)` or a mapping by material label, runs `assess_history` on each selected node and returns one row per node with a status: `ok`,... |
| [`d091`](#d091) | 2026-11-06 | **Active** | Header discipline and integrity | Required header keys, the value sets, `n_nodes` and `n_steps` checked against the file, undeformed coordinates required and checked across steps, `nodal_average_global` across several materials or instances refused... |
| [`d092`](#d092) | 2026-11-06 | **Active** | Writer helper and solver checklists | `FeCsvWriter` uses only the standard library so that a solver script can copy it; `write_tube_csv` writes the analytical tube in the canonical, Abaqus and Ansys column names as the test oracle. |
| [`d093`](#d093) | 2026-11-06 | **Active** | Solver adapters target CSV gate | `fe/solvers` writes atomic FE CSV through FeCsvWriter after canonical validation; no direct HDF5 output. |
| [`d094`](#d094) | 2026-11-06 | **Active** | Abaqus nodal reports | Read Field Output Reports with explicit nodal positions; collapse element-nodal duplicates only on exact agreement. |
| [`d095`](#d095) | 2026-11-06 | **Active** | Ansys text listings | Read complete PRNSOL tensor tables with global NLIST coordinates or complete named Workbench tables. |
| [`d096`](#d096) | 2026-11-06 | **Active** | Optional native RST adapter | Support solid and plane elements (SOLID185/186/187, PLANE182/183) with `ansys-mapdl-reader`. |
| [`d097`](#d097) | 2026-11-06 | **Active** | Solver evidence and untrusted files | Document real versus hand-written coverage; no third-party code execution. |
| [`d098`](#d098) | 2026-11-06 | **Active** | Whole-branch safeguards | Validate CSV row width before pandas projection; atomic output; require shared scalar load functions. |
| [`d099`](#d099) | 2026-11-06 | **Active** | In-house Ansys fatigue benchmark | Repository purged of external repository fixtures; in-house PLANE183 2-step fatigue cycle generated on WorkstationUniTN. |
| [`d100`](#d100) | 2026-11-10 | **Active** | 42CrMo4_Reis fatigue limits | Sigm1 = 452, Taum1 = 372 MPa: the authors' trend lines at 1e6 (Anes IJF 62 Table 5), by overlay, as for FABEST. |
| [`d101`](#d101) | 2026-11-10 | **Active** | Batches | Tests by different author groups are different batches; Santus 2018 and Benedetti 2022 are one batch (`42CrMo4_QT`). Families (42CrMo4, Ti6Al4V) in `examples/data/material_families.json`. |
| [`d102`](#d102) | 2026-11-10 | **Active** | Cross-batch transfer | `--design-material`: Summary, constants, design set and master curve from one batch, every failure of another assessed. |
| [`d103`](#d103) | 2026-11-10 | **Active** | Published constants in a transfer | A published-constants record of the design batch (SSF of 42CrMo4_Reis) is accepted with `--design-material`; no other supplied constants. |
| [`d104`](#d104) | 2026-11-10 | **Active** | Statistics of the batch comparison | Effect sizes with joint-bootstrap intervals, a method-free reference and the FABEST series as yardstick; no significance tests. |
| [`d105`](#d105) | 2026-11-11 | **Active** | FABEST is one material batch; batch versus series | All FABEST series share one material batch; a dataset confounds material batch and test series; Santus and Benedetti are one batch, two series (decided on the data). |
| [`d106`](#d106) | 2026-11-11 | **Active** | Master-curve identifiability and scatter | Skip a model whose master curve is not identifiable (< 5 tests, < 1 decade, slope not distinct from 0); scatter with n - 2 degrees of freedom. |
| [`d107`](#d107) | 2026-11-11 | **Active** | Calibration outside R = -1 | The relaxed-tolerance and any-R fallbacks of the plane-constant calibration are accepted, recorded and flagged (`ok (R fallback)`). |
| [`d108`](#d108) | 2026-11-11 | **Active** | Ti6Al4V Summary | `1_Ti6Al4V` keeps only the Meneghetti properties (overlay); the Delahay row no longer enters the material values. |
| [`d109`](#d109) | 2026-11-11 | **Active** | Delahay rows of `1_Ti6Al4V` | The 4 Delahay 2006 rows leave `1_Ti6Al4V` (overlay `drop_case`); they are endurance limits of another batch, mislabelled. Table 2 of the paper is to form a separate fatigue-limit dataset calibrated on plane bending and torsion. |
| [`d110`](#d110) | 2026-11-11 | **Active** | Fatigue-limit datasets in the load-error ranking | Limit states enter the ranking with $e_L=\ln(1+FI_{load})$, in a separate column block with its own mean rank; R = -1 axial references left out; CX18 and GGG60 left out until #24. |
| [`d111`](#d111) | 2026-11-11 | **Active** | Al7075_T6 Summary | Fatigue limits 143.8 / 100.9 MPa at 5e6 (Pedranz 2025 App. B Table 5); measured plastic strain-life terms of Benedetti 2021 Table 4; sigma'_f, b stay the HCF Basquin fit; Benedetti R = 0.1 tests not digitised. |
| [`d112`](#d112) | 2026-11-12 | **Active** | Batch names | Batches of one nominal material are named after their first author or project: `42CrMo4_QT` -> `42CrMo4_Santus`, `Ti6Al4V` -> `Ti6Al4V_Meneghetti`; the ranking figure drops materials with fewer than 2 scored methods. |
| [`d113`](#d113) | 2026-11-12 | **Active** | Observation type | Every Dataset row declares `failure`, `run-out` (interrupted test, censored) or `fatigue limit` (limit state); the supplied workbooks get the column: run-outs of S-N workbooks are `run-out`, rows of limit-only workbooks `fatigue limit`. |

---

## Detailed Records

### d001
* **Date:** 2026-10-15
* **Topic:** Carry-forward fork baseline
* **Status:** Active
* **Decision:** Establish `dev/tg-carry-forward` as an independent development branch starting from upstream commit `e70a8af`.
* **Rationale:** Preserves clean upstream provenance while restructuring into a modern `src/` layout with comprehensive method verification.

### d011
* **Date:** 2026-10-15
* **Topic:** Intellectual property and clean-room implementation
* **Status:** Active
* **Decision:** Code from GPL-3.0 repositories authored by collaborators (including CPOpt, FS-Sol, FI-Sol, SeAn-CP, and ECP) may not be ported directly into `multifat`.
* **Rationale:** Ensures clean IP provenance. All multiaxial fatigue criteria must be independently derived and verified directly from original scientific publications.

### d036
* **Date:** 2026-10-18
* **Topic:** 42CrMo4 proportional loading correction (Finding N1)
* **Status:** Active
* **Decision:** Set torsional phase to $0^\circ$ for row `Plain_multiaxial_9` in `42CrMo4_QT.xlsx`.
* **Rationale:** Anes et al. (IJF 58 Table 3, PP case) and Anes et al. (FFEMS 37 Table 2, case 1) confirm this test was proportional (in-phase). It had been erroneously tagged as $90^\circ$ out-of-phase.

### d037
* **Date:** 2026-10-18
* **Topic:** MSWT parameter weighting definition
* **Status:** Active
* **Decision:** Convert workbook parameter $a_{\mathrm{MSWT}}$ to $a' = a / (2 - a)$ to match the printed Jiang (2000) Eq. (6) and Zhu (2018) Eq. (13) weighting.
* **Rationale:** The original code implementation used twice the shear weight relative to the published formulation. The algebraic mapping $a' = a / (2 - a)$ harmonizes the definition with the published literature while leaving predicted lives exactly unchanged.

### d038
* **Date:** 2026-10-18
* **Topic:** AISI 316L audit corrections (Findings N6, N7, N8)
* **Status:** Active
* **Decision:** In `8_AISI316L.xlsx`, set torsional phase to $90^\circ$ on non-proportional rows (N6); set bulk elastic properties to $E = 193\,\mathrm{GPa}$ and $\nu = 0.30$ (N7); append the 8 missing test specimens from Janssens (2018) Table 4 (N8).
* **Rationale:** Janssens (2018) explicitly specifies $90^\circ$ phase shift for the non-proportional series. Literature values from Zhu et al. (2019) provide verified bulk elastic properties. The 8 omitted tests in Table 4 are valid fatigue specimens.

### d040
* **Date:** 2026-10-18
* **Topic:** Historical reference output preservation
* **Status:** Active
* **Decision:** Archive pre-audit CSV results into `Results/archive/pre-audit/` rather than committing 170+ regenerated CSV files to the root results folder.
* **Rationale:** Keeps git history lean, avoids massive diff noise across numerical commits, and preserves historical pre-audit outputs for audit traceability.

### d041
* **Date:** 2026-10-18
* **Topic:** Maintenance log retirement
* **Status:** Reversed
* **Decision:** Originally retired `docs/audit-checkpoint.md` as internal maintenance scratch. Reversed during upstream sync when Andrea Chiocca requested maintaining `docs/audit-checkpoint.md` as the unified progress record.

### d042
* **Date:** 2026-10-18
* **Topic:** MMMH criterion registration fallback
* **Status:** Superseded by Batch P4-2
* **Decision:** Originally deferred registering MMMH because Mertens & Liebich (2017) references [16, 23] for the Haigh diagram $M_N$ curve were not yet retrieved.
* **Outcome:** Dubbel C10 Section 10 verified the endurance limit relation $M = (\sigma_A(R=-1) - \sigma_A(R=0)) / \sigma_m(R=0)$, enabling full registration of `MMMH` in `src/multifat/models/registry.py`.

### d043
* **Date:** 2026-10-18
* **Topic:** Banvillet criterion (G26) scope
* **Status:** Active
* **Decision:** Implement Banvillet (2003) closed-form tension-torsion index with 15 verified tests, but keep the criterion unregistered in the general pipeline.
* **Rationale:** Full general evaluation requires rotating-bending fatigue limits and cross-section geometry (solid vs. thin-walled tube) not present in standard workbooks.

### d044
* **Date:** 2026-10-18
* **Topic:** Licence selection options
* **Status:** Superseded by `d071`
* **Decision:** Enumerated licence choices (MIT, BSD-3-Clause, Apache-2.0, GPL-3.0) and held decision open for author alignment. Formally superseded by `d071` selecting MIT.

### d046
* **Date:** 2026-10-18
* **Topic:** Default results output path
* **Status:** Active
* **Decision:** Set default output path for `multifat-run` and `multifat-pipeline` to `Results/current/`.

### d047
* **Date:** 2026-10-18
* **Topic:** Unregistered point kernel disposition
* **Status:** Active
* **Decision:** Retain unregistered point kernels (G24, G26, G29, G30, N34) as tested standalone modules, documenting their unresolved workbook inputs in `docs/catalogue/methods.json` rather than exposing partial criteria.

### d050
* **Date:** 2026-10-18
* **Topic:** Phase 4 milestone completion
* **Status:** Active
* **Decision:** Concluded public-release documentation restructuring and verification sweep on WorkstationUniTN.

### d052
* **Date:** 2026-10-19
* **Topic:** Pipeline architecture vs. upstream calibration store
* **Status:** Active
* **Decision:** Maintain `multifat`'s single-command pipeline architecture with inline missing-constant calibration and sidecar JSON records, declining upstream's stateful multi-script workflow (`fatigue/eval/calibration_store.py`).

### d054
* **Date:** 2026-10-19
* **Topic:** October 2026 dataset migration
* **Status:** Active
* **Decision:** Adopt upstream revised dataset collection (`71eaac3`, 12 numbered workbooks `1_`–`8_`, `10_`–`13_`), while retaining unnumbered `Al7075_T6.xlsx` which had no upstream replacement.

### d055
* **Date:** 2026-10-19
* **Topic:** Dedicated batch workbooks
* **Status:** Active
* **Decision:** Split secondary test batches into dedicated workbooks:
  - `14_42CrMo4_Reis.xlsx`: 29 Anes/Reis tests ($S_u = 1100\,\mathrm{MPa}$ batch, printed strain-life constants).
  - `15_Ti6Al4V_Berto.xlsx`: 48 Berto tests ($S_u = 978\,\mathrm{MPa}$, printed fatigue limits).
* **Rationale:** Prevents averaging static and fatigue properties across distinct heats and metallurgical conditions.

### d056
* **Date:** 2026-10-19
* **Topic:** AISI 316L data overlay
* **Status:** Active
* **Decision:** Declare corrections for `8_AISI316L.xlsx` in [`src/multifat/imp/overlay_files/8_AISI316L.overlay.json`](../src/multifat/imp/overlay_files/8_AISI316L.overlay.json):
  - Summary: Janssens $E = 193\,\mathrm{GPa}$, $\nu = 0.30$; Braun $E$ and $\nu$ set to `Null` (published values were XRD lattice constants for residual stress evaluation).
  - Dataset: 11 non-proportional cases set to $90^\circ$ phase shift; 8 omitted Table 4 cases appended.

### d057
* **Date:** 2026-10-19
* **Topic:** Fatigue index error for fatigue-limit datasets
* **Status:** Refined by `d063`
* **Decision:** Evaluate run-out-only datasets via the fatigue index error (Böhme & Papuga 2024, Eqs. 8–9):
  $$FI_{\mathrm{axial}} = \frac{DP(\text{case})}{DP(\text{axial } R=-1 \text{ at } \sigma_{-1})} - 1$$
* **Rationale:** Provides quantitative model error assessment when cycle counts are censored run-outs at the endurance limit.

### d058
* **Date:** 2026-10-19
* **Topic:** Loading external calibration records
* **Status:** Active
* **Decision:** Support upstream `Calibrations/` JSON records as an explicit pipeline input via `--constants <file>`, validating input compatibility before assessment.

### d059
* **Date:** 2026-10-19
* **Topic:** Steel Poisson's ratio fallback
* **Status:** Active
* **Decision:** Set Poisson's ratio $\nu = 0.30$ (Dubbel 2004, Part C) in Summary rows for steel workbooks lacking reported $\nu$ (`2_CX18`, `3_25CrMo4`, `4_30NCD16`, `7_982FA`).
* **Rationale:** Enables elastic strain tensor reconstruction for strain- and energy-based criteria without inventing material-specific constants.

### d061
* **Date:** 2026-10-19
* **Topic:** Braun mean stress preservation
* **Status:** Active
* **Decision:** Set mean axial stress $\sigma_m = \sigma_a$ for the 17 Braun $R = 0$ plain rows in `8_AISI316L.xlsx`.
* **Rationale:** The revised dataset loader interprets empty stress cells as unavailable loading components. Setting $\sigma_m = \sigma_a$ correctly reflects the $R = 0$ loading condition and prevents dropping all 17 tests.

### d062
* **Date:** 2026-10-19
* **Topic:** Benchmark execution host
* **Status:** Active
* **Decision:** Execute full regression snapshot sweeps on WorkstationUniPi.
* **Rationale:** Recurring Windows kernel / OpenBLAS memory faults on WorkstationUniTN (Intel Core i9-14900K Raptor Lake instability).

### d063
* **Date:** 2026-10-19
* **Topic:** Load-scaled fatigue index ($FI_{\mathrm{load}}$)
* **Status:** Active
* **Decision:** Implement load-scaled fatigue index $FI_{\mathrm{load}} = 1/s - 1$ where $DP(s \cdot \text{case}) = DP_{\mathrm{ref}}$ (via root-finding in `src/multifat/eval/endurance.py`).
* **Rationale:** Direct damage parameter ratios ($DP / DP_{\mathrm{ref}} - 1$) distort relative stress capacity for criteria where damage scales quadratically with stress or strain (e.g., SWT, Smith–Watson–Topper). $FI_{\mathrm{load}}$ accurately recovers the equivalent load-scaling margin.

### d065
* **Date:** 2026-10-19
* **Topic:** Branch consolidation
* **Status:** Active
* **Decision:** Fast-forward `dev/tg-carry-forward` to `0e87e95` and prune temporary integration branches.

### d066
* **Date:** 2026-10-19
* **Topic:** Pipeline edge case resolution
* **Status:** Active
* **Decision:** Resolve nine deferred review items: ignore Excel lock files (`~$*.xlsx`), reject duplicate material IDs, guard against non-finite values in summaries, and preserve case identity metadata.

### d067
* **Date:** 2026-10-20
* **Topic:** Integration of upstream PRs #8 and #9
* **Status:** Active
* **Decision:** Port isolated harmonic Findley damage evaluation (`fin_harmonic.py`) and configurable calibration amplitudes from upstream `ab0e828`.

### d068
* **Date:** 2026-10-20
* **Topic:** Configurable Findley calibration amplitude
* **Status:** Active
* **Decision:** Provide `--shear-amplitude-algorithm` option in `multifat-calibrate` (`mce_harmonic`, `mcc_harmonic`, `rss`). Production default remains legacy MCE.

### d069
* **Date:** 2026-10-20
* **Topic:** Findley MCC calibration plane search
* **Status:** Active
* **Decision:** Execute MCC calibration via the `longest_chord` plane rule (`FindleyMCC`) using `multifat`'s refined plane search.

### d070
* **Date:** 2026-10-20
* **Topic:** Calibration record algorithm guard
* **Status:** Active
* **Decision:** Reject non-MCE calibration records when loading via `--constants` into the production pipeline.

### d071
* **Date:** 2026-10-22
* **Topic:** MIT licence adoption
* **Status:** Active (supersedes `d044`)
* **Decision:** Formally relicense `multifat` under the **MIT License** (Copyright 2026 Andrea Chiocca, Michele Sgamma, and Tommaso Grossi) in commit `f590efa`.
* **Rationale:** Permissive licensing provides maximum research utility, industry adoption, and post-processor integration. All incorporated third-party code must be permissively licensed (MIT, BSD, ISC, Apache-2.0).

### d072
* **Date:** 2026-11-05
* **Topic:** FE interface scope (issue 19)
* **Status:** Active
* **Decision:** Issue 19 delivers a solver-independent local-history contract, a universal file format, one third-party importer and a range-strategy interface with two rules (explicit pair, longest chord). The remaining range rules, cycle counting and the extension of the criteria to maxima over all load cases (exact-cp Eqs. 8-15) belong to issue 20.
* **Rationale:** Both issues need the same object, an ordered sequence of load cases at a material point; the damage formalism does not depend on how load cases are obtained or how ranges are extracted.

### d073
* **Date:** 2026-11-05
* **Topic:** FE file format
* **Status:** Active
* **Decision:** The universal file is HDF5 (format 1.0, `docs/fe-input-format.md`). `h5py>=3.10` is the optional extra `fe`, imported lazily; the package installs and runs without it.
* **Rationale:** HDF5 underlies Exodus and XDMF, supports chunked partial reads and is one file. The alternative, a folder of `.npy` arrays with a JSON manifest, avoids the dependency but is not a recognisable FE container.

### d074
* **Date:** 2026-11-05
* **Topic:** First FE adapter
* **Status:** Active
* **Decision:** VTK XML (`.vtu`, `.pvd` series) is imported with the standard library and numpy: ASCII and uncompressed inline base64, point or cell data. Appended and compressed data are rejected. Adapters for ANSYS (PyAnsys/DPF), Abaqus (`.odb`), CalculiX (`.frd`) and Exodus are follow-up issues that write the universal file.
* **Rationale:** ParaView, CalculiX, Code_Aster, FEniCS and Elmer write VTK XML, and ANSYS and Abaqus reach it through ParaView; the proprietary adapters need their own installs to test.

### d075
* **Date:** 2026-11-05
* **Topic:** FE conventions
* **Status:** Active
* **Decision:** Stress in MPa, lengths in mm, strain dimensionless with tensor shear and meaning the total mechanical strain, global Cartesian axes; stored as six components in the order `xx, yy, zz, xy, yz, xz`. Adapters take units, component order, shear convention and source frame (global, cylindrical or per-point rotation) as arguments and never infer them. IDs are integers.
* **Rationale:** The existing models take total strain `E0, E1` and derive the elastic part from the stress; a wrongly guessed convention would change numbers silently.

### d076
* **Date:** 2026-11-05
* **Topic:** FE eligibility
* **Status:** Active
* **Decision:** A history is `local_only`. A method may declare `requires_nonlocal = True`; `fe.bridge` refuses it with a diagnostic. No registry, base or model file changed, and no registered method declares it: every one takes the tensors of one material point.
* **Rationale:** A local stress result is not sufficient for nonlocal or structural methods (issue text). Integral methods integrate over planes at a point, not over volume, so they stay eligible.

### d077
* **Date:** 2026-11-05
* **Topic:** FE test oracle
* **Status:** Active
* **Decision:** The synthetic thick tube (Lame solution, axial membrane stress, Saint-Venant torsion, isotropic Hooke) is written from the textbook equations. It is checked by boundary conditions, radial equilibrium and torque and axial resultants, then used as oracle for every importer convention.
* **Rationale:** The upstream tube code is GPL-3.0 and the repository is MIT (`d071`, `d011`); the equations are textbook.

### d078
* **Date:** 2026-11-05
* **Topic:** FE two-state bridge
* **Status:** Active
* **Decision:** `fe.bridge.to_case_inputs` takes the raw tensors at the pair of load cases a range strategy selects as `S0, S1` (and `E0, E1`), with `S_sin = (S0 - S1)/2` and `S_cos = 0` as in `extract_tensor`. It is exact for two-state paths; for curved or phase-shifted histories it discards information and the maximum normal stress over all load cases is not carried. The longest-chord rule is cross-checked against the `d069` plane rule, not reused.
* **Rationale:** Keeps every existing model and fingerprint unchanged; handling general histories is issue 20.

### d079
* **Date:** 2026-11-05
* **Topic:** History bridge scope (issue 20)
* **Status:** Active
* **Decision:** Issue 20 delivers a time-history contract, ASTM E1049 scalar rainflow, longest-chord events, damage parameters per event through the existing models and the two-state bridge, and Miner accumulation into a life. Multiaxial counting (enclosing surface, Modified Wang-Brown, minimum-circumscribed-circle rainflow), the equivalent-range extractors (PDMR, MCC, MCE, prismatic hull, maximum rectangular hull, moment of inertia), the criteria that need maxima over a cycle's load cases and the other accumulation rules are specified follow-up tasks F1-F8.
* **Rationale:** The multiaxial rules need their papers read; no equation is implemented from memory.

### d080
* **Date:** 2026-11-05
* **Topic:** Proportional domain
* **Status:** Active
* **Decision:** Counting a scalar channel and evaluating two-state events is exact for proportional histories. A non-proportional history (second over first singular value of the stress path above 1e-6) raises `IneligibleHistoryError` unless `allow_nonproportional_approximation=True`; the flag and a note are recorded in the result.
* **Rationale:** Issue 20: do not apply the existing criteria to arbitrary histories without a justified formulation.

### d081
* **Date:** 2026-11-05
* **Topic:** Caller-supplied S-N curve
* **Status:** Active
* **Decision:** `SNCurve(A, b, method, variant, design_loading, source)` is supplied by the caller, with a constructor from the pipeline's in-memory fit (`A_surv`, `b`); `b >= 0` is refused. The curve must come from the same method, variant and plane set.
* **Rationale:** The repository does not persist the damage-parameter curve, and the work may not change calibration records or CSVs.

### d082
* **Date:** 2026-11-05
* **Topic:** Counting channel
* **Status:** Active
* **Decision:** The default channel is the projection of the mean-removed shear-weighted stress path on its dominant singular direction. The von Mises stress signed by the hydrostatic part, a component, a normal stress and a callable are explicit options.
* **Rationale:** Only the dominant direction is exactly affine in the load factor when a static stress is present.

### d083
* **Date:** 2026-11-05
* **Topic:** Block semantics and residue
* **Status:** Active
* **Decision:** The history is one block repeating until failure: damage per block `D`, life `1/D` blocks, `(sum of counts)/D` cycles. Residue policy `rearrange` (default: start at the highest peak, all cycles full) or `half` (ASTM E1049, with a note) is recorded. A constant-amplitude block counted with `half` gives half cycles that sum to `m`.
* **Rationale:** Rearranging is exact for strictly periodic repetition; the standard's half-cycle rule under-counts the cycle that spans consecutive blocks (about a factor 2 on the shipped example, found by review), so it is not the default for a repeating block. This reverses the first draft of the spec, which made `half` the default.

### d084
* **Date:** 2026-11-05
* **Topic:** Eligibility
* **Status:** Active
* **Decision:** Native-life methods (MDC, MMCCM, MOREL, TVEIT2025 at this date) are refused for accumulation; a criterion whose loading scope excludes an event (`LoadingScopeError`) is reported as ineligible with the method and the event; strain-needing methods need strain; unknown or missing variants are refused.
* **Rationale:** A single Basquin curve of the damage parameter is not a native-life method's formulation; nothing is skipped silently.

### d085
* **Date:** 2026-11-05
* **Topic:** History package and literature corpus
* **Status:** Active
* **Decision:** New package `multifat.history`, imported by no existing module and reusing `multifat.fe`. The literature for the follow-ups is the Zotero collection "multifat #20 load histories" (key `4J6FG4BS`, 42 papers); PDFs are not fetched yet and the ASTM E1049 example counts are confirmed only by secondary sources.
* **Rationale:** Keeps every existing number unchanged; the corpus is the source list for the follow-up tasks.

### d086
* **Date:** 2026-11-06
* **Topic:** FE CSV exchange format
* **Status:** Active
* **Decision:** A CSV file with a commented header is the recommended way to bring FE results in (the maintainer's proposal on issue 19, tightened): one row per location and step, named columns matched case-insensitively with Abaqus and Ansys aliases, a header that declares the solver, the units, the frame (`global_cartesian` only), the averaging, the analysis type, the step role, and the strain convention and unit when strain exists. The HDF5 file stays as the internal store that the importer fills step by step. Nothing is inferred: a missing key or unit, an unknown column, a column with its alias, an incomplete strain group, blank, `nan` or `inf` cells are refused with a diagnostic.
* **Rationale:** Layers instead of a choice: a text format is easy to write from any solver and to read by eye, the chunked file is what a large model needs. The maintainer's format is better for users; the earlier design is better for storage.

### d087
* **Date:** 2026-11-06
* **Topic:** Location identity and file version 1.1
* **Status:** Active
* **Decision:** A location is the triple `(instance, node_id, material)`; keys `(instance, node_id, material, step)` are unique and the grid is complete. History file version 1.1 adds optional `instance` and `material` labels, the split `strain_elastic` and `strain_plastic`, `temperature`, solver `step` numbers, `analysis_type`, `cycle`, `step_role` and `load_description`, and two averaging values (`nodal_average_within_material`, `nodal_average_global`). Version 1.0 files still open; `select_by_ids` takes optional `instance` and `material` and returns every match when they are omitted.
* **Rationale:** With nodal averaging within materials, an interface node has one value per material; the same label in two instances is two nodes. Collapsing them would silently mix materials.

### d088
* **Date:** 2026-11-06
* **Topic:** Strain composition and derivation
* **Status:** Active
* **Decision:** Total `E_*` is the total mechanical strain; `Eel_*` with `Epl_*` are stored and summed; `Eel_*` alone is the total strain for a linear-elastic file and refused for an elastic-plastic one; `Epl_*` alone needs `elastic_constants` per material and the elastic part is derived by Hooke's law and flagged `derived_elastic_part`; a linear-elastic file without strain may derive it from `elastic_constants` (`derived_linear_elastic`); an elastic-plastic file without any strain is refused and must declare `cycle: stabilised`. `TimeHistory.from_csv` also accepts the node-CSV names and applies the same rules (`Eel_*` alone refused). Strain units `1`, `mm/mm`, `m/m`, `percent`, `microstrain` and the US-customary `psi`, `ksi`, `in`, `ft` are explicit tables.
* **Rationale:** Elastic strain is not the total strain under plasticity, and a derived quantity must not be mistaken for solver output. Units are tables rather than `pint` or `xarray` because those do not check a declared unit against the data.

### d089
* **Date:** 2026-11-06
* **Topic:** Step order and step role
* **Status:** Active
* **Decision:** Steps ascend; non-contiguous numbers are allowed and recorded; `time` must be strictly increasing along ascending steps and is never re-sorted. A step-major file streams with the memory of one step; a node-major file is sorted in memory under a row limit and larger ones are refused with advice. `step_role: unit_case` (linear elastic only) is superposed with a load-function CSV of an axis column (`time` or `index`) and one `f_<step>` column per unit case, matched by name. The axis of a node history is the time if present, else the solver step numbers as a cycle axis.
* **Rationale:** Sorting hides export errors; streaming is the only way to import large models; name matching removes the position errors of unit-case tables.

### d090
* **Date:** 2026-11-06
* **Topic:** Node assessment
* **Status:** Active
* **Decision:** `assess_nodes` takes one `MaterialSetup(model, params, curve, E=None, nu=None)` or a mapping by material label, runs `assess_history` on each selected node and returns one row per node with a status: `ok`, `ineligible: <reason>` or `no_material_setup`. `on_refusal="record"` (default) continues, `"raise"` stops at the first refusal; unexpected exceptions are never caught. With `E` and `nu` a stress-only linear-elastic file gets its Hooke strain at assessment, flagged in the provenance. No setup is resolved from workbooks in this round.
* **Rationale:** A node-level table must survive a few nodes that a criterion cannot treat; the reason has to be visible, not a gap.

### d091
* **Date:** 2026-11-06
* **Topic:** Header discipline and integrity
* **Status:** Active
* **Decision:** Required header keys, the value sets, `n_nodes` and `n_steps` checked against the file, undeformed coordinates required and checked across steps, `nodal_average_global` across several materials or instances refused unless `allow_global_average=True` (recorded), stress shear never scaled, engineering shear halved only for strain. The importer removes the partial output on any failure and records the CSV's SHA-256, the units, the conventions and the column aliases used in the file.
* **Rationale:** A convention error is silent and large; every convention is therefore a declared header key or a refusal.

### d092
* **Date:** 2026-11-06
* **Topic:** Writer helper and solver checklists
* **Status:** Active
* **Decision:** `FeCsvWriter` uses only the standard library so that a solver script can copy it; `write_tube_csv` writes the analytical tube in the canonical, Abaqus and Ansys column names as the test oracle. The Abaqus and Ansys instructions in `docs/fe-csv-format.md` are checklists, not tested code, with a pure-shear check for the shear convention; tested exporter scripts and one real file per solver are requested from the maintainer.
* **Rationale:** No solver is available to test against here; the documentation says what has and has not been checked.

### d093
* **Date:** 2026-11-06
* **Topic:** Solver adapters target the CSV gate
* **Status:** Active
* **Decision:** `fe/solvers` writes atomic FE CSV through FeCsvWriter after canonical alias/header/grid validation; no direct HDF5 output. Explicit units, analysis, step role, global frame and relevant strain/cycle/time declarations are mandatory. Original solver identities and provenance remain in the header; CSV states are ascending ordinals.
* **Rationale:** One inspectable exchange format and one internal importer prevent competing conventions.

### d094
* **Date:** 2026-11-06
* **Topic:** Abaqus nodal reports
* **Status:** Active
* **Decision:** Read complete Field Output Reports with explicit nodal position, tensor columns, instance, state/time and averaging metadata; undeformed coordinates come from flat global explicit INP nodes or COORD columns. Collapse element-node duplicates only on component agreement (1e-10 relative, 1e-14 absolute in source units); never average. Refuse ambiguous coordinates, local frames, shell section points and material conflicts. DAT and ODB are outside scope.
* **Rationale:** Flattening interfaces or section points silently would destroy the physical meaning of a nodal tensor.

### d095
* **Date:** 2026-11-06
* **Topic:** Ansys text subset
* **Status:** Active
* **Decision:** Read complete PRNSOL tensor tables with global NLIST coordinates or complete named Workbench tab/comma tables. Require averaging explicitly; check stated units and local-frame markers. Disjoint strain tables join by node. Refuse scalar output, shell/element section points, duplicate component rows and packed fixed-width numbers. No suitable real PRNSOL stress file was located; tests are hand-written and documentation states that limitation.
* **Rationale:** A strict supported subset is reviewable without implying that every Mechanical export layout was tested.

### d096
* **Date:** 2026-11-06
* **Topic:** Optional native RST stress adapter
* **Status:** Active
* **Decision:** Optional `ansys-mapdl-reader>=0.56,<0.57` installed/imported under Python 3.12/numpy 2.5.4. Accept single-material default-option SOLID185/186/187, real static/transient small-displacement linear elasticity. Global stress rotation is verified in source and against public RST element tensors. Export stress only because EEL rotation differs. Refuse unsupported states, materials, elements and non-finite stresses; node filtering must be explicit. No project numpy downgrade.
* **Rationale:** Native reader averaging and private API assumptions must remain bounded and visible.

### d097
* **Date:** 2026-11-06
* **Topic:** Solver evidence and untrusted public files
* **Status:** Active
* **Decision:** Each download uses a fresh empty directory after license inspection; no downloaded code/input is executed. Commit only small MIT Abaqus RPT/INP with license/source. Native RST is opt-in external test data; ordinary tests never fetch. Document real versus hand-written coverage, provenance hashes and component mutation results. No fatigue validation is claimed.
* **Rationale:** Import fidelity, regression stability and experimental validation are different evidence.

### d098
* **Date:** 2026-11-06
* **Topic:** Whole-branch import and history safeguards
* **Status:** Active
* **Decision:** Validate CSV row width before pandas projection and use round-trip float parsing; CSV/PVD imports publish atomically and refuse source aliases. Validate report-wide local/section/material declarations even before a frame. Numeric solver steps ascend. `TimeHistory.from_file` refuses ambiguous node labels and unit cases. Strain-reading criteria require one shared scalar stress/strain load function, tested after independent path normalization, and refuse constant-stress cycling strain unless the explicit approximation flag is set.
* **Rationale:** The whole-branch review reproduced source deletion and silent changes of physical meaning that were absent from ordinary round trips. Each guard has a failing-then-passing regression test.

### d099
* **Date:** 2026-11-06
* **Topic:** In-house Ansys fatigue benchmark and external data purge
* **Status:** Active
* **Decision:** Purge repository of third-party repository fixtures (`axis-fem` removed). Generate an in-house 2D plane stress holed-plate benchmark using Ansys MAPDL 2026 R1 batch mode on WorkstationUniTN (`PLANE183`, `KEYOPT(3)=3`) under a 2-step alternating fatigue cycle ($Y$-tension 100 MPa then $X$-tension 100 MPa, rotating principal stress directions by $90^\circ$). Support PLANE182/183 elements in `rst.py`. Ingest both `.out` and `.rst` into exchange CSV and HDF5, verified against Howland's finite-width analytical solution ($K_{tg} \approx 3.032$). Mark real Abaqus output tests as xfail TODO pending Abaqus license/installation on workstation.
* **Rationale:** Eliminates external repository dependencies, guarantees clean provenance, and directly exercises multi-step biaxial fatigue loading.

### d100
* **Date:** 2026-11-10
* **Topic:** 42CrMo4_Reis fatigue limits
* **Status:** Active
* **Decision:** Sigm1 = 452 MPa and Taum1 = 372 MPa (R = -1, N = 1e6, push-pull): the values of Anes et al., IJF 62 (2014), Table 5 at 1e6, i.e. the authors' pure axial and pure shear trend lines of Table 4. Added as a Summary source row by an overlay; the supplied workbook is unchanged.
* **Rationale:** Same rule as for FABEST (authors' strengths at 1e6), so that the limit-based methods run on all three 42CrMo4 batches. The values extrapolate the trend lines beyond the longest failures (about 3e5 cycles) and are recorded as finite-life strengths.

### d101
* **Date:** 2026-11-10
* **Topic:** Definition of a batch
* **Status:** Active
* **Decision:** Tests by different author groups are different batches; the only exception is Santus 2018 and Benedetti 2022 (one batch, `42CrMo4_QT`; confirmed on the data, two test series, d105). The cross-batch comparison compares workbooks: 42CrMo4 (`42CrMo4_QT`, `42CrMo4_Reis`, `42CrMo4_FABEST`) and Ti6Al4V (`Ti6Al4V`, `Ti6Al4V_Berto`), declared in `examples/data/material_families.json`. Open (#24): by this rule `1_Ti6Al4V` mixes two batches, since its failures are Meneghetti 2018 while its Summary averages the Meneghetti and Delahay 2006 properties (Su 1035, Sigm1 576 MPa); `8_AISI316L` combines Janssens and Braun.
* **Rationale:** The cross-batch statistics (issue #71) need a fixed unit. Benedetti 2022 states that its supplies differ from those of its ref. [17]; the maintainer confirmed the two Trento sources are the same batch.

### d102
* **Date:** 2026-11-10
* **Topic:** Cross-batch transfer
* **Status:** Active
* **Decision:** `multifat-pipeline --material B --design-material A` (`run_workbook(..., design_workbook=A)`, `evaluate_model(..., design_data=...)`) predicts every failure of B with the Summary properties, calibrated constants, design set and master curve (or native life fit) of A. The load histories of B, strains included, are those imported with B's own E and nu. Outputs are `<B>_from_<A>`; the design rows (Flag 0) are A's, every failure of B is assessed (Flag 1). The default run is unchanged (regression snapshot).
* **Rationale:** An error on the batch the method was calibrated on measures the fit; predicting another batch of the same material measures transfer, which is what a user relying on handbook data does.

### d103
* **Date:** 2026-11-10
* **Topic:** Published constants in a cross-batch transfer
* **Status:** Active
* **Decision:** With `--design-material A`, `--constants` is accepted only for a published-constants record (`published_constants`) whose `material_id` is A; calibration records and sidecars stay refused. Used for SSF, whose surface is published for the Reis batch (`Calibrations/42CrMo4_Reis/SSF_published.json`): SSF results on 42CrMo4_Reis are in sample, those of the transfers from 42CrMo4_Reis out of sample. Maintainer: only in this context.
* **Rationale:** A constant printed for the design batch is part of what is known about that batch; the transfer then tests it on another batch of the same steel.

### d104
* **Date:** 2026-11-10
* **Topic:** Statistics of the cross-batch comparison
* **Status:** Active (maintainer, 2026-11-11: the scientifically more correct and clearer option)
* **Decision:** (1) Compare the batches first without any method: Basquin strength at 1e5 cycles per batch, path and series. (2) Use the unnotched R = -1 series of the FABEST source file (one steel, several laboratories and specimen types) as the yardstick for a difference between batches; they are read for this purpose only and are not imported as workbooks. (3) Report effect sizes with intervals: batch offsets from a joint bootstrap that resamples specimens within a batch and uses the same resample for every method. No Kruskal-Wallis or Benjamini-Hochberg tests. (4) Predict the batch offsets and the transfer shifts from the S-N data alone (relative strengths), and report the observed values against them. (5) Run-outs enter a censored-likelihood sensitivity check for the homogeneous damage parameters.
* **Rationale:** The specimens of one S-N curve are not independent across series, and two or three batches allow no inference on a population of batches; a specimen-level test only says that two series differ. The method-free prediction shows that the transfer shift is the same for every method, so a transfer cannot rank methods.

### d105
* **Date:** 2026-11-11
* **Topic:** Material batch, test series and dataset
* **Status:** Active
* **Decision:** (1) Maintainer: every series of the FABEST database comes from one material batch, ordered once and tested in several laboratories. (2) The comparison distinguishes the material batch (one lot), the test series (one S-N curve of one campaign: specimen, machining, laboratory, machine) and the dataset (one workbook, which confounds the two). The FABEST between-series scatter of ln S(1e5) is the test-series part; the material-batch part is estimated as max(s_datasets^2 - s_series^2, 0) (`examples/batch_reference.py::variance_components`). (3) Santus 2018 and Benedetti 2022 stay one batch with two series: maintainer's rule is to separate them only if the data indicate two batches, and their axial difference (0.096 in ln S) is below one standard deviation of the difference between two series of one batch (0.115). Checked 2026-11-11: Benedetti 2022's ref. [17], whose supply it calls distinct, is Benedetti et al. 2019 (IJF 126), not Santus 2018.
* **Rationale:** A difference between two datasets cannot be assigned to the material from one comparison; a reference with one material and many series is the only way to separate the two parts with the available data.

### d106
* **Date:** 2026-11-11
* **Topic:** Master-curve identifiability and scatter
* **Status:** Active
* **Decision:** (1) A master curve DP = A N^b is used only if its design set identifies it: at least 5 tests, at least one decade of life, and a negative slope with |b| > 2 standard errors (the thresholds of the Basquin fits in `material_fits`). Otherwise the model is skipped on that dataset, with the reason in the run report (maintainer: skip, not flag). (2) The residual standard deviation uses n - 2 degrees of freedom. (3) Every fitted curve is listed in `<material>_master_curves.csv`.
* **Rationale:** A curve fitted on tests spanning 0.39 decades with a slope indistinguishable from zero (Ti6Al4V, R^2 = 0.001) gives predictions with no information, yet they entered the comparison and the homepage ranking. The n - 1 estimate underestimates the scatter of a two-parameter regression by 11 % at n = 6 and 18 % at n = 4.

### d107
* **Date:** 2026-11-11
* **Topic:** Plane-constant calibration on tests outside R = -1
* **Status:** Active
* **Decision:** The selection of `cli/calibrate.py` may relax its tolerance on R = -1 (0.02, then 0.05 to 0.5) and finally accept any stress ratio. Maintainer: accepted, but flagged and documented. The record stores the tolerance used and whether any R was accepted for tension and torsion (`selection.*_rtol_R`, `*_any_R`) with a sentence (`selection.r_fallback`); every result that adopted such a constant has status `ok (R fallback)` and a note.
* **Rationale:** The constants are defined on fully reversed tests; a constant fitted on other ratios mixes the mean-stress effect into the calibration. It is better than no constant for an exploratory comparison, but a reader must be able to see it.

### d108
* **Date:** 2026-11-11
* **Topic:** Material values of `1_Ti6Al4V`
* **Status:** Active
* **Decision:** Maintainer: keep only the Meneghetti properties. An overlay sets the Delahay 2006 Summary row (Ti64Al4V, Su 1090 MPa) to `Null` and the Average and standard-deviation rows to the Meneghetti values (E 110000 MPa, nu 0.3, Su 980, Sy 915, Sigm1 500, Taum1 422.5 MPa at 2e6 cycles, R = -1), which is what the sheet's formulas give with Meneghetti alone. The Delahay row stays, as the source of the 4 Delahay run-outs; those run-outs are unchanged.
* **Rationale:** Every failure of the workbook is Meneghetti's, and under d101 the Delahay tests are a different batch: averaging the two gave limits (576 / 416.75 MPa) that describe neither.

### d109
* **Date:** 2026-11-11
* **Topic:** Delahay 2006 rows of `1_Ti6Al4V`
* **Status:** Active
* **Decision:** Maintainer: remove the 4 Delahay rows from `1_Ti6Al4V` and build a separate fatigue-limit dataset from Table 2 of Delahay & Palin-Luc 2006 (doi:10.1016/j.ijfatigue.2005.06.048), calibrated on the plane-bending (652 MPa) and torsion (411 MPa) limits, with tension (583) and rotating bending (602) recorded as information. A new overlay operation `drop_case` clears the 4 Dataset rows (58-61), each checked against its authors, specimen name, run-out flag and stresses.
* **Rationale:** Table 2 (p. 479) shows that the rows are median staircase endurance limits of annealed Ti-6Al-4V (Su 1090 MPa), another batch (d101), not run-outs of the Meneghetti tests. Three of them are mislabelled: the 652 MPa "axial" limit and the two "axial + torsion" limits are plane bending, and the torsion limit is 411 MPa, not 441. Bending and torsion limits carry a stress gradient; calibrating on the same load types as the assessed bending + torsion points lets it largely cancel in a pointwise criterion.
* **Implementation:** `17_Ti6Al4V_Delahay.xlsx`, built by `tools/build_delahay_ti6al4v.py` from the transcription `Experimental_Data/sources/Delahay2006/ti6al4v_tables.csv`; classified `fatigue_limit` (4 limit states: plane bending, torsion, plane bending + torsion at 0 and 90 deg).
* **Effect:** Failures, calibration and every error on the failures are unchanged (regression snapshot); the 4 run-out rows leave the MOREL output, and GOLOS, previously skipped because the 90° row is outside the in-phase scope of its Eq. (32), now runs in the Ti6Al4V_Berto -> Ti6Al4V transfer. `dataset_fingerprint` hashes properties and failures only, so it does not change.

### d110
* **Date:** 2026-11-11
* **Topic:** Fatigue-limit datasets in the load-error ranking (#37)
* **Status:** Revised by [d118](#d118) (torsion limits are now a reference)
* **Decision:** Maintainer: add the fatigue-limit datasets to the homepage ranking as a separate block of columns with its own mean rank; leave the cross-batch comparison (#71) unchanged; leave out CX18 and GGG60 until #24 resolves their data. A limit state enters with $e_L = \ln(1/s) = \ln(1 + FI_{load})$. The pure R = -1 axial limit states are the reference of the fatigue index and are left out, as the design failures of a life dataset; torsion and multiaxial limits are assessed. Methods need at least 3 assessed limit states on a material.
* **Rationale:** $FI_{load} = 1/s - 1$ (`eval/endurance.py`, d063) and $e_L = \ln(1/s^*)$ (`eval/load_error.py`) are the same load factor, so the conversion is exact for any damage parameter and needs no new method. The cross-batch comparison cannot use the limit datasets: no material has two limit batches, and Ti6Al4V_Delahay shares no load path with the Ti6Al4V life batches. A limit dataset has 3 to 40 assessed states against 4 to 76 failures, so its columns are not pooled into the life mean rank. CX18 (Summary limits of 30NCD16) and GGG60 (axial amplitudes about twice the Summary limit) give RMS errors of 0.78-0.85 for every method alike, which would measure the data error, not the criteria.
* **Implementation:** `examples/build_load_error_ranking.py` (reads `FatigueLimit/*_FI.csv`, column `Assessment` appended), `examples/plot_load_error_ranking.py` (two blocks), `examples/homepage_data.py` (limit materials; their fingerprint includes the run-outs through the new opt-in `dataset_fingerprint(block, runouts=True)`, since a limit dataset has no failures). The life rows of the CSV are unchanged.

### d111
* **Date:** 2026-11-11
* **Topic:** Summary of `Al7075_T6` (review requested by the data curator)
* **Status:** Active
* **Decision:** Maintainer, by overlay (`Al7075_T6.overlay.json`): (1) the fatigue limits are the Pedranz 2025 Appendix B Table 5 strengths at N = 5e6, R = -1, push-pull: 143.8 / 100.9 MPa instead of the supplied 150 / 100; (2) the measured plastic strain-life terms of Benedetti 2021 Table 4 (phi60 bar) replace the steel uniform-material-law estimates: eps'_f = 0.131, c = -0.674, with gamma'_f = sqrt(3) eps'_f and c0 = c; sigma'_f and b stay the Basquin fit of the workbook's HCF tests; (3) the 15 axial R = 0.1 HCF tests of Benedetti 2021 (Fig. 9B only) are not digitised. The Summary name becomes Al 7075-T6 and the reference header takes the revised name, so the limits carry their source.
* **Rationale:** 150 / 100 MPa is printed in neither paper and matches neither the 5e6 basis of Pedranz nor 2e6 (155.9 / 108.8 MPa). The LCF sigma'_f = 1067 MPa, b = -0.0893 extrapolated to HCF give 311 MPa at 2N = 1e6 against about 145 MPa measured, so only the plastic terms, which HCF data cannot identify, are taken from LCF. The R = 0.1 tests would not enter the design set and Pedranz already has 11 tabulated R = 0.1 axial tests on the same bar.
* **Effect:** Al7075_T6 outputs only (regression snapshot): the limit-based methods move (e.g. MWCM RMS e_L 0.136 -> 0.205, MOREL 0.157 -> 0.105, PI 0.144 -> 0.129); MMCCM 0.305 -> 0.329 through the plastic terms; methods using neither are unchanged (e.g. SWT, GSE, MDC, LIUMAHADEVAN).

### d112
* **Date:** 2026-11-12
* **Topic:** Names of the material batches
* **Status:** Active
* **Decision:** Maintainer: a batch of a nominal material carries the name of its first author or of its project. `6_42CrMo4_QT.xlsx` becomes `6_42CrMo4_Santus.xlsx` (material ID `42CrMo4_Santus`; Santus 2018 is the first source, Benedetti 2022 its second test series, d101); `1_Ti6Al4V.xlsx` becomes `1_Ti6Al4V_Meneghetti.xlsx` (`Ti6Al4V_Meneghetti`). `42CrMo4_Reis`, `42CrMo4_FABEST`, `Ti6Al4V_Berto` and `Ti6Al4V_Delahay` already follow the rule. The homepage ranking figure leaves out a material on which fewer than 2 methods are scored and names it in a note.
* **Rationale:** "QT" named the heat treatment, which every 42CrMo4 batch shares, and the bare `Ti6Al4V` did not say which batch it was. The workbook bytes are unchanged (overlays match by content hash); `Calibrations/42CrMo4_QT/` becomes `Calibrations/42CrMo4_Santus/` and the upstream record inside it declares the new material ID. The two TVEIT2025 stage-1 constants files move with their workbooks (`Calibrations/42CrMo4_Santus/`, `Calibrations/Ti6Al4V_Meneghetti/`) and their `workbook` field takes the new file name, because the loader derives the material from it; the constants are unchanged. Historical records (CHANGELOG, earlier decisions, checkpoint, archives) keep the names of their time.
* **Effect:** No number changes; generated data (batch comparison, ranking, predictions, eligibility matrix) are regenerated with the new names.

### d113
* **Date:** 2026-11-12
* **Topic:** Observation type of each Dataset row (issue #18)
* **Status:** Active
* **Decision:** Maintainer: the Dataset sheet gets the column `Observation type (failure/run-out/fatigue limit)`, and the supplied workbooks are given it now. A row with Run out `No` is a `failure`. For Run out `Yes` the maintainer's rule applies: the run-outs of workbooks that hold S-N curves (at least one failure) are tests stopped without failure, `run-out`; the rows of workbooks that hold fatigue limits only were most likely obtained by a staircase or derived from S-N curves, `fatigue limit`. The importer reads the column (`imp.schema.parse_observation_type`), refuses a type that contradicts Run out, and the classification takes a declared type as given; a blank cell keeps the rule before d113. A life workbook with declared fatigue limits is mixed: its limit states are also judged by the fatigue index, written to `FatigueLimit/` with their own run report. Role-aware statistics move to issue #14.
* **Rationale:** A fatigue limit and a survival to N cycles cannot be told apart from the numbers; the column records the curators' knowledge in the source, where the new collection template also carries it. The column is added by `tools/add_observation_type.py`, which edits only the XML of the Dataset sheet and of its table: formulas, cached values, styles and every other part of the file are unchanged. Supplied workbooks are normally never edited (overlays); this is a format upgrade asked by the maintainer, not a data correction, so the overlays are re-pinned to the new SHA-256 with unchanged operations (the 8 AISI316L `add_case` rows also declare `failure`). FABEST and Delahay are rebuilt by their conversion scripts.
* **Effect:** No number changes: dataset fingerprints (with and without run-outs), classification workflows, roles, reasons and diagnostics are identical on all 17 workbooks; fatigue-index outputs of the limit workbooks are identical. Rows declared (notched rows included): the 9 S-N workbooks hold 809 failures and 126 run-outs (Al7075_T6 30, GJS600 30, AISI316L 28, Santus 15, FABEST 10, Meneghetti 9, Reis 4; En3B and Berto none); the 8 limit-only workbooks hold 147 fatigue limits (34Cr4 41, 30NCD16 38, GGG60 27, 25CrMo4 11, S65A 11, 982FA 10, CX18 5, Delahay 4).

### d114
* **Date:** 2026-11-18
* **Topic:** Tensile fatigue limit of AISI316L (issue #102)
* **Status:** Active
* **Decision:** Set $\sigma_{-1} = 271.6\text{ MPa}$ for AISI316L by an overlay operation (`set_summary` on row 2, column I of `8_AISI316L.xlsx`), replacing the published $241\text{ MPa} \times 1.1558 = 278.5\text{ MPa}$. The workbook bytes remain as supplied. The new dataset fingerprint is `5e2e99b9e3456f7d96a5dde8e66e4213e241cf88592a068d679506490824445d`.
* **Rationale:** The published limit $278.5\text{ MPa}$ lies strictly above 5 axial $R = -1$ failures (two at $271.6\text{ MPa}$ and three at $277.4\text{ MPa}$). Any criterion with a sharp threshold (and TVEIT2025) predicts infinite life or zero damage for observed failures below the limit. Failures and run-outs overlap near the staircase limit ($271.6$ and $277.4\text{ MPa}$). Setting $\sigma_{-1} = 271.6\text{ MPa}$ (the staircase level $235\text{ MPa} \times 1.1558$, agreed with PSI who supplied the data and matching the PSI calibration of Tveit) places the 3 failures at $277.4\text{ MPa}$ above the limit and the 2 at $271.6\text{ MPa}$ directly on it (one with $2.47 \times 10^6$ cycles, outlasting the $2 \times 10^6$ reference).
* **Effect:** Only AISI316L results move (models that depend on $\sigma_{-1}$). Models without $\sigma_{-1}$ dependence and other materials remain unchanged. `IMPLEMENTATION_REVISION` bumped to 2026-11-18.

### d115
* **Date:** 2026-11-18
* **Topic:** Master-curve fatigue limit asymptote $\mathrm{DP}_\infty$ and censored S–N fitting with run-outs (Issue #38 follow-up)
* **Status:** Active
* **Decision:**
  1. Refactor the master-curve horizontal asymptote parameter from `sigma_inf` to `DP_inf` (with `sigma_inf` preserved as a backward-compatible alias in `params` and `param_se`). The symbol names the fatigue-limit threshold in the units of the evaluated Damage Parameter $\mathrm{DP}$ (stress, strain, or energy).
  2. Implement censored S–N fitting with run-outs using a Tobit-type log-likelihood when design run-outs are present in the dataset.
  3. Enforce the physical boundary constraint $\mathrm{DP}_\infty < \min(\mathrm{DP}_{\text{failures}})$, ensuring that specimens that experienced fatigue failure are never predicted to have infinite life.
* **Rationale:** The symbol $\sigma_\infty$ assumes stress dimensions, which is a misnomer for strain- and energy-based criteria. Furthermore, unconstrained fitting of Kohout–Věchet and Stromeyer on failures alone produced $\sigma_\infty = 274.19\text{ MPa}$ on AISI316L, higher than the lowest failure stress ($271.6\text{ MPa}$), turning real failures into infinite-life predictions and inducing severe selection bias in finite-life statistics. Bounding $\mathrm{DP}_\infty$ below the minimum failure load and using design run-outs to anchor the likelihood resolves the selection bias while keeping default Basquin regression unchanged.
* **Effect:** Default Basquin regression is bit-for-bit unchanged. On materials with design run-outs evaluated with `--sn-model kohout_vechet` or `--sn-model stromeyer`, all design failures receive finite life predictions and $\mathrm{DP}_\infty$ reflects both failure and run-out evidence.

### d116
* **Date:** 2026-11-18
* **Topic:** Accuracy KPI, complexity axis and family-wise selection rule for criteria comparison (issue #57)
* **Status:** Active
* **Decision:**
  1. Establish the relative RMS load error against the material median as the central cross-material accuracy KPI $Z_m = \frac{1}{K_m}\sum_k \ln(R_{mk} / \operatorname{med}_{m'} R_{m'k})$, with bootstrap standard error $\mathrm{SE}(Z_m)$ estimated from test-level resampling within each material.
  2. Keep complexity as an explicit two-count axis $(p_{\mathrm{in}}, p_{\mathrm{fit}})$ reported beside $Z_m$ and never folded into an arbitrary composite loss:
     - $p_{\mathrm{fit}}$ counts quantities fitted on fatigue data (2 for master-curve models + calibrated plane constants; or native-law terms);
     - $p_{\mathrm{in}}$ counts distinct experimental characterisation classes required beyond the calibration paths.
  3. Adopt the family-wise 1-SE selection rule: filter methods by material coverage ($K_m \ge K_{\min}$), identify statistically indistinguishable candidates ($Z_m \le Z_{\mathrm{best}} + \mathrm{SE}_{\mathrm{best}}$) within each family, and select the simplest model (lowest $p_{\mathrm{in}}$, then lowest $p_{\mathrm{fit}}$, then lowest $Z$).
  4. Provide the ranking tool via `multifat-rank` and `multifat-compare --rank`, exporting `summary_ranking.csv`, `family_selection.csv`, and `ranking_cell_stats.csv`.
* **Rationale:** RMS load error combines bias and scatter in physical ln-load units. Scoring relative to the material median prevents dataset difficulty or sample size from dominating the ranking. Complexity counting by experimental characterisation classes approximates the testing cost of introducing a new material. The 1-SE selection rule provides a principled, reproducible, Occam's-razor criterion for identifying top-performing methods.
* **Effect:** No numerical changes to existing simulation pipelines or calibrated constants. Registered models expose `fitted_constants` and `input_classes`. Users and review article analyses can generate cross-material rankings and family selections reproducible across pipelines.

### d117
* **Date:** 2026-11-18
* **Topic:** Palmgren and Bastenaire master-curve models with Lambert W exact inversion (issue #38)
* **Status:** Active
* **Decision:**
  1. Add `palmgren` ($\mathrm{DP}(N) = a(N + B)^b + \mathrm{DP}_\infty$, $p = 4$) and `bastenaire` ($N(\mathrm{DP}) = \frac{A}{\mathrm{DP} - \mathrm{DP}_\infty} \exp[-\alpha(\mathrm{DP} - \mathrm{DP}_\infty)]$, $p = 3$) to the master-curve suite in `multifat.eval.sn_curves`.
  2. Implement closed-form evaluation of Bastenaire damage parameter $\mathrm{DP}(N)$ via the principal branch of the Lambert $W$ function: $\mathrm{DP}(N) = \mathrm{DP}_\infty + \frac{1}{\alpha} W_0\left(\frac{\alpha A}{N}\right)$ (reducing to $\mathrm{DP}_\infty + \frac{A}{N}$ as $\alpha \to 0$), achieving machine-precision round-trip inversion ($< 10^{-15}$).
  3. Support both bounded nonlinear least squares on $\ln\mathrm{DP}$ and Tobit-type censored log-likelihood MLE with design run-outs across all four nonlinear models (`kohout_vechet`, `stromeyer`, `palmgren`, `bastenaire`), maintaining the physical bound $\mathrm{DP}_\infty \le \min(\mathrm{DP}_{\text{failures}}) - 10^{-6}$.
  4. Enforce identifiability guards: Palmgren requires $\ge 2p = 8$ tests and low-cycle data to identify the offset $B$; on datasets without low-cycle observations (such as AISI 316L HCF data) the fit is rejected with singular covariance or parameter on bound, never silently falling back to Basquin.
* **Rationale:** Completes the planned master-curve models in Issue #38. Palmgren captures low-cycle curvature towards static strength while retaining a high-cycle endurance limit. Bastenaire captures hyperbolic endurance behavior with exponential acceleration at high stresses, avoiding power-law slope artifacts without numerical root-finding.
* **Effect:** Default Basquin regression is bit-for-bit unchanged. CLI tools `--sn-model {basquin,kohout_vechet,stromeyer,palmgren,bastenaire}` accept the new models.

### d118
* **Date:** 2026-11-23
* **Topic:** Reference limit states of the ranking and the complexity count of MATSUBARA
* **Status:** Active
* **Decision:** Maintainer:
  1. In the fatigue-limit block of the load-error ranking, the pure R = -1 torsion limit states are a reference, as the pure R = -1 axial ones already are, and are left out of the assessment (revises d110).
  2. MATSUBARA declares the static strength as a characterisation input ($p_{in} = 1$).
* **Rationale:**
  1. $\sigma_{-1}$ and $\tau_{-1}$ are inputs of most limit criteria, which reproduce the pure torsion limit exactly. Assessing it gave those criteria an error of zero by construction and biased the ranking towards them. With three limit states, a bootstrap draw of zeros only also made $\ln(\mathrm{RMS})$ undefined. In life datasets the torsion failures stay assessed: the master curve is fitted on tension only.
  2. Without the optional constant `sigma_T`, the criterion uses $\sigma_T = 1.84\,S_u$, so it needs $S_u$. Its empty `required_params` gave $p_{in} = 0$.
* **Effect:** The limit-dataset rows of `examples/data/load_error_ranking.csv` change; the life rows and every model output are unchanged. The complexity table changes for MATSUBARA only.

### d119
* **Date:** 2026-11-23
* **Topic:** FABEST mean-stress series as a dataset of their own (#65, #71)
* **Status:** Active
* **Decision:** Maintainer:
  - The PBS solid-bar series of FABEST form the new dataset `19_42CrMo4_FABEST_bar`, with FAB110 (R = -1) as design set and FAB111-FAB114 (R = 0, 0.3, -2, -5) as assessed tests.
  - Taum1 is the torsion strength of the PBS tube curves of the same batch.
  - The tube dataset `16_42CrMo4_FABEST` is unchanged.
* **Rationale:** The mean-stress series are on 6 mm solid bars, not on the tube, which is about 25 % stronger at 1e6 cycles. Adding them to the tube dataset would mix the specimen effect with the mean-stress effect, because the design curve comes from the tube. A bar dataset designed on the bar's own fully reversed curve isolates the mean stress. FABEST has no torsion curve on the bar.
* **Effect:** A new finite-life dataset with 51 failures (38 assessed mean-stress failures). The ratio Taum1/Sigm1 = 0.89 is high and affects the criteria that use it (`Experimental_Data/PROVENANCE.md`). Existing workbooks and outputs are unchanged.
* **Follow-up (maintainer, 15 December 2026):** Taum1 = 366.5 MPa from the tube stays, declared in `Experimental_Data/PROVENANCE.md`; no torsion value is estimated for the bar.

### d120
* **Date:** 2026-11-23
* **Topic:** New fatigue-limit dataset from Pallares-Santasmartas et al. 2018 (34CrNiMo6); the other candidates of the review's former Table 2
* **Status:** Active
* **Decision:** Maintainer request: import the experimental data of the papers listed in the former Table 2 of the WG4.3 review. Result:
  - `20_34CrNiMo6_Pallares`: 9 fatigue strengths at 2e6 cycles of one 34CrNiMo6 steel, 4 axial with mean stress (Metals 8 (2018) 213, doi:10.3390/met8040213, Table 3) and 5 torsional with mean shear stress (Int J Fatigue 113 (2018) 54-68, doi:10.1016/j.ijfatigue.2018.04.008, Table 3). Sigm1 = 615 and Taum1 = 432.5 MPa are the R = -1 rows; E and nu are Null (not given).
  - Karolczuk, Kurek & Lagoda 2015 (EN AW-6082-T6, doi:10.15632/jtam-pl.53.2.421) is not imported: the paper gives no per-test stresses or lives, only figures, and the combined-loading amplitudes are not reported.
  - Sahadi et al. 2017 (Waspaloy, doi:10.1016/j.ijfatigue.2017.01.019) is not imported: Table 1 gives stresses normalised by an undisclosed reference stress (the uniaxial data are Rolls-Royce's), all tests are at R = 0.05 with first-cycle yielding, and there is no fully reversed test to calibrate on.
  - The plain EN-GJS-600-3 tests of Benedetti et al. 2022 are not imported: in ductile cast iron the fatigue strength of plain specimens is controlled by internal defects.
* **Rationale:** Only tabulated data in absolute units, with the fully reversed reference strengths of the same material, can be assessed without reconstructing values from figures.
* **Effect:** A new fatigue-limit dataset (7 assessed limit states: 3 axial with mean stress, 4 torsional with mean shear stress). Existing workbooks and outputs are unchanged.

### d121
* **Date:** 2026-11-30
* **Topic:** XC18 and 30NCD16 data of Lasserre & Froustey 1992 (issue #24)
* **Status:** Active
* **Decision:** From the paper supplied by the maintainer (Lasserre & Froustey, Int J Fatigue 14 (1992) 113-120, doi:10.1016/0142-1123(92)90087-S), by overlay:
  - `2_CX18` (the file name of XC18): the Summary takes the XC18 values of Table 2 and Table 4 (name XC18, E 210000, Rm 520, Re 350, sigma_-1 310, tau_-1 179 MPa) instead of the 30NCD16 values of Table 1; the two combined limits 230/133 MPa get the phases of Table 4, 0 and 45 deg, instead of 60 and 90 deg (new overlay form `set_case` by row number, checked against authors and specimen name, as `drop_case`).
  - `4_30NCD16`: rows 12-16, the five XC18 limits of Table 4, are cleared (`drop_case`); the 30NCD16 limits of Table 3 (rows 2-11) and of the 1989 paper are unchanged.
* **Rationale:** Table 4 of the paper is the only source of these five limits. The material values must belong to the tests they are used with: with the 30NCD16 limits every criterion assessed XC18 at about twice its strength, and the XC18 rows in 30NCD16 were assessed with the 30NCD16 constants.
* **Effect:** Only CX18 and 30NCD16 fatigue-limit outputs change (regression snapshot). CX18 enters the homepage ranking (maintainer, 2026-11-30, revising the exclusion of d110; GGG60 stays out). Not changed: the file name (CX18) and the duplicated 30NCD16 rows of the 1989 and 1992 papers (same four limits in both, kept as published).

### d122
* **Date:** 2026-12-03
* **Topic:** Loading of the Lasserre & Froustey 1992 limits (CX18, 30NCD16)
* **Status:** Active
* **Decision:** By overlay, the rows of Lasserre & Froustey, Int J Fatigue 14 (1992) 113-120, doi:10.1016/0142-1123(92)90087-S, are recorded as bending, not axial:
  - Dataset column `derived from (AXIAL/BENDING) load`: `AXIAL` -> `BENDING` on CX18 rows 2-6 and 30NCD16 rows 2-11 (rows 12-16 are cleared by d121);
  - Summary column `Axial fatigue limit loading` added, `bending` on row 2 of both workbooks.
  The 30NCD16 rows of the 1989 paper (Summary row 3, Dataset rows 17-39, doi:10.1016/0142-1123(89)90436-2) are left as supplied until that paper is checked.
* **Rationale:** p. 114 describes the bending-torsion machine (fixed specimen, moments from servohydraulic jacks) and p. 115 states that the multiaxial stress state "was obtained by combining bending and torsion loadings", with S = Sm + Sa sin wt "for the bending mode". The paper does not say whether these tests used plane or rotating bending, so the generic `bending` is recorded. A bending limit carries a stress gradient and is usually higher than the push-pull one (FatPy separates fat_lim_ten_m1 and fat_lim_ben_m1).
* **Effect:** No number changes: the dataset fingerprints are unchanged (the label is not a stress), and the loading is reported in the validation report only. Criteria still treat the bending stress as the axial slot; the gradient is not modelled.

### d123
* **Date:** 2026-12-09
* **Topic:** Loading of the Froustey & Lasserre 1989 limits (30NCD16)
* **Status:** Active
* **Decision:** From the paper supplied by the maintainer (Froustey & Lasserre, Int J Fatigue 11 (1989) 169-175, doi:10.1016/0142-1123(89)90436-2), by overlay on `4_30NCD16`:
  - Summary row 3 (660 / 410 MPa): `Axial fatigue limit loading` = `plane bending`;
  - Dataset rows 29-39, which are tests 1-11 of Table 1 (p. 172, S_m = 300 MPa, values and phases checked one by one): `AXIAL` -> `BENDING`.
  Dataset rows 17-28 (bending means 450-600 MPa, a shear mean of 200 MPa on rows 21-22) are not printed in the 1989 paper; they stay as supplied, with their source open (possibly Froustey's 1987 thesis, ref. 5 of the paper).
* **Rationale:** p. 171: "660 MPa for symmetrical alternate plane bending and 410 MPa for symmetrical alternate torsion"; "The results presented are relative to the plane bending and torsion tests". The 1992 rows (d122) keep the generic `bending`: that paper does not say plane or rotating.
* **Effect:** No number changes (dataset fingerprints unchanged); the validation report states the loading.
### d124
* **Date:** 2026-12-09
* **Topic:** The S65A workbook holds Bomas et al. 2010 (SAE 52100 bainitic)
* **Status:** Active
* **Decision:** From the paper supplied by the maintainer (Bomas, Bacher-Hoechst, Kienzler, Kunow, Loewisch, Muehleder, Schroeder, Fatigue Fract Eng Mater Struct 33 (2010) 126-139, doi:10.1111/j.1460-2695.2009.01423.x), by a new overlay `13_S65A`:
  - Summary rows 2 and 6 take the values of the cited paper: material SAE 52100 (100Cr6, bainitic), E 202000, Rm 2467, Rp0.2 2115 MPa (p. 127), sigma_-1 866 and tau_-1 541 MPa at 1e7 cycles (Table 3, variants 1 and 8, smooth specimens), K = 866/541; `Axial fatigue limit loading` = `push-pull` (longitudinal force, p. 128);
  - Dataset row 5 (variant 6, R_S = 0.5, S_D = 417 MPa): mean stress 1668 -> 1251 MPa, S_m = S_D (1 + R)/(1 - R); the supplied value used R = 0.6 (variant 7).
  The file name and material id stay `S65A`, as `CX18` (d121).
* **Rationale:** the 11 Dataset rows are exactly the 11 smooth variants of Bomas Table 3 (1, 4-8, 11, 14, 17-19; checked value by value), but the Summary held 1000.8 / 946.7 / 583.8 / 370.7 MPa, the S65A Ni-Cr-Mo steel of Gough (37.8 / 24.0 tsi), another material: every criterion assessed the 52100 limits with the constants of a steel about half as strong. Specimens: solid, d = 6 mm, ground, surface residual stresses -479 MPa (axial) and -384 MPa (tangential) within 10 um (p. 127), which no repository criterion models.
* **Effect:** S65A fatigue-limit outputs change (all models); LIU2025 and ZHANGYAO now run on S65A. The homepage ranking, the NP outputs and the MCC/MCE comparison are regenerated. The notched variants (Kt 2.06, 4.09) stay outside the plain-specimen scope.

### d125
* **Date:** 2026-12-09
* **Topic:** Scientific review of the repository (six independent reviews): scope, plane search, ranking
* **Status:** Active
* **Decision (maintainer, 9 Dec 2026, where a choice was needed):**
  - *Material scope.* A criterion whose calibration on the fully reversed limits makes it physically inverted or singular on a material is skipped (`MaterialScopeError`, eligibility `out_of_scope`), not run: CROSSLAND, VHN, PI, PBP, GAM and KAKUNO for t_-1/f_-1 < 1/sqrt(3) (hydrostatic or I1 weight < 0, a tensile stress lowering the damage; AISI316L 0.53, Al7075_T651_Wang 0.573); CAIM for f_-1 < t_-1 (torsion limit not met, GJS600). PBP raises `LoadingScopeError` beyond the zero of its reference line instead of an infinite index. LIUMAHADEVAN, MMP, MMMH and GAM material checks become `MaterialScopeError` (they were reported as failed). OTT keeps the source's exponent cap; its consequence for torsion is documented.
  - *Plane search.* The conjugates of the best planes are explored (a ring of normals in each best plane, refined on the metric). Before, which of two conjugate planes the search found depended on the frame of the stress tensor, and with it the tie rule (MDC up to 12 % in tau_r on a 45 deg case).
  - *Ranking.* A method is scored on a dataset only if every assessed test has a finite load error; before, the non-finite tests were dropped for that method only (LIUMAHADEVAN 17 of 31 tests on Ti6Al4V_Berto, MMCCM 14 of 21 on AISI316L), comparing it on an easier subset.
  - *Smaller fixes.* S-N identifiability (#74) for every S-N model and the Basquin reason kept; EK restricted to x-y plane stress; relative test for the harmonic shear direction.
* **Open (need the source or a decision):** MDC mean stress (sigma_max read as the plane amplitude), MGSE_ZHU Eq. (12) k_MGSE (tension and torsion not equalised), MSWT history of the a_MSWT conversion, CARSPA frame dependence out of phase, LIU2025 3-D tie rule, the k > 15 life-suppression threshold (depends on the degree of DP), the direction of the master-curve regression, a paired bootstrap for the SE of Z, 34Cr4 Summary row 2, the AISI316L Table-4 points, FABEST_bar sigma_-1, the pressure columns of 25CrMo4 and 34Cr4.
* **Effect:** numbers change for the models and datasets concerned; ranking, NP outputs and the article regenerated.

### d126
* **Date:** 2026-12-09
* **Topic:** 42CrMo4_Santus fatigue limits
* **Status:** Active
* **Decision (maintainer):** the Summary limits are those of Benedetti et al. 2022, Table 12 (doi:10.1016/j.ijfatigue.2022.106787): 412 MPa axial and 328 MPa torsion at 5x10^6 cycles, instead of the unsourced 433 / 344 MPa at 2x10^6 (overlay `6_42CrMo4_Santus`).
* **Rationale:** 433 / 344 MPa lie above 12 of the 17 Santus axial failures (361-421 MPa) and above two torsion failures (330, 340 MPa); PROVENANCE issue 3 had recorded the mismatch with Table 12. Some Santus failures remain below 412 MPa: the Santus and Benedetti axial strengths differ by about 50 MPa, which bears on d101 (one batch).

### d127
* **Date:** 2026-12-09
* **Topic:** Duplicated 30NCD16 limit states
* **Status:** Active
* **Decision (maintainer):** each limit state counts once. Dataset row 20 (a copy of row 7, in neither the 1989 paper nor its Table 1) and rows 29, 36-39 (Froustey & Lasserre 1989 Table 1 tests 1, 8-11, the same tests as Lasserre & Froustey 1992 Table 3, rows 6, 8-11) are cleared; the 1992 copies are kept. 30NCD16 goes from 33 to 27 limit states. This revises the "kept as published" of d121.

### d128
* **Date:** 2026-12-10
* **Topic:** AISI316L: the eight Janssens Table-4 points added by d056 are removed
* **Status:** Active (revises d056, N8)
* **Decision (maintainer):** the overlay no longer adds Uniaxial_10-14, Torsional_8-9 and Non_prop_12. The dataset is the author's corrected workbook (Janssens, 28 October 2026), which does not contain them.
* **Rationale:** d056 took these points from the paper (Janssens et al. 2018, Table 4) and applied to their axial stresses a factor 1.1558 inferred by the repository, not given by the author. They were five of the eleven points that fixed the master curve, at 1 Hz, with lives that do not fall with stress (300.5 MPa: 1.4e4, 335.2: 1.6e4, 346.7: 2.1e4 cycles) and up to 1.44 Rp0.2; at 277.4 MPa their life (3.7e4) was a third of the corrected tests at the same stress.
* **Effect:** AISI316L keeps 31 failures and 13 run-outs. Its six R = -1 axial failures lie between 271.6 and 289 MPa: the master curve is not identifiable (slope -0.0006 +- 0.011, #74), so the master-curve criteria are skipped on AISI316L and only native-life models are scored there.

### d129
* **Date:** 2026-12-10
* **Topic:** 34Cr4 split into its three batches
* **Status:** Active
* **Decision (maintainer):** as for 42CrMo4_Reis (d055), one dataset per batch: `5_34Cr4` keeps Heidenreich, Richter & Zenner 1984 (Dataset rows 2-21, Rm 795 MPa; overlay); `21_34Cr4_Zenner1983` (rows 22-27, Rm 858) and `22_34Cr4_FKM105` (Heidenreich, FKM-Heft 105, rows 28-42, Rm 710) are derived workbooks written by `tools/split_34cr4.py` from the supplied file. The 1984 batch takes sigma_-1 = 410 and tau_-1 = 256 MPa from its own pure R = -1 limit states (Dataset rows 2-3); its Summary row gave 560 / 410 MPa, inconsistent with them. Papadopoulos et al. (1997), Table 2, list 34Cr4 with the same 410 / 256 MPa.
* **Rationale:** every criterion was calibrated on the average of the three batches (439 / 290 MPa), which belongs to none of them. The original sources are not available to the repository; the values of the two other batches are those of the compiled workbook. The FKM-105 lives 1500000...1500014 (autofill) are set to 1.5e6; ν = 0.3 where the batch gives none (d059). Open: FKM row 33 (radial mean 131.8 against axial 231.8 MPa) and the pressure columns (see PROVENANCE); row 33 closed by d141.

### d130
* **Date:** 2026-12-10
* **Topic:** MDC: mean normal stress on the critical plane is out of scope
* **Status:** Active
* **Decision (maintainer):** MDC raises `LoadingScopeError` when the critical plane (largest shear amplitude, ties towards the larger |sigma_n,m|) carries a mean normal stress above 1e-9 of the largest stress component; such tests are reported as skipped. Mean shear alone stays in scope.
* **Rationale:** Margetin, Ďurka & Chmelko (2016) derive k (Eq. 7) from the fully reversed axial curve, where the 45 deg plane normal stress has amplitude = maximum = sigma_a/2, and test only fully reversed proportional tension-torsion (Table 4). Eq. (4) writes the amplitude, Eqs. (7)-(8) the maximum: with a mean they differ and the paper does not choose. Ignoring the mean (previous behaviour) or reading sigma_max = sigma_m + sigma_a would both extend the method beyond its source.
* **Effect:** MDC is no longer assessed on tests with a mean normal stress on its critical plane; fully reversed results are unchanged. Implemented through a general adapter hook (`scope_probe`, `check_scope`).

### d131
* **Date:** 2026-12-10
* **Topic:** MGSE_ZHU: critical plane and k_MGSE after reading the original article
* **Status:** Active
* **Decision (maintainer):** (1) the critical plane is the plane of maximum shear strain amplitude, as in Zhu et al. (2018) (Eq. 8 text, after Yu et al. 2017), ties towards the larger MGSE; `MGSE_ZHU_ext` keeps the maximum MGSE. (2) `k_MGSE` is kept as Eq. (12) prints it.
* **Rationale:** the repository maximised MGSE itself, which is not the paper's rule. Eq. (12) follows from Eqs. (7)-(11) with the normal strain amplitude on the maximum shear strain plane set equal to the axial strain amplitude (Eq. 8), whereas the plane carries (1 - nu)/2 of it; the repository evaluates the real plane strain and does not correct the published constant. Consequence: under fully reversed tension MGSE is [(1 + nu) + k (1 - nu)/2]/[(1 + nu) + k] of its torsional value at the same life (elastic). Table 3 values are not the mean of Eq. (12) over 5e3-5e4 cycles (TC4 0.35 against 0.84); the paper says they were found "through some trials and errors" (strict xfail).
* **Effect:** MGSE_ZHU values change wherever the maximum-MGSE plane differed from the maximum shear strain plane (e.g. R = -1 tension: 45 deg plane); `_ext` values are unchanged.

### d132
* **Date:** 2026-12-11
* **Topic:** MGSE_YU: critical plane of Yu et al. (2017)
* **Status:** Active
* **Decision (maintainer, "come d131"):** the critical plane is the plane of maximum shear strain amplitude, ties towards the larger MGSE; `MGSE_YU_ext` keeps the maximum MGSE over all planes.
* **Rationale:** Yu, Zhu, Liu & Liu (2017), Materials 10:923, p. 4: the critical planes of MGSA and MGSE "are close to the maximum shear strain plane". The repository maximised MGSE itself, which made MGSE_YU identical to GSE (Ince & Glinka 2014) on every case. Same rule as MGSE_ZHU (d131), whose source takes it from Yu et al.
* **Effect:** MGSE_YU values change wherever the maximum-MGSE plane differs from the maximum shear strain plane (R = -1 tension: 45 deg plane, DP = (3 + nu) sigma_a^2/(4E) instead of (2 + nu)^2 sigma_a^2/(4(1 + nu)E)); `_ext` values are unchanged and equal GSE.

### d133
* **Date:** 2026-12-11
* **Topic:** Repeated-load fatigue limits of 25CrMo4 and 34Cr4 from FatLim
* **Status:** Active
* **Decision (maintainer):** the overlays add the R = 0 limits of Böhme & Papuga (2024), Table 2 (doi:10.1111/ffe.14281), as `Sig0`/`Tau0` (Summary columns `Tensile/Torsional fatigue limit R=0 (MPa)`): `3_25CrMo4` (TAK) s_0 = 600 MPa; `5_34Cr4` (HRZ) s_0 = 640 MPa; `22_34Cr4_FKM105` (Hei) s_0 = 530, t_0 = 350 MPa. `21_34Cr4_Zenner1983` is not in FatLim and keeps none.
* **Rationale:** these limits are measured values of the same subsets whose s_-1, t_-1, Rm and Re agree with the workbooks; without them the criteria that read Sig0/Tau0 (BP, CAIM, RFB, SIH, WANG2018, KAKUNO, MMMH, MMP, OTT) estimate them from Su or Sigm1. FatLim gives the maximum stress of the R = 0 cycle (s_0 > s_-1 rules out an amplitude), the repository convention for Sig0.
* **Effect:** outputs of those criteria change on the three datasets; dataset fingerprints of the three workbooks change.

### d134
* **Date:** 2026-12-14
* **Topic:** CARSPA frame dependence out of phase (d125 item 1)
* **Status:** Active
* **Decision (maintainer):** CARSPA stays as published and is applied only in the specimen frame of Carpinteri et al. (Y = specimen axis, Z = free-surface normal), the frame of every workbook. The model declares `requires_specimen_frame = True`; `fe.bridge.check_eligibility` (`IneligibleMethodError`) and `history.eligibility.check_event_eligibility` (`IneligibleHistoryError`) refuse it, since FE and history inputs declare no surface normal and reference axis. A declared local surface frame (d125 option b) may come with the FE surface frames.
* **Rationale:** averaging Euler angles in a fixed frame is not frame-invariant, so out of phase sigma_eq depends on the frame (up to 377 -> 312 MPa for a 90 deg rotation about the surface normal). The frame-invariant variant (principal frame at the largest sigma_1) is not the published method: the index I of Tables 2-4 moves by 32-34 points against 2, i.e. the empirical angle of Eq. (24) and the validation belong to the specimen-frame averaging.
* **Effect:** no dataset number changes; CARSPA is refused on FE histories and load histories.

### d136
* **Date:** 2026-12-14
* **Topic:** Life-suppression threshold on the stress-equivalent slope (d125 item 4)
* **Status:** Active
* **Decision (maintainer):** lives are suppressed when `dp_degree * k > K_SLOPE_MAX` (15), with `dp_degree` the degree of DP in the stress amplitude on the design loading: 2 for SWT, VSE, MGSE_YU, MGSE_ZHU, MSWT, LI, GSE, GSA, KUJAWSKI2021, SWTD, EK and PDS_FS, 4 for PDS_SWT (Eq. 12 integrates D_SWT^2), 1 by default. New capability attribute `dp_degree`, forwarded by `CPModelAdapter`. Criteria whose DP mixes powers of the stress (GOLOS 1.54, KHALIJ 1.67, MDC 1.11, ZHANGYAO 0.63, PI and VHN 0.84, measured as log2 DP(2s)/DP(s) under R = -1 tension) keep 1; `tests/test_dp_degree.py` checks every declared degree against that measurement.
* **Rationale:** an energy DP is quadratic in the stress, so its k is half the stress slope; the same threshold on k meant k_sigma = 30 for energy criteria and 15 for stress criteria.
* **Effect:** no output changes on the supplied workbooks: the largest stress-equivalent slope of a criterion with `dp_degree` > 1 is 13.0 (42CrMo4_Santus), every curve keeps its life mode.

### d137
* **Date:** 2026-12-14
* **Topic:** Dataset-level paired bootstrap of Z (d125 item 3)
* **Status:** Active
* **Decision (maintainer):** the cell bootstrap stays the SE of Z, of the 1-SE selection and of lambda; a dataset-level paired bootstrap is reported beside it (`report.ranking.paired_dataset_bootstrap`, 2000 resamples, seed 0): `SE_dataset` per method and, for each pair, the mean difference of z over the shared datasets, its SE and the share of resamples in which the first method is better. `multifat-rank` and `multifat-compare --rank` write `ranking_paired_se.csv` and `ranking_paired_pairs.csv`.
* **Rationale:** the cell bootstrap ignores the choice of datasets and the correlation of methods scored on the same datasets. Pairs are compared on their shared datasets (a repository refinement of the d125 prototype, which differenced the two Z over their own coverages): otherwise the difficulty of the datasets each method covers enters the comparison, as for SIH (on its six datasets Böhme-Papuga is better in 28 % of resamples, while the difference of the two Z would say 5 %).
* **Effect:** new output files only; every existing output is unchanged. On the d133 ranking the median SE is 0.046 (cells) and 0.106 (datasets); Böhme-Papuga - CAIM: dZ = -0.033 +- 0.016 over 15 shared datasets, P = 0.99.

### d135
* **Date:** 2026-12-14
* **Topic:** LIU2025 tie rule in three dimensions (d125 item 2)
* **Status:** Active
* **Decision (maintainer):** planes tied on the shear amplitude are resolved, as in Liu, Xie & Hao (2025), towards the larger normal stress peak sigma_n,m + dsigma_n/2; the larger damage decides only between planes tied on that peak too. New extension point: a critical-plane method may define `tie_key_on_planes(*, S0r, S1r)`; `plane_search` narrows the tied planes to the largest key (one plane per basin) and, when the tied planes form a continuum with different keys, follows it towards the largest key (`explore_tie_key`). `best_from_pool` applies the key as well.
* **Rationale:** it is the paper's own rule. In 3-D the tied planes can form a cone (alternating uniaxial component), on which the former larger-damage rule chose planes up to 2.2 % higher in DP, out of the surface the paper considers.
* **Effect:** LIU2025 only. Life datasets: DP moves by at most 4e-9 (relative). Fatigue-limit datasets: where the surface planes of maximum shear amplitude form a continuum (90 deg out-of-phase tension-torsion with sigma_a = 2 tau_a) or the larger-damage plane changed with the trial load of the load-scaling search, FI changes: 34Cr4 0.092 -> 0.055 (one case, now equal to the paper's surface-plane rule, DP 432.94 against 451.13), 34Cr4 FKM-105 -0.067 -> -0.112, 34Cr4 Zenner 1983 0.235 -> 0.079; elsewhere FI moves by at most 4e-5 (relative), the precision of the plane on a flat key. LIU2025 runs about six times slower on the fatigue-limit datasets (exploration in every trial load).

### d138
* **Date:** 2026-12-14
* **Topic:** Direction of the master-curve regression (d125 item 5)
* **Status:** Active
* **Decision (maintainer):** the master curve keeps regressing ln DP on ln N (`fit_power_law_with_survival_std`); the ASTM E739 direction (ln N on ln DP) is reported as a sensitivity in `docs/research/d125-open-items.md`, section 5.
* **Rationale:** the ranking metric is a load error, for which DP on life is the natural direction, and run-outs are placed in DP. The ASTM direction is unstable when DP barely varies over the design set (AISI316L) and would need its own identifiability test.
* **Effect:** none on the outputs; the sensitivity is documentation.

### d139
* **Date:** 2026-12-14
* **Topic:** Independence levels of the results and R = -1 limit provenance (issue #14)
* **Status:** Active
* **Decision (maintainer):** every result CSV gets a last column `Validation_level`: `design` (Flag = 0; in a fatigue-limit dataset also the R = -1 axial and torsion reference limit states, inputs of the criteria, d118), `within_batch` (Flag = 1 of an ordinary run), `cross_batch` (Flag = 1 of a cross-batch transfer, issue #71) and `runout` (Flag = 2). The ranking stays on `within_batch`; a cross-batch table is reported where batches exist (42CrMo4, Ti6Al4V). The R = -1 fatigue limits stay material properties, as in the original papers; a per-run `<MATERIAL>_validation.json` records the level, the definitions and the source rows and references of the limits (disclosed, not excluded).
* **Rationale:** a Flag = 1 row is not used by any fit of its result, but it may share the batch, the campaign or the R = -1 limits with the fitted data; the label states which independence a statistic has, without changing any number.
* **Effect:** a column appended to every result CSV and a new JSON file per run; every existing column and number is unchanged.

### d140
* **Date:** 2026-12-14
* **Topic:** Author calibration mode for k_FI and L_LI and the calibration experiment (issue #14)
* **Status:** Active
* **Decision (maintainer):** an optional `--calibration-mode author` (production default `scatter` unchanged) calibrates k_FI by Findley (1959) Eq. (30) from the ratio of the workbook R = -1 limits at the same life, and L_LI by Li et al. (2021) Eqs. (31)-(32) on the grid 0..10 step 0.01 with the elastic torsion curve (Basquin tau_f', b0) and the master curve kept for lives. An unavailable procedure leaves the constant out, never filled by the scatter fit. `examples/calibration_experiment.py` compares the two strategies within batch and across batches (Santus -> Reis, FABEST; Meneghetti <-> Berto), on all assessed tests and on the tests both assess.
* **Rationale:** the protocol's default is the original authors' procedure, but production stays unchanged until the comparison is reviewed. The other plane constants already follow their sources or a maintainer-defined rule (k_MGSE Eq. 12, a_MSWT scatter as the data form, k_FS scatter).
* **Effect:** no change to production outputs; new option, module and experiment script.
* **Follow-up (maintainer, 15 December 2026):** after the experiment (protocol section 7a), the author procedures stay optional; production keeps scatter minimisation for k_FI and L_LI.

### d141
* **Date:** 2026-12-15
* **Topic:** FKM-105 row 33 and the origin of the six HRZ rows outside the FatLim validation set
* **Status:** Active
* **Decision (maintainer):** by overlay on `22_34Cr4_FKM105`, Dataset row 33 takes the hoop mean 231.8 MPa (supplied 131.8; also its pressure-flag column and the radial load ratio). The six rows of `5_34Cr4` outside the FatLim validation set (5, 6, 7, 10, 12, 20) stay.
* **Rationale:** row 33 is FatLim item Hei06 (Heidenreich, FKM-Heft 105, 1983): S11 = S22 = 190 / 231.8 MPa at 180 deg in the FatLim web database, and the same mean ratio in the validation set (hoop 224.9 = 0.97025 x 231.8 MPa). The six HRZ rows are FatLim items HRZ15-17 (marked "experiment referenced only by Weber") and HRZ04, HRZ06, HRZ18 of the same group, with the same loads (`Experimental_Data/PROVENANCE.md`, section "The FatLim web database").
* **Effect:** `22_34Cr4_FKM105` fatigue-limit outputs change for the row-33 limit state (regression snapshot); the dataset fingerprint (properties and failures) does not. The FKM-105 stresses stay nominal, as the workbook and the FatLim web database (hoop = axial, no radial stress; maintainer, 15 December 2026); the inner-surface (Lamé) stresses of the FatLim validation set are not adopted until FKM-Heft 105 states which surface the reported stresses refer to.

### d142
* **Date:** 2026-12-15
* **Topic:** Kim et al. (2004), 5 % Cr work roll steel: transcribed, import deferred (issue #65)
* **Status:** Active
* **Decision (maintainer):** the 42 tests of Kim, Nam, Kwak & Hwang, Int J Fatigue 26 (2004) 683-689, doi:10.1016/j.ijfatigue.2003.11.005, Tables 2-4, are transcribed in `Experimental_Data/sources/Kim2004/work_roll_steel_tables.csv`, but no workbook is built until the load representation supports arbitrary periodic paths: every test used a triangular waveform, and the single-harmonic representation would change the shape of the out-of-phase paths (measured phases 50-108 deg). When imported, Sigm1 and Taum1 will be the repository's Basquin fits of the R = -1 axial and torsion series of Table 2 at 1e6 cycles (torsion interpolated, axial extrapolated about one decade), declared as a repository choice.
* **Rationale:** the paper gives no fatigue limits; a sinusoidal substitute for a triangular out-of-phase path is a different load path, not a representation of the test.
* **Effect:** none on outputs (no workbook).

### d143
* **Date:** 2026-12-15
* **Topic:** Al2024_T3_Gates: life dataset from Gates & Fatemi (2017) (issue #65)
* **Status:** Active
* **Decision (maintainer, scope of d142):** the 48 single-harmonic tests of Gates & Fatemi, Int J Fatigue 100 (2017) 322-336, doi:10.1016/j.ijfatigue.2017.03.042, Table 2 (uniaxial, torsion, in-phase, 90 deg out-of-phase, cyclic torsion with static axial stress) form the life workbook `23_Al2024_T3_Gates`; the 4 triangular-path tests stay in the transcription only (d142). Sigm1 and Taum1 are the authors' Basquin strengths at 1e6 cycles from the Table 1 constants (173.4 and 141.6 MPa).
* **Rationale:** the tests are load-controlled with sinusoidal waveforms (Section 2), so one harmonic represents them exactly; the paper's own strength coefficients and exponents give the Basquin strengths d142 asks for without a repository refit.
* **Effect:** a new life dataset (45 failures, 3 run-outs); no existing output changes.

### d144
* **Date:** 2026-12-15
* **Topic:** Al6082_T6_Susmel: life dataset from Susmel & Petrone (2003) (issue #65)
* **Status:** Active
* **Decision (maintainer):** the 44 bending-torsion tests of Susmel & Petrone, ESIS Publication 31 (2003) 83-104, doi:10.1016/S1566-1369(03)80006-7, Tables 2-5, form the life workbook `24_Al6082_T6_Susmel`. The 28 multiaxial tests (Tables 4-5) keep the measured values as printed; the 8 bending and 8 torsion tests (Tables 2-3) enter as nominal fully reversed loading (small means and parasitic cross components set to zero), so that they form the R = -1 design sets. Sigm1 = 133.0 MPa (plane bending) and Taum1 = 76.8 MPa are the authors' Woehler curves of Fig. 13 at N_Ref = 2e6 cycles. Poisson's ratio, not given by the paper, is the declared value nu = 0.33.
* **Rationale:** the authors fitted Fig. 13 on the measured stresses (reproduced in `tests/test_susmel_dataset.py`), so the assessed tests keep them; with every value as printed no calibration test is a pure R = -1 test under the shared selector (#77) and no master curve could be fitted. The nominal calibration tests move the Fig. 13 strengths by at most 0.5 %.
* **Effect:** a new life dataset (44 failures); no existing output changes.

### d145
* **Date:** 2026-12-16
* **Topic:** Al7075_T651_Karolczuk: life dataset from Karolczuk, Kluger & Palin-Luc (2021) (issue #65)
* **Status:** Active
* **Decision (maintainer request; scope as d142-d144):** the 82 fully reversed tests of Karolczuk, Kluger & Palin-Luc, Int J Fatigue 147 (2021) 106174, doi:10.1016/j.ijfatigue.2021.106174, Table 1 (plane bending, torsion, and in-phase bending-torsion at tau_a/sigma_a = 1.02 and 0.50), with the nominal stresses as printed, form the life workbook `25_Al7075_T651_Karolczuk`. Sigm1 = 234.5 MPa (plane bending) and Taum1 = 127.4 MPa are the authors' Kohout-Vechet curves (Table 2) at 1e6 cycles; nu = 0.33 is declared, as d144.
* **Rationale:** sinusoidal, proportional, fully reversed loading is represented exactly by one harmonic; the authors' own S-N curves give the strengths d142 asks for. The batch differs from `18_Al7075_T651_Wang`, so the dataset is separate.
* **Effect:** a new life dataset (78 failures, 4 run-outs); no existing output changes.

### d146
* **Date:** 2026-12-16
* **Topic:** 25CrMo4 checked on Troost, Akin & Klubberg (1987): E and series 3/11
* **Status:** Active
* **Decision (maintainer):** by overlay on `3_25CrMo4`: Summary E 127000 -> 217000 MPa (Table 1, p. 482: 2.17e5 N/mm2); Dataset row 12 (series 3/11) axial mean 170 -> 255 MPa (Table 2 and the caption of Fig. 3: sigma_xm/sigma_W = 0.75, sigma_W = 340 MPa), with its axial load ratio and mean axial load.
* **Rationale:** the paper is the source the workbook cites. E with swapped digits makes every strain-based criterion wrong on this dataset; the 3/11 mean contradicts the paper twice (FatLim row 280 carries the same 170 MPa, likely the same transcription). The other ten limit states and the Summary limits agree with Tables 1-2.
* **Effect:** `3_25CrMo4` fatigue-limit outputs change (strain-based criteria through E, every criterion on the row-12 limit state); dataset fingerprint changes. `IMPLEMENTATION_REVISION` 2026-12-16.

### d147
* **Date:** 2026-12-16
* **Topic:** Material class and the steel-form uniform material law (issue #176)
* **Status:** Active
* **Decision (maintainer):** every workbook declares its material family in a Summary column `Material class` (`steel`, `cast iron`, `aluminium alloy`, `titanium alloy`, `other`), added by overlay to all 25 workbooks: steel for the 15 steel workbooks, cast iron for GJS600 and GGG60, aluminium alloy for Al7075_T6, Al7075_T651_Wang, Al2024_T3_Gates, Al6082_T6_Susmel and Al7075_T651_Karolczuk, titanium alloy for the three Ti-6Al-4V workbooks. The uniform material law, implemented in its steel form (Baumel & Seeger as summarised by Zhao et al. 2020), estimates missing strain-life constants (calibration: epsilon_f, c_fat, gamma_f, c0; models: the sigma_f fallback of GSA and the tau_f fallback of LIU2021) only for a steel or an undeclared class; for another class no estimate is made and the models that need one are skipped with the reason.
* **Rationale:** the steel form does not hold for aluminium and titanium alloys or cast irons; the Al/Ti form of Baumel & Seeger (1990) is not available to the repository, so no estimate is better than a wrong one. The class is declared, never guessed from the material name. An undeclared class keeps the former behaviour for workbooks outside the repository.
* **Effect:** outputs change on the aluminium, titanium and cast-iron datasets where an estimate was used; steel datasets are unchanged (regression snapshot). Every dataset fingerprint changes (the class is a material property). `IMPLEMENTATION_REVISION` 2026-12-16b. The new overlay on `15_Ti6Al4V_Berto` re-saves the workbook in memory, which moves a few formula-cell stresses by less than 1e-12 (relative) and changes their `Case_id`/`Observation_id` hashes. Follow-up: the Al/Ti form once Baumel & Seeger (1990) is available.

### d148
* **Date:** 2026-12-16
* **Topic:** k_MGSE from the Basquin constants the models use (issue #177)
* **Status:** Active
* **Decision (maintainer):** Zhu et al. (2018) Eq. (12) takes sigma_f, b_fat, tau_f and b0 from the workbook where it gives them and from the fit on the R = -1 tests otherwise; the source label names the constants taken from the workbook, and only the tests behind fitted constants are design points of k_MGSE.
* **Rationale:** the models take the workbook's constants first, so a k_MGSE from the fitted curves described a different material law from the one the MGSE criteria then evaluated.
* **Effect:** k_MGSE, read only by MGSE_ZHU, changes where Eq. (12) applies and the workbook gives Basquin constants: `23_Al2024_T3_Gates` (all four; 1.862 -> 1.587), `14_42CrMo4_Reis` (sigma_f, b_fat; 2.080 -> 1.784), `16_42CrMo4_FABEST` (sigma_f, b_fat; 1.056 -> 1.311). `19_42CrMo4_FABEST_bar` is unchanged because its k_MGSE comes from the scatter search. Regression snapshot: no other output changes. `IMPLEMENTATION_REVISION` 2026-12-16c.

### d149
* **Date:** 2026-12-18
* **Topic:** 34Cr4 workbooks checked against Heidenreich, Richter & Zenner (1984), Table 2; series 21 is non-synchronous
* **Status:** Active
* **Decision (maintainer):** sheet row 27 of `21_34Cr4_Zenner1983` (263 MPa, tau_xya/sigma_xa = 0.5) is series 21 of Table 2, Konstruktion 36 (1984) 99-104, p. 101. That series has frequency ratio lambda_xy = 4, so an overlay sets the torsion frequency to 80 Hz (4 x the supplied 20 Hz). The single-harmonic importer then excludes the row, leaving 5 tests. The transcription `Experimental_Data/sources/HRZ1984/34cr4_table2.csv` and `tests/test_hrz1984_34cr4.py` tie every 34Cr4 workbook row to its series.
* **Rationale:** series 21 is the only charge-2 series with these loads, and Section 4 of the paper cites it for the effect of the frequency ratio between normal and shear stress. Treating it as in-phase synchronous loading evaluates a load that was not tested. The paper gives the ratio, not the frequencies, and the overlay records this.
* **Effect:** `21_34Cr4_Zenner1983` has 5 run-outs instead of 6. Every fatigue-index file loses that row and nothing else; the summary statistics change accordingly. Regression snapshot (main against the branch, this workbook): no other output changes. Life datasets are unaffected and dataset fingerprints are unchanged (they count life cases only). `5_34Cr4` and `22_34Cr4_FKM105` match the paper and are not changed. `IMPLEMENTATION_REVISION` 2026-12-18.

### d150
* **Date:** 2026-12-18
* **Topic:** the plane shear rule `longest_chord` is split into `longest_chord` and `mcc`, each method following its source
* **Status:** Active
* **Decision (maintainer):** a new `np_shear_rule = "mcc"` (radius of the minimum circumscribed circle of the shear path, Papadopoulos 1998) is declared by MWCM (Susmel & Lazzarin 2002, p. 66), MATAKE and MCD (as restated by Papadopoulos et al. 1997, decision of 17 November 2026). The methods whose sources define a range over the cycle keep `longest_chord` (FS, MKBM, LI, LIU2021, MMCCM, VSE, MWHS, LIU2025, ZHANGYAO, WANG2022). The `mcc_harmonic` selection of `--shear-amplitude-algorithm` now imposes `mcc`.
* **Rationale:** the literature read for arbitrary periodic loading ([dossier A](research/periodic-loading-literature/A_shear_amplitude.md)) shows that the longest chord and the MCC coincide only on centrally symmetric paths; on a triangle they differ by $2/\sqrt3$. A single harmonic is an ellipse, so today the two rules are identical, but polygonal paths need each method to declare the rule of its own source before they are accepted.
* **Effect:** none on numbers. Both rules evaluate $2a$ for one harmonic through the same code; `tests/test_np_shear_rule.py` checks bitwise equality of the prepared planes, and the regression snapshot (main against the branch) is unchanged. No `IMPLEMENTATION_REVISION` bump.

### d151
* **Date:** 2026-12-18
* **Topic:** closed polygonal load paths (`Paths` sheet) and the per-test out-of-scope skip
* **Status:** Active
* **Decision (maintainer):** a Dataset row may name a closed polygonal path in an optional `Paths` sheet (one row per vertex, optional times; [design note](research/arbitrary-periodic-loading.md)). A proportional path (one segment, one maximum and one minimum) is stored as the sinusoid between the same end points, so every model evaluates it. A convex planar single loop is stored as a polygon. Any other path is excluded at import, because it needs multiaxial cycle counting. A model without a polygon reduction (`path_support`, default `"harmonic"`) skips the polygon test only: it is written with `Flag = 3` (`Validation_level` `out_of_scope`) and no value, counted in the run report and in the eligibility matrix (`n_out_of_scope`), and outside every fit and statistic.
* **Rationale:** the triangular tests of Kim 2004 and Gates & Fatemi 2017 (d142) are piecewise linear; their period is exactly a polygon, whose reductions are exact from the vertices. Skipping per test keeps the other tests of a mixed dataset for every model. A polygon case refuses any access to single-harmonic tensors or load steps (`LoadingScopeError`), so no code path can fall back silently to a proportional cycle.
* **Effect:** no existing workbook has a `Paths` sheet or a `Path` column, so no output changes (regression snapshot). No model declares `path_support = "polygon"` yet: the polygon reductions are the next step (2b of the design note).

### d152
* **Date:** 2026-12-19
* **Topic:** polygon reductions for FS, MWCM, MATAKE and MCD, and comparisons on a common set of tests
* **Status:** Active
* **Decision (maintainer):** on a closed polygonal path (d151), `prepare_planes` writes the two plane load steps from the vertices (`eval/polygon_planes.py`): the normal stress at its vertex extrema, the shear by the method's rule on the shear polygon (`longest_chord`: half the longest vertex distance; `mcc`: the minimum circumscribed circle, exact from the vertices), in-plane components NaN. FS (range over the cycle, Eq. 1), MWCM (smallest enclosing circle, p. 66), MATAKE and MCD (circumscribed circle of Papadopoulos 1998) declare `path_support = "polygon"`; every other model keeps skipping polygon tests until its source rule for general paths is checked. `rss` has no polygon definition (`LoadingScopeError`). Rankings, comparison statistics and fatigue-index summaries compare the methods only on the tests every method evaluates: a polygon test out of one method's scope is removed for all methods and listed in `Comparison/polygon_path_results.csv` (`report.subsets.common_scope`).
* **Rationale:** the vertex reductions are exact for piecewise-linear paths. Comparing methods on different subsets would favour those that skip the harder tests, which d125 already forbids for non-finite errors.
* **Effect:** no output changes for the existing workbooks (no `Paths` sheet; regression snapshot). A densely sampled sinusoid converges to the harmonic damage of each enabled method from below, with an error of O(1/K^2) (`tests/test_polygon_planes.py`).

### d153
* **Date:** 2026-12-19
* **Topic:** triangular-wave tests imported as polygonal paths: Gates & Fatemi (2017) Tri tests and Kim et al. (2004)
* **Status:** Active
* **Decision (maintainer):** the 4 triangular-path tests of Gates & Fatemi 2017 (Fig. 5: one period (-sigma_a, 0) -> (sigma_a, tau_a) -> (sigma_a, -tau_a)) are added to `23_Al2024_T3_Gates` through its builder, after the other rows, with a `Paths` sheet; the overlay points to the rebuilt file. The 42 tests of Kim, Nam, Kwak & Hwang 2004 (5 % Cr work roll steel, triangular waveforms) form the new life workbook `26_Cr5_WorkRoll_Kim`: every test is the polygon through the peaks of the triangular axial and shear waves at the measured phase (25 segments, stored as sinusoids by d151; 17 parallelograms). Kim: nu = 0.3 declared (maintainer, 19 December 2026), Material class steel by overlay, Sigm1 = 536.6 and Taum1 = 650.8 MPa from the repository's Basquin fits of the U1 and T series at 1e6 cycles (d142). Both workbooks enter the homepage ranking, where d152 removes the polygon tests that some method cannot evaluate.
* **Rationale:** with closed polygonal paths (d151, d152) these tests are represented exactly, which a sinusoid could not do (d142). Gates Fig. 6 gives a paper reproduction of the path handling: FS with k = 1 and Eq. (2) of the paper reproduces the three predicted lives (+0.1 %, +1.9 %, +0.4 % against the digitised bars, within the 3 % set by the digitisation and the rounding of Table 2) on the plane of largest FS damage (`_ext`), the critical plane of the paper's text; the plane of largest shear strain range (`""`) does not (k = 2: 113 000 against 83 100 reversals).
* **Effect:** `IMPLEMENTATION_REVISION` 2026-12-19. Gates: the 45 failures and 3 run-outs are unchanged; 4 assessed tests are added (FS, MWCM, MATAKE, MCD; Flag 3 for the other models) and the dataset fingerprint changes. Kim: a new life dataset. Derived data (ranking, NP errors, J2, batch, gallery) regenerated.

### d154
* **Date:** 2026-12-20
* **Topic:** TVEIT2025 held out of every ranking input while stage 2 is under review
* **Status:** Active
* **Decision (maintainer, review of 19 December 2026):** until the stage-2 calibration (PR #114) is reviewed and accepted, TVEIT2025 is kept out of the inputs of the rankings, not only out of the printed table: `references.RANKING_HOLD` lists it with the reason, and `report.ranking.evaluate_ranking`, `examples/build_load_error_ranking.py` and `examples/np_errors.py` drop held methods before any statistic (cell statistics, material medians, bootstrap, equivalence classes, life diagnostics, NP pooling). The model still runs and writes its results.
* **Rationale:** the stage-1 constants (`Calibrations/*/TVEIT2025_stage1.json`) are being replaced; a method included in the material medians changes the relative errors of every other method.
* **Effect:** none on the committed derived data (TVEIT2025 has no constants in the default runs, so it was already absent); a run with the stage-1 constants no longer enters the rankings.

### d155
* **Date:** 2026-12-20
* **Topic:** Frozen v15 comparison cohort on shared assessment specimen IDs
* **Status:** Active
* **Decision (maintainer, backlog item 3 of 19 December 2026):** article v15 comparison tables and dataset-level paired bootstrap are computed from a frozen pipeline snapshot (`examples/data/v15_cohort/`) pinned to commit `788f5a0`, workbooks/overlays (SHA-256), calibration mode (`scatter`), and exact observation IDs (`src/multifat/report/cohort.py`, `examples/freeze_v15_cohort.py`), rather than from the live homepage gallery. Within each material, every method is scored on the same shared assessment IDs (excluding pure $R = -1$ axial/bending and torsion reference tests—which inform reference strengths or calibrate constants—and out-of-scope polygonal paths; e.g. Susmel Tables 4–5 = 28 tests, Gates = 24 tests, Kim = 13 tests). Methods missing any shared ID (e.g. `BOLCHOUN` calibrating on out-of-phase series) or with any non-finite `Error_load` are excluded under the complete-cell rule (d125) and logged in `cohort_exclusions.csv`; cross-batch transfers are kept strictly separate (`cross_batch_summary.csv`, `table_cross_batch.tex`).
* **Rationale:** comparing criteria on differing per-method assessment cohorts (e.g. 36 vs 28 on Susmel, 39 vs 30 vs 24 on Gates) mixes criterion accuracy with whether uniaxial reference tests are included in the error metric. Pinning the snapshot ensures every article table and bootstrap interval is reproducible independently of subsequent repository changes.
* **Effect:** zero change to model equations or existing regression outputs; adds `src/multifat/report/cohort.py`, `examples/freeze_v15_cohort.py`, `examples/data/v15_cohort/`, and `tests/test_cohort.py`.

### d156
* **Date:** 2026-12-20
* **Topic:** tests behind constants supplied in the Summary are design rows for every method
* **Status:** Active
* **Decision (maintainer, 20-21 December 2026):** a constant of the Summary fitted on tests of the same Dataset makes those tests design rows (Flag 0) for every method, outside every assessed statistic of the pipeline, the homepage ranking and the derived data. The tests are declared in `src/multifat/imp/design_basis/<workbook>.json`, bound to the dataset fingerprint (a stale declaration raises `DesignBasisError`); the importer attaches them as `design_basis`, and `evaluate_model` adds them to the design set when the material is its own design source. First case: the 8 torsion tests of `24_Al6082_T6_Susmel` (P9T1-P16T4), behind Taum1 (Fig. 13 of the source). The frozen v15 cohort of d155 already leaves these tests out at the report level; this decision applies the same rule in the pipeline itself. The separate freeze tool first drafted with this decision was dropped in favour of d155.
* **Rationale:** a reference strength fitted on tests makes those tests in-sample for every criterion that uses it.
* **Effect:** `IMPLEMENTATION_REVISION` 2026-12-20. Susmel: the 8 torsion tests move from Flag 1 to Flag 0 for every method (36 to 28 assessed tests for the methods that scored them); no other dataset changes. Derived data (ranking, NP errors, J2, batch manifests) regenerated.

### d157
* **Date:** 2026-12-21
* **Topic:** 25CrMo4 limit states at the staircase life of the source
* **Status:** Active
* **Decision (maintainer, issue #24):** by overlay on `3_25CrMo4`, the 11 limit-state rows carry N = 2e6 cycles instead of 1e6: Troost, Akin & Klubberg (1987), Table 1 p. 482, give the staircase limits at N_G = 2e6 (P = 50 %), and the Table 2 values sigma_xA50 are limits at the same N_G (d146).
* **Rationale:** with N = 1e6 the classifier reported the rows as run-outs stopped below the 2e6 reference life of the Summary limits, i.e. as unproven limits; they are proven limits at 2e6.
* **Effect:** `IMPLEMENTATION_REVISION` 2026-12-21. The 25CrMo4 fatigue-index outputs change only in the `N_ref` column (DP and every index identical, checked on `--models all`); the classification diagnostic disappears; the default dataset fingerprint (failures only) is unchanged.

### d158
* **Date:** 2026-12-21
* **Topic:** batch identity diagnostics of the importer: aliases, batch suffixes, cross-author limit averages
* **Status:** Active
* **Decision (maintainer, issue #24, "warn across authors"):** the importer keeps averaging the R = -1 Summary limit rows of one quantity, but when they come from different author groups (Authors cell normalised: case, punctuation, "et al.") it records an identity issue and a validation warning naming the rows, unless the workbook's material declares the groups one batch (`experimental_data.COMPATIBLE_LIMIT_AUTHORS`, empty today). The material-name check compares the Summary names with the workbook ID and with its batch base (the ID without its last `_<source>` segment, d112), and accepts the declared aliases XC18/CX18 (d121), Ti64Al4V/Ti6Al4V (d108, d112) and 42CrMo4_QT/42CrMo4_Santus (d112). S65A/SAE 52100 still warns (d124: different steels).
* **Rationale:** tests by different authors are different batches (d101); a limit averaged across them must not pass silently. The name check gave false warnings on every batch-suffixed workbook, which hid the real ones.
* **Effect:** no numerical change (Sigm1, Taum1, Su and both dataset fingerprints identical on every workbook). No current workbook averages limits across authors (30NCD16 averages two rows of the same authors, 685/430 MPa). Identity warnings disappear for Ti6Al4V_Meneghetti, 34Cr4_Zenner1983, 34Cr4_FKM105, CX18 and 42CrMo4_Santus.

### d159
* **Date:** 2026-12-21
* **Topic:** unsourced Benedetti rows of `42CrMo4_Santus`
* **Status:** Active
* **Decision (maintainer, issue #24):** Santus 2018 and Benedetti 2022 stay one batch (d101, d105). The 9 plain torsion R = 0.1 failures and 2 run-outs credited to Benedetti 2022, which are not in that paper or its supplementary files, are kept and flagged in `Experimental_Data/PROVENANCE.md` until the data owner names their source.
* **Rationale:** neither the sources nor the data separate the two series; removing tests without evidence that they are wrong would be a data change without a source.
* **Effect:** none on the outputs.

### d160
* **Date:** 2026-12-21
* **Topic:** Braun et al. 2024 rows of `8_AISI316L` as their own batch
* **Status:** Active
* **Decision (maintainer, issue #24):** the 59 Braun et al. 2024 rows (hot-rolled 316L sheet; 14 plain R = 0 failures, 3 run-outs, 42 notched) leave `8_AISI316L` by its overlay (`drop_case`, with the R = 0 limit of the Braun Summary row) and form `27_AISI316L_Braun.xlsx`, built by `tools/build_braun_aisi316l.py` from the supplied workbook. Only the base material in plain specimens is kept (17 rows, as cached; E and nu Null, d056; Material class steel by overlay); the 42 notched rows are left out, and their 10 differences from Tables 5-6 of the paper are recorded in PROVENANCE. The plain rows reproduce Fig. 13(i) within digitisation (384.6 MPa and k = 7.84 against 387.8 MPa and 8.33).
* **Rationale:** Janssens' SA-312 tubes and Braun's sheet are different batches (d101); Braun's mean-stress tests were assessed with Janssens' constants.
* **Effect:** `IMPLEMENTATION_REVISION` 2026-12-21. `8_AISI316L` keeps Janssens' 17 failures and 10 run-outs with unchanged constants; its dataset fingerprint changes. `27_AISI316L_Braun` (14 failures, 3 run-outs) has no R = -1 limits, no Su/Sy and no bulk E/nu, so the methods that need them or an R = -1 uniaxial design set skip it; it is not in the homepage ranking. Derived data regenerated.

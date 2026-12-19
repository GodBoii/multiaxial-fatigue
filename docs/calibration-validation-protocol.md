# Calibration and independent-validation protocol

**Status:** Scientific review proposal for Issue #14. No production calibration procedure is changed by this document.

**Scope:** Multiaxial fatigue criteria implemented in `multifat`, initially for constant-amplitude loading and smooth specimens. The protocol applies per method, material identity and experimental campaign. It covers criterion-specific coefficients, fatigue-curve fitting and the provenance of independently assessed predictions.

## 1. Calibration principle

The **default** is the procedure prescribed by the original authors for the particular formulation implemented. This means reproducing their calibration equations, required experimental conditions, coefficient constraints and fitting objective on a new material, **not** copying numerical constants from a paper for an unrelated material.

An original procedure may be algebraic, based on specific fatigue limits, based on selected life curves, or based on a constrained optimisation. Where it prescribes no adjustable coefficient, no extra coefficient should be fitted merely to improve a benchmark. If the authors give multiple procedures, the implemented variant and the selected procedure must be identified explicitly.

The default cannot be marked `source_verified` unless the primary publication (or a documented, authoritative author clarification) actually supports its inputs, equations and objective. A repository adaptation must retain a different name and provenance. If the original procedure is unknown, inconsistent or unsupported by the available experiments, report `source_review_required` or `insufficient_calibration_data` rather than quietly using a generic optimiser.

## 2. Calibration inputs and fitted parameters

Keep separate:

1. **Measured material properties.** Examples include elastic modulus, Poisson's ratio, yield or tensile strength and experimentally established fatigue limits. These are supplied inputs with units, material and batch provenance; they are not automatically fit variables.
2. **Criterion-specific coefficients.** Examples in the current code include `k_FS`, `k_FI`, `L_LI`, `k_MGSE` and `a_MSWT`. Their calibration rules depend on the implemented criterion and its original source.
3. **Fatigue-curve parameters.** Basquin and strain-life coefficients, or a damage-parameter master curve, are a separate fitting task with its own observation-selection and validity requirements.
4. **Numerical controls.** Critical-plane grid resolution, search bounds, stopping tolerances and shear-amplitude rules must be recorded but are not material coefficients.

Do not estimate a missing physical property and label it as measured. Model-specific derived estimates, if scientifically permitted, must declare their equations and source. Calibrated criterion coefficients and fitted master curves must not be silently conflated.

## 3. Proposed user-selectable modes

| Mode | Selection and objective | Scientific interpretation |
| --- | --- | --- |
| `author` (default) | Use the original method's validated calibration selector, equations and objective. | Source-prescribed calibration on eligible material data. |
| `all_eligible` | Fit the explicitly designated free criterion coefficients using all *eligible experimental observations* from the permitted material/batch group. Declare the objective, weights and constraints. | User-forced optimisation, not automatically the original method's procedure. |
| `subset` | As above, but use a saved, explicit list of eligible observation IDs, loading conditions or named source groups. | User-forced subset optimisation with reproducible provenance. |
| `supplied` | Reuse explicitly provided constants after compatibility checks; do not fit them. | External or historically calibrated coefficients. |

The term "all available material properties" must not be interpreted as an instruction to optimise every property in the `Summary`. Users select *experimental observations* for fitting, and specify which criterion coefficients are free. The `all_eligible` mode does not mean fitting on every row regardless of loading mode, fatigue regime, material identity, missing tensors or censoring.

A user-forced mode may use all available proportional and non-proportional fatigue failures **only if** the model's objective is defined for them. A model whose source-defined calibration needs specific uniaxial/torsional properties cannot automatically exchange those for arbitrary multiaxial observations. An alternative multiaxial fitting objective must be explicitly identified as a repository choice.

The current `multifat-pipeline --constants` option supplies recorded coefficients; it is **not** an implementation of all four proposed modes. Software changes belong to subsequent, reviewed tasks.

## 4. Source, material and observation eligibility

Before fitting or assessing a criterion:

- Use one specified material identity, heat treatment and compatible experimental batch. Alternative source names are not evidence of equivalence. Keep unresolved identity/batch conflicts visible and prevent their use in pooled fitting unless explicitly accepted with a documented rationale. Coordinate the review with Issue #24.
- Record specimen geometry and exclusions. Notched specimens remain outside the present plain-specimen scope.
- Validate stress and strain components, units, harmonic load paths, load ratios and the definition of fatigue limits (amplitude versus range, reference cycles, and whether endurance is experimentally established).
- Preserve each observation's workbook, source row, reference, specimen/case ID, dataset fingerprint and failure/run-out status.
- Apply each original procedure's required loading-mode and stress-ratio selectors. Do not silently relax the allowed ratio or include a different loading mode. Any tolerance or allowed fallback needs explicit metadata and scientific approval.
- Treat run-outs as right-censored observations. They are **not** failures with life equal to the interruption cycle. Exclude them from ordinary failure-only regression and errors; include them in an estimation objective only if that objective explicitly handles censoring.
- Treat a fatigue-limit observation separately from a life observation. Survival up to a finite count does not establish an endurance limit.

Calibration subsets are selected deterministically and saved **before** evaluating prediction errors. If observations are added, corrected or removed, reconsider the fit and the calibration's compatibility fingerprint. Source/model revisions and optimisation settings must also be versioned.

## 5. Independent validation and fair comparisons

For each method and material, distinguish at least:

1. **Calibration fit**, evaluated on the observations used to estimate the constants or the master curve. Report these as in-sample, not independent predictive accuracy.
2. **Held-out evaluation**, on observations that were not used in *any* fitting step for the evaluated prediction. This applies both to criterion coefficients and to any downstream damage-parameter master curve.
3. **Source-prescribed versus user-optimised comparison**, reporting objective, observation count, fitted coefficients, eligible methods and prediction metrics on the *same* independent assessment set.

Use grouped validation by specimen batch, experimental campaign or publication source where trustworthy identifiers exist. Never split correlated replicates from one test campaign across training and validation merely to create more nominal folds. If independent material batches are not available, explicitly label within-batch validation and its limitations. For cross-material assessment, avoid fitting material-specific constants on observations of the held-out material unless the evaluation explicitly permits that transfer.

For fatigue-life methods, report native-life errors when the model predicts life itself, and master-curve-inverted life errors for damage-parameter methods, with the prediction basis clearly distinguished. For fatigue-limit methods, assess fatigue indices or limit-state measures; do not invent an unsupported S–N relationship. Mixed datasets require the separate assessment rules of Issue #18. Run-outs must not contribute ordinary life-error metrics.

**If `all_eligible` uses every failure observation available for one material, no independent within-material failure set remains.** Report training fit and, if possible, validation against a separate campaign, material batch or external dataset. Otherwise state that independent validation was unavailable.

### 5a. Independence levels in the outputs (decision d139)

Every result CSV ends with `Validation_level`:

| Level | Rows | Meaning |
|---|---|---|
| `design` | Flag = 0 | master-curve design set, tests behind a fitted constant, and the R = -1 reference limit states of a fatigue-limit dataset: in-sample |
| `within_batch` | Flag = 1 | assessed rows of the batch whose constants and master curve are used: unused by any fit of the result, but from the same batch |
| `cross_batch` | Flag = 1 of a transfer | assessed failures of another batch, with constants, design set and master curve of the design batch (`--design-material`, issue #71) |
| `runout` | Flag = 2 | censored, outside every error statistic |
| `out_of_scope` | Flag = 3 | a polygonal-path test (Paths sheet, d151) the model has no reduction for: no value, outside every fit and statistic |

The R = -1 fatigue limits are material properties, used as the original papers use them; they
may come from the same campaign as the assessed tests. `<MATERIAL>_validation.json` records the
level of the run, the definitions above and the source rows and references of the limits, so
this shared origin is disclosed rather than hidden. The tests behind each fitted constant are in
`<MATERIAL>_calibration.json` (`design_case_ids`). The ranking uses `within_batch`; a
`cross_batch` comparison is reported where independent batches exist (42CrMo4, Ti6Al4V; see
[the batch comparison](batch-comparison.md)).

## 6. Source-review inventory

The following entries describe the **current repository implementation or literature link**, not a completed verification of the original authors' calibration rules.

| Criterion / family | Repository behaviour or evidence | Primary-source verification needed |
| --- | --- | --- |
| Fatemi–Socie (`FS`) | The current calibrator fits `k_FS` through fatigue-scatter minimisation on selected reversed axial and torsional failures. | Fatemi & Socie (1988), DOI [10.1111/j.1460-2695.1988.tb01169.x](https://doi.org/10.1111/j.1460-2695.1988.tb01169.x). Verify the applicable variant, coefficient identification and curve-calibration sequence. The plane-selection convention may change the calibration procedure. |
| Findley (`FIN`) | `k_FI` is currently fitted with the same generic scatter objective; shear-amplitude definition is recorded. | Findley (1959), DOI [10.1115/1.4008327](https://doi.org/10.1115/1.4008327). Verify fatigue-strength inputs, normal/shear stress conventions and the calibration relation for this implementation. |
| Li (`LI`) | `L_LI` is fitted through the generic scatter objective. | Li et al. (2021), DOI [10.1016/j.euromechsol.2021.104353](https://doi.org/10.1016/j.euromechsol.2021.104353). Check the source's coefficient definition, constraints and required data. |
| MGSE and modified SWT (`MGSE_ZHU`, `MSWT`) | `k_MGSE` and `a_MSWT` can be fitted by scatter minimisation; the pipeline also provides a source-linked elastic `k_MGSE` estimate. | Zhu et al. (2018), DOI [10.1016/j.ijfatigue.2018.03.028](https://doi.org/10.1016/j.ijfatigue.2018.03.028). Resolved: `k_MGSE` is Eq. (12) as printed (d131; Table 3 values were chosen by trial and error and are not reproduced by it); `a_MSWT` has no formula in the source, which brings the tension and torsion DP-N curves together (Section 4.1), so scatter minimisation is its data form (`tests/methods/test_mswt.py`). |
| Fatigue-limit criteria | Several criteria derive coefficients from endurance limits, without optimising life scatter. | Verify each formula and its stress-ratio, mean-stress and endurance-limit conventions. Do not impose a universal life-based calibration. |
| Methods with native fatigue life (`MDC`, `MOREL`, `MMCCM`, etc.) | Native-life outputs and fitted material curves coexist with the generic damage-parameter framework. | Verify the original life model's parameter identification independently of any repository master curve. |
| `TVEIT2025` in open PR #21 | The proposed implementation uses hand-entered `A`, `C`, `K`, `L`; stage-2 calibration is not yet implemented. | Tveit et al. (2025), DOI [10.1016/j.mechmat.2025.105452](https://doi.org/10.1016/j.mechmat.2025.105452), notably the identification equations and independent identifiability of its constants. Keep this entry provisional until PR #21 is integrated. |

For every implemented criterion, create a source-audit entry containing the primary DOI, equation/table/page, parameter names and units, required observations, calibration objective, numerical constraints, supported formulations, and independent reproduction check. Mark each `source_verified`, `adaptation_documented`, `source_review_required` or `not_applicable`. Do not promote a method to source-verified on the basis of a similar published implementation or a passing software test alone.

## 6a. Author clarification, method names and calibration history

**Maintainer-approved calibration rule for Fatemi-Socie:** use fatigue-scatter minimisation on fully reversed axial and torsional failure data. This is a maintainer-defined specification, not a claim that the unavailable Fatemi-Socie (1988) original publication was independently reviewed. The first paper-level review of Findley, Li, MGSE and MSWT appears in [the primary-source audit](calibration-source-audit.md).

**Method call contract:** the name without a suffix must always resolve to the **declared default critical-plane selection of that criterion**, independently of how many alternatives the evaluator supports. `FS` selects the plane with maximum `gamma_a`; `FS_ext` explicitly selects the plane that maximises the complete FS damage parameter. `FIN` selects the maximum of the complete Findley parameter; `FIN_ext` is an explicit request for the complete-parameter maximum and should agree numerically with `FIN` where that is already the rule. No suffix means **author/approved plane selection**, not an unlabelled generic optimiser. Do not rely on an `_ext` suffix to decide which variant the method's author intended.

The existing `multifat-run --model FS` and `--model FIN` paths already follow these two default selections; `--model FS_ext` and `--model FIN_ext` select the explicit alternative. In contrast, `multifat-pipeline` currently exports both available variants regardless of the user's request, and the registry `get_models` does not itself treat suffixed names as separate model IDs. The future public API and pipeline must default to a **single** declared variant per requested method, accept a selected `_ext` (or explicit no-`_ext`) override, and offer a separately named opt-in `all_variants` mode for comparisons. This behavioural change is **not yet implemented**. Guard against conflicts with PR #21, which also changes `src/multifat/cli/pipeline.py`.

The proposed machine-readable field contract is recorded in [the draft JSON Schema v2](data/calibration-record-v2.schema.json). This is an implementation target, **not** the schema of the current pipeline's JSON sidecar.

**Immutable JSON history is mandatory.** Each calibration, including the automatic author-defined/default calibration and every user-forced `all_eligible` or `subset` fit, must have a distinct, reusable, **append-only calibration record**, not merely the mutable latest-run `<MATERIAL>_calibration.json` sidecar. A recalibration must never overwrite an earlier record even if the current input, method, numerical settings or subset has changed. Identical deterministic reruns may reuse the same scientific record if its identity and source hashes match exactly. The existing archive under `Calibrations/<material>/` should remain readable; do not silently migrate or reinterpret historical records.

For each record, retain:

- calibration ID, UTC timestamp, record schema version, author/maintainer/source-based procedure ID, DOI, equation/page and source verification status;
- criterion base name, **explicit resolved default or `_ext` variant**, version of the mathematical formulation, plane-selection and shear-amplitude algorithms;
- calibration mode (`author`, `all_eligible`, `subset` or `supplied`), fitted parameter names, units, initial/allowed bounds, fixed material inputs, their measured/estimated origins and source/batch identity;
- source workbook SHA-256, post-overlay dataset fingerprint and overlay identity, original source rows, selected observation/case IDs **per fitted coefficient**, and explicit reasons for excluded cases;
- type and definition of the optimisation objective, weighting and transformations, numerical algorithm, convergence settings, seed, diagnostics, status and uncertainty/identifiability;
- **separate** coefficient-fitting and master-curve design observations, fitted fatigue-law and master-curve parameters, and held-out validation-group IDs, so calibration leakage cannot be disguised as independent prediction;
- numerical result, warnings/fallbacks (never implicit), environment and Git revision, required data dependencies, and any parent calibration ID for reuse or adaptation.

**Implementation status (16 December 2026).** The pipeline archives every calibration as an append-only record `<archive>/<MATERIAL>/<calibration_id>.json` (issue #15: content-signature identity, exclusive creation, equivalent reruns reuse the record); the latest-run sidecar `<MATERIAL>_calibration.json` is the latest-run pointer and names its record, and the run report carries `calibration_id` with every result. Record schema 1.1 adds the `calibration_mode` of every run and a `procedures` block that states, per constant, the kind of procedure, its verification status against the source, the reference, the objective and search interval of scatter fits, and whether the workbook supersedes the value ([calibration workflow](calibration-workflow.md)). Per-coefficient observation IDs (`design_case_ids`), identifiability (`unidentified`, `plateau`, `at_bound`), data hashes and overlay identity, Git revision and implementation revision were already recorded; held-out observations are in `<MATERIAL>_validation.json` (d139). Not yet recorded: a `parent_calibration_id` for adapted records, and the full field set of the [draft schema v2](data/calibration-record-v2.schema.json).

## 7. Proposed comparison experiment for Issue #14

Before changing the production calibration, run a focused, reproducible comparison on representative datasets:

- **AISI316L**, using the final Janssens-corrected workbook (39 failures and 13 run-outs after the documented overlay). Separate Janssens and Braun material/campaign inputs where needed. The latest Janssens `R = -1` reference limits are 278.5 MPa tensile and 144 MPa torsional.
- **42CrMo4_Santus**, where axial and torsional fatigue data can support at least some of the existing calibration blocks, subject to source and batch checks.
- **Ti6Al4V / Ti6Al4V_Berto**, where the material-source separation must be made explicit before fitting or evaluating results.

For the methods whose original calibration is verified, evaluate (a) the authors' prescribed calibration, (b) `all_eligible` with a declared alternative objective, and (c) at least one predefined subset. Save selected observation IDs and grouped hold-out IDs for every fit. Compare fitted constants, fit residuals, independent prediction errors, sensitivity to the selection, eligibility failures and computation time. Never fabricate a validation result when all observations are used for fitting.

### 7a. First comparison: author procedures against scatter minimisation (decision d140)

`multifat-pipeline --calibration-mode author` calibrates the two constants whose original
procedure differs from production: `k_FI` by Findley (1959) Eq. (30) from the ratio of the R = -1
limits, and `L_LI` by Li et al. (2021) Eqs. (31)-(32) with the elastic torsion curve (lives still
from the master curve). `examples/calibration_experiment.py` runs FIN and LI with both strategies,
within batch and across batches (d139 levels); results in
`examples/data/calibration_experiment/` (revision 2026-12-14).

Constants:

| Run | k_FI scatter | k_FI author | L_LI scatter | L_LI author |
|---|---|---|---|---|
| 42CrMo4_Santus | 0.896 | 0.735 | 7.07 | 6.70 |
| Ti6Al4V_Berto | 0.451 | 0.816 | 3.73 | 3.24 |
| Ti6Al4V_Meneghetti | infeasible | 0.953 | infeasible | unavailable (torsion curve: 4 tests, 0.79 decades) |
| AISI316L | 0.098 | 0.060 | 0.78 | unavailable (torsion curve not identifiable) |

RMS of the load-equivalent error on the tests assessed under both strategies (n tests):

| Method | Level | Design -> target | n | scatter | author |
|---|---|---|---|---|---|
| FIN | within batch | Santus | 9 | 0.286 | 0.260 |
| FIN | within batch | Berto | 31 | 0.132 | 0.101 |
| FIN | cross batch | Santus -> FABEST | 79 | 0.271 | 0.280 |
| FIN | cross batch | Santus -> Reis | 25 | 0.232 | 0.242 |
| FIN | cross batch | Berto -> Meneghetti | 10 | 0.202 | 0.179 |
| LI | within batch | Santus | 9 | 0.179 | 0.196 |
| LI | within batch | Berto | 31 | 0.146 | 0.163 |
| LI | cross batch | Santus -> FABEST | 79 | 0.446 | 0.443 |
| LI | cross batch | Santus -> Reis | 25 | 0.406 | 0.404 |
| LI | cross batch | Berto -> Meneghetti | 10 | 0.201 | 0.212 |

Reading:

- Findley's own procedure uses no fatigue test, so under it the torsion failures are assessed
  too (Santus 18 against 9, Berto 39 against 31). On the tests both assess it is at least as
  accurate within batch, and within 0.01-0.02 across batches, in both directions. Its constant
  depends only on the R = -1 limits, whose provenance `<MATERIAL>_validation.json` records.
- Li's procedure gives a slightly larger error within batch (+0.017) and the same across batches
  (within 0.011); it needs an identifiable torsion curve, which Meneghetti and AISI316L lack.
- AISI316L and Meneghetti have no identifiable master curve, so neither criterion is assessed on
  them; only the constants are compared.
- Five assessments per method on two material families are not enough to choose a production
  default: the differences are of the order of the batch-to-batch differences of the same steel
  (see the batch comparison). Maintainer decision (15 December 2026): the author procedures stay
  optional (`--calibration-mode author`); production keeps scatter minimisation.

## 8. Required calibration record

A future method-calibration record should capture at least:

- method ID, implemented formulation/version, primary reference and verification state;
- mode, optimisation objective, parameter bounds, constraints, weighting, algorithm, random seed (where applicable) and numerical settings;
- input workbook and immutable content identity, material/batch identity, measured/estimated property origins and units;
- exact calibration and independent-validation observation IDs, source references, selection predicates and exclusion reasons;
- separate criterion-coefficient and master-curve fitting stages, their data use, parameters, status, uncertainty/identifiability and reasons for failure;
- run-out/censoring treatment, fatigue-life or fatigue-limit metric definitions, software revision and compatible existing calibration IDs.

Do not overwrite historical records or silently reuse an incompatible material or formulation. Invalid source matching, missing required test types or a non-identifiable objective should produce an explicit diagnostic rather than a seemingly successful default fit.

## 9. Suggested subsequent software tasks

Following scientific review and the primary-source audit, prepare independently reviewable development work:

1. Add method-level calibration descriptors, default-variant resolution and source-verification status without altering the implemented equations.
2. Provide a deterministic observation/group selector and persistent training/validation split manifests.
3. Implement the source-prescribed calibrators method by method, with primary-source reproduction tests.
4. Add explicit `author`, `all_eligible`, `subset` and `supplied` controls with parameter/objective compatibility checks.
5. Keep model-constant fitting separate from master-curve fitting and ensure independent validation excludes both sets of design observations.
6. Implement an append-only, source-backed calibration JSON history with immutable records (including the default), explicit variant, data hashes, fitting subsets and latest-run pointers; produce matched comparison reports and run-out diagnostics.
7. Coordinate classification and comparison semantics with Issue #18; coordinate batch identity checks with Issue #24.

**Review gate:** Issue #14 should remain open until author procedures are source-verified and the requested representative-material comparison has been performed. This document establishes the initial scientific protocol but does not yet satisfy those acceptance criteria.

## Related repository material

- [Current calibration workflow](calibration-workflow.md)
- [Method audit and implemented coefficient origins](method-audit.md)
- [Experimental-data and assessment rules](dataset-workflow.md)
- [Calibration record archive](../Calibrations/README.md)
- [Primary-reference catalogue](bibliography.md)

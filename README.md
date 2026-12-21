# multifat: a traceable library of multiaxial fatigue criteria

[![Quality checks](https://github.com/andreachiocca/multiaxial-fatigue/actions/workflows/quality.yml/badge.svg)](https://github.com/andreachiocca/multiaxial-fatigue/actions/workflows/quality.yml)
![Python 3.10-3.13](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

`multifat` implements published multiaxial high-cycle fatigue criteria (critical-plane, invariant,
integral and energy-based), checks each against its original paper, and runs all of them on the same
experimental datasets. One command on a workbook of fatigue tests returns every model's damage
parameter, predicted life and error statistics.

The project supports **FABER Working Group 4.3**
([WG4.3 activities](https://faber-cost.eu/wg4-fatigue-estimation-categories/wg4-3-multiaxial-high-cycle-fatigue/))
on its review article in multiaxial fatigue assessment, still in preparation. Scope:
constant-amplitude, mainly high-cycle fatigue of plain (smooth) specimens under proportional and
non-proportional loading, without notches, cracks or significant stress gradients.

![Findley damage over all material planes](docs/images/critical_plane_sphere.png)

*A critical-plane criterion evaluates the damage on every material plane and selects the most
damaged one ($\mathbf{n}^*$); here Findley under in-phase and 90° out-of-phase tension-torsion. All
methods are then compared on one scale: see the [method ranking](#which-criterion-misjudges-the-load-least).*

## Quick start

See [method-level comparison capabilities](docs/comparison-capabilities.md) for which models support direct fatigue-life predictions, calibrated life estimates, and meaningful DP-based errors. Use `multifat-compare --plot-kind life`, `--plot-kind damage`, or `--plot-kind both` to choose the output figures.

> [!TIP]
> For an end-to-end walkthrough covering input data preparation, command-line workflows, and Python API usage, see the **[User Guide](docs/user-guide.md)**.

Python 3.10+ and [uv](https://docs.astral.sh/uv/), from the repository root:

```bash
uv sync
uv run multifat-pipeline --material Al7075_T6 --jobs 4
```

`multifat-pipeline` takes a workbook path, `--material NAME` (the file name without its ordering
number, e.g. `AISI316L` for `8_AISI316L.xlsx`) or `--all`. For each material it

1. validates the workbook against the [workbook format](docs/workbook-format.md) and writes
   `<MATERIAL>_validation.txt`;
2. calibrates only the constants that the models need and the workbook lacks, writing them to
   `<MATERIAL>_calibration.json` with the run's provenance (workbook hash, failure-only
   `failure_fingerprint`, code revision, settings). The workbook is never modified; `--constants
   FILE` reads them from a `Calibrations/` record or an earlier sidecar instead;
3. runs each selected model's declared default variant unless another is requested. Use
   `--all-variants` to compare available `_ext` variants as well. Run-outs stay censored
   observations (`Flag = 2`), outside every fit and statistic; a polygonal-path test that a model
   cannot evaluate is written with no value, as `Flag = 3` in the life CSVs and
   `Validation_level = out_of_scope` in the fatigue-index CSVs (d151); every row keeps its specimen
   and observation identity;
4. compares the results (statistics, plots and LaTeX tables) and, across workbooks, writes the
   method-by-material eligibility matrix.

A workbook of fatigue-limit states only (every plain row a run-out at the endurance basis, both
R = -1 limits in the Summary) is assessed by each model's fatigue index error instead of a life
curve (`FatigueLimit/`). `multifat-compare --common-methods A B` compares methods on the failures
they all assess. See [dataset workflow](docs/dataset-workflow.md).

Outputs go to `Results/current/`. A model that cannot run on a material (missing constants,
unidentifiable fit) is listed as skipped in `<MATERIAL>_run_report.tsv` with its reason. The others
still run.

Run single steps with `multifat-run --model BP --material Al7075_T6` (workbook constants only),
`multifat-calibrate` or `multifat-compare`. Use [`multifat-rank`](docs/user-guide.md#4-cross-material-ranking-multifat-rank)
to rank criteria from existing per-test results. Without uv, `python -m pip install -e .` installs
the same console scripts. The numbered scripts in `scripts/` (from
`scripts/0_calibrate_material_params.py` to `scripts/3_pipeline.py`) are thin shims for them.

### Python API

```python
import numpy as np
from multifat.models.registry import get_models

model = get_models(["BP"])[0]
zero = np.zeros((3, 3))
axial_amplitude = np.diag([240.0, 0.0, 0.0])
result = model.evaluate_case(
    S0=axial_amplitude, S1=-axial_amplitude, E0=zero, E1=zero,
    params={"Sigm1": 240.0, "Taum1": 145.0, "Sig0": 400.0, "Tau0": 265.0},
    harmonics={"S_mean": zero, "S_sin": axial_amplitude, "S_cos": zero},
)
print(f"BP utilization: {result.values['']:.6f}")  # 1.000000
```

Stresses are in MPa. Reversed strengths are amplitudes and R = 0 strengths are maximum stresses.
`model.evaluate_case(...)` returns a `CaseResult` holding the scalar **Damage Parameter ($DP$)**:
an equivalent stress in MPa for stress models such as Findley and Crossland, an energy density in
MJ/m³ for SWT, a dimensionless fatigue index for endurance criteria such as BP and CAIM. Fatigue
life $N_f$ comes from mapping $DP$ through the material's calibrated uniaxial Basquin curve
($DP = A \cdot N_f^b$), or from the method's native life law where the source gives one (MDC,
MMCCM, MOREL, TVEIT2025, LIUMAHADEVAN, BOLCHOUN). See [BP/CAIM usage](docs/bp-caim-usage.md) and
[architecture](docs/architecture.md).

## Results at a glance

The homepage figures share one visual system (`examples/style.py`): one validated, colour-blind
safe palette, one type family, one title layout. They are redrawn with one command:

```bash
uv run python examples/generate_gallery.py
```

### Where the criteria disagree
Fatigue limit envelopes ($\sigma_a / \sigma_{-1}$ vs $\tau_a / \tau_{-1}$) for fully reversed,
in-phase tension-torsion, calibrated on the 42CrMo4_Santus fatigue limits ($\sigma_{-1} = 433$ MPa,
$\tau_{-1} = 344$ MPa). The criteria agree at the two calibration points and part company in
between: the maximum shear stress criterion, calibrated on $\sigma_{-1}$ alone, misses $\tau_{-1}$
by 37 %.

![Fatigue limit envelopes](docs/images/fatigue_limit_envelopes.png)

### Which criterion misjudges the load least?
Every method on every dataset, on one scale: the load-equivalent error $e_L = \ln(1/s^*)$,
where $s^*$ is the factor on the whole load at which the method predicts the observed life. Unlike
the life error, it does not grow with the flatness of the S-N curve nor with the degree of the damage
parameter, and it also covers native-life methods ([comparison capabilities](docs/comparison-capabilities.md#load-equivalent-error-the-cross-method-ranking-metric)).
Cells give the RMS of $e_L$ on the assessed tests (bias and scatter; 0.10 is a typical 10 % load
misjudgement); rows are ordered by mean rank on the life datasets. Constants and master curves are
calibrated on each dataset's uniaxial R = -1 tests (on its torsion tests for MWHS, as in its source),
so this is a like-for-like comparison, not an independent validation
([issue #14](https://github.com/andreachiocca/multiaxial-fatigue/issues/14)).

- **Life datasets** (left block): $e_L$ on the assessed failures. On Ti6Al4V_Berto all assessed
  tests are torsional. Ti6Al4V_Meneghetti is not shown: only MOREL, which has its own life law, is
  scored there, because its design tests (6 axial failures over 0.39 decades of life) do not
  identify a master curve ([issue #74](https://github.com/andreachiocca/multiaxial-fatigue/issues/74)).
- **Fatigue-limit datasets** (right block, decisions d110 and d118): a limit state has the same
  error, $e_L = \ln(1 + FI_{load})$, where $FI_{load} = 1/s - 1$ is the stress-scaled fatigue index.
  The pure R = -1 axial and torsion limits are $\sigma_{-1}$ and $\tau_{-1}$, inputs of the limit
  criteria, so they are left out; multiaxial and mean-stress limits are assessed. These datasets
  rest on 3 to 25 assessed limit states (3 for CX18), so the block has its own mean rank. Ti6Al4V_Delahay
  keeps only two assessed limit states and is not shown.
  CX18 (the XC18 steel of Lasserre & Froustey 1992) enters with its corrected data (d121).
  34Cr4 is split into its three batches (d129). 25CrMo4 rests on data still to be checked against
  its source: its limit states are finite-cycle survivals and its pressure channels are unverified. GGG60 is left out until its
  data error is resolved
  ([issue #24](https://github.com/andreachiocca/multiaxial-fatigue/issues/24)).

Data in `examples/data/load_error_ranking.csv`, rebuilt with `examples/build_load_error_ranking.py`:

![Method ranking by the load-equivalent error](docs/images/load_error_ranking.png)

### Same steel, another batch

A designer rarely has fatigue tests on the very batch of the component. Three laboratories tested
the same 42CrMo4 +QT steel (Santus: Su = 875 MPa; Reis and FABEST: about 1100 MPa). Every method
was calibrated on one batch and used to predict the tests of another:

- constants from the **weaker** batch (Santus) misjudge the load of the stronger batches by
  **+26–28 %**, on the safe side;
- constants from a **stronger** batch predict the Santus tests **non-conservatively**
  (−10 % from Reis, −15 % from FABEST);
- the two high-strength batches transfer well into each other (−2 % and +11 %).

For this one steel, predicting the Santus tests from another batch needed a further margin of
about 13–23 % on the load (two transfers, 18 tests); it is an example of the size of the effect,
not a general design margin. The same analysis
covers Ti6Al4V (two batches) in the [cross-batch comparison](docs/batch-comparison.md)
([issue #71](https://github.com/andreachiocca/multiaxial-fatigue/issues/71)).

![Constants from another batch of the same steel](docs/images/batch_transfer.png)

## Method coverage

<!-- METHOD_NAVIGATION_START -->

**65 missing method candidates** are available to explore: 53 have preliminary A/B feasibility (a new criterion or manageable extensions). Pick by scientific interest and available references/data; an off-roadmap proposal is welcome.

Browse contribution opportunities by family: [Critical plane](docs/METHOD_INDEX.md#family-critical-plane) · [Energy based](docs/METHOD_INDEX.md#family-energy-based) · [Integral and hybrid](docs/METHOD_INDEX.md#family-integral-and-hybrid) · [Invariant based](docs/METHOD_INDEX.md#family-invariant-based) · [Mesoscopic and damage](docs/METHOD_INDEX.md#family-mesoscopic-and-damage) · [Nonlocal and gradient](docs/METHOD_INDEX.md#family-nonlocal-and-gradient) · [Probabilistic](docs/METHOD_INDEX.md#family-probabilistic) · [Specialized](docs/METHOD_INDEX.md#family-specialized) · [Strain based](docs/METHOD_INDEX.md#family-strain-based) · [Stress based](docs/METHOD_INDEX.md#family-stress-based) · [Tensor and path based](docs/METHOD_INDEX.md#family-tensor-and-path-based). The [method taxonomy](docs/METHOD_TAXONOMY.md) classifies every record by how it reduces the multiaxial history to a scalar (issue #61).

**Available in the current API:** [FS](METHODS.md#i_fs), [FIN](METHODS.md#i_fin), [SWT](METHODS.md#i_swt), [MATAKE](METHODS.md#i_matake), [MCD](METHODS.md#i_mcd), [MGSE_YU](METHODS.md#i_mgse_yu), [MGSE_ZHU](METHODS.md#i_mgse_zhu), [MSWT](METHODS.md#i_mswt), [MKBM](METHODS.md#i_mkbm), [LIU2021](METHODS.md#i_liu2021), [LI](METHODS.md#i_li), [GSE](METHODS.md#i_gse), [GSA](METHODS.md#i_gsa), [BP](METHODS.md#i_bp), [CAIM](METHODS.md#i_caim), [CARSPA](METHODS.md#i_carspa), [DANGVAN](METHODS.md#i_dangvan), [OTT](METHODS.md#i_ott), [SWTD](METHODS.md#i_swtd), [CROSSLAND](METHODS.md#n01), [SINES](METHODS.md#n02), [PAPADOPOULOS](METHODS.md#n03), [MWCM](METHODS.md#n04), [WANG2022](METHODS.md#n05), [ZHANGYAO](METHODS.md#n06), [GAM](METHODS.md#n08), [MATSUBARA](METHODS.md#n09), [NINIC](METHODS.md#n11), [GOLOS](METHODS.md#n13), [SIH](METHODS.md#n15), [LIUMAHADEVAN](METHODS.md#n16), [WANG2018](METHODS.md#n17), [KHALIJ](METHODS.md#n19), [VHN](METHODS.md#n20), [SSF](METHODS.md#n24), [KUJAWSKI2021](METHODS.md#n26), [MWHS](METHODS.md#n28), [PBP](METHODS.md#n37), [BOLCHOUN](METHODS.md#n53), [TVEIT2025](METHODS.md#c02), [PI](METHODS.md#g02), [KAKUNO](METHODS.md#g04), [MMP](METHODS.md#g05), [MDC](METHODS.md#g06), [MMMH](METHODS.md#g07), [COIN](METHODS.md#g08), [VSE](METHODS.md#g15), [EK](METHODS.md#g16), [MMCCM](METHODS.md#g22), [MOREL](METHODS.md#g23), [RFB](METHODS.md#g41), [LIU2025](METHODS.md#n58), [PDS_SWT](METHODS.md#n59), [PDS_FS](METHODS.md#n60). Each link states the implemented scope and evidence; active does not automatically mean source completeness is established.

<!-- METHOD_NAVIGATION_END -->

Most registered methods have a paper-reproduction test in `tests/methods/` that checks them against
their original publication (transcribed tables in `tests/data/papers/`, each citing DOI, table and
page). For MGSE_YU, LI, MGSE_ZHU and MSWT, whose sources print no per-test predictions, the tests
check the implemented equations against the life relations and constants of the papers; part of
Zhu et al.'s Table 3 is not reproduced (strict `xfail`, decision d131 and the MSWT guide).
Departures from the source (shear-amplitude rule, elastic strains, repository adaptations) are
listed per method in the [method audit](docs/method-audit.md) and the
[complete catalogue](METHODS.md).

The [method guides](docs/method-guides/README.md) document all 54 currently registered criteria
one by one: the published equations, what the code computes and where it departs from the source,
the calibration, and a worked example whose numbers are checked by the test suite.

<!-- METHOD_PROGRESS_START -->

| Approach | Fully implemented¹ | Partial | Missing | Requires review | Withdrawn | Total |
| --- | --- | --- | --- | --- | --- | --- |
| Invariant | 16 | 0 | 14 | 0 | 0 | 30 |
| Critical plane | 25 | 1 | 16 | 5 | 1 | 48 |
| Integral | 6 | 0 | 1 | 0 | 0 | 7 |
| Incremental | 0 | 0 | 4 | 0 | 0 | 4 |
| Load path | 0 | 0 | 2 | 0 | 0 | 2 |
| Unclassified / pending review | 0 | 0 | 28 | 0 | 0 | 28 |
| **TOTAL** | 47 | 1 | 65 | 5 | 1 | 119 |

<!-- METHOD_PROGRESS_END -->

**Complete** means the essential components are implemented and tested within the stated repository
scope, which may include documented adaptations. **Partial** means known essential gaps, and those
methods are disabled. **Requires review** means active code whose source completeness is not
established. A passing test is numerical verification, not independent validation against
experimental data.

<!-- METHOD_RECONCILIATION_START -->

The catalogue contains **65 missing method/scoped candidates**; the roadmap selects **6** for an initial, dependency-aware programme. The other **59 remain available for proposals**. The complete index retains **164 research records**, including **119 identifiable method/scoped records** and **45 bundles, related sources, unresolved overlaps/leads and wider workstreams** outside that progress denominator. These are not 164 independent fatigue theories.

<!-- METHOD_RECONCILIATION_END -->

The [count reconciliation](docs/COUNT_RECONCILIATION.md) accounts for every catalogue ID. The
[method index](docs/METHOD_INDEX.md) lists missing methods by family, with references and loading
scope. The [roadmap](ROADMAP.md) gives the suggested order. `docs/catalogue/methods.json` is the
source of truth.

## Add a method

1. Pick an ID in the [catalogue](METHODS.md) or the [roadmap](ROADMAP.md) (off-roadmap proposals are
   welcome) and read its original paper. Check the
   [external implementations](docs/EXTERNAL_IMPLEMENTATIONS.md) first, keeping their licences in
   mind.
2. Put a critical-plane criterion in `src/multifat/models/cp_methods/`, a direct one in
   `invariant_methods/`, `energy_based_methods/` or `integral_methods/`, and register it in
   `src/multifat/models/registry.py`. The interfaces are in
   [adding methods](docs/adding-methods.md).
3. Add a paper-reproduction test in `tests/methods/` and the citation in
   `src/multifat/models/references.py`, then update the catalogue and regenerate the docs.
4. Follow [CONTRIBUTING](CONTRIBUTING.md) for the checks and the evidence a PR needs.

## Add a workbook

1. Copy an existing workbook in `Experimental_Data/` and name it after the material (an ordering
   number such as `16_` may precede the name).
2. Fill the `Summary` sheet and one `Dataset` row per test. Only Young's modulus and Poisson's
   ratio are required. Without them only stress-only models run, and each other constant is needed
   only by the models that use it. The [workbook format](docs/workbook-format.md) lists the headers,
   units and required constants. The design set needs at least two uniaxial R = -1 tests with
   distinct lives.
3. Run `uv run multifat-pipeline --material <MATERIAL>` and read `<MATERIAL>_validation.txt` and
   `<MATERIAL>_run_report.tsv`.
4. Record where every value comes from (paper, table, page) in
   [Experimental_Data/PROVENANCE.md](Experimental_Data/PROVENANCE.md).

## Software map

| Component | Responsibility |
|---|---|
| `src/multifat/cli/` | `multifat-pipeline`, `-calibrate`, `-run`, `-compare` (shims `scripts/0_`-`scripts/3_*.py`) |
| `src/multifat/imp/`, `src/multifat/planes/` | Workbook contract and import (`imp/schema.py`); candidate planes |
| `src/multifat/models/` | Criteria, plane adapter, registry and source metadata |
| `src/multifat/eval/` | Plane search, calibration, material fits, life curves, fatigue index error, material sensitivity to non-proportional loading ([guide](docs/np-sensitivity.md)) |
| `src/multifat/report/` | CSV export, observation identities and common subsets |
| `src/multifat/history/` | General load histories: time-history contract, rainflow, events, damage per event and Miner accumulation into a life, and an assessment table per FE node ([spec](docs/load-histories.md)) |
| `src/multifat/fe/` | FE histories: CSV exchange, Abaqus nodal reports, Ansys text and optional native solid RST conversion, HDF5 store and VTK importer ([CSV and solver importers](docs/fe-csv-format.md#solver-importers), [file spec](docs/fe-input-format.md); extras `fe`, `ansys`) |
| `tests/` | Paper reproductions, analytical and regression tests, optional material sweep |
| `tools/` | Doc generators, documentation check, regression snapshot, dataset install and audit |

A harmonic load cycle is represented by mean, sine and cosine 3×3 stress tensors. Elastic strains
follow from the workbook E and ν. Critical-plane methods search the plane with a grid plus
analytical seeds and local refinement. See [architecture](docs/architecture.md) for the structure
and [notation](docs/notation.md) for the symbols.

## Scope and maturity

Single-frequency harmonic cycles, elastic strains, damage-parameter assessment, a fitted life curve
per method and native life laws where the source gives one (MDC, MMCCM, MOREL, TVEIT2025,
LIUMAHADEVAN, BOLCHOUN). General periodic
paths, variable amplitude, plasticity, notches and gradients, and probabilistic methods are future
work, and the corresponding catalogue entries stay listed. Out-of-phase shear ranges follow each
source where it prescribes one (longest chord for FS, MKBM, LI, LIU2021, MWCM, MMCCM, VSE, MWHS,
LIU2025 and ZHANGYAO; the circumscribed circle, equal to it for one harmonic, for MATAKE and MCD, as
restated by Papadopoulos et al. (1997)). The other critical-plane methods keep the RSS convention; `--shear-amplitude-algorithm` selects another amplitude.

The CSVs in `Results/archive/pre-audit/` predate the numerical audit and are kept as history only
(see [Results/README.md](Results/README.md)). The experimental collection is the revised
October 2026 set (upstream 71eaac3, 15 workbooks, of which 7 fatigue-limit sets and 2 notched-only), plus `16_42CrMo4_FABEST` from the FABEST database (doi:10.5281/zenodo.23359038) and the fatigue-limit
set `17_Ti6Al4V_Delahay`, built from Delahay & Palin-Luc 2006 (doi:10.1016/j.ijfatigue.2005.06.048),
and the life set `18_Al7075_T651_Wang` (52 tension-torsion tests with mean stresses), built from
Wang et al. 2018 (doi:10.1016/j.tafmec.2017.10.007), and the life set `19_42CrMo4_FABEST_bar`
(the FABEST mean-stress series on solid bars, R = 0, 0.3, -2, -5).
The fatigue-limit set `20_34CrNiMo6_Pallares` (axial and torsional strengths with mean stresses at
2e6 cycles) is built from Pallares-Santasmartas et al. 2018 (doi:10.3390/met8040213 and
doi:10.1016/j.ijfatigue.2018.04.008).
The life set `23_Al2024_T3_Gates` (52 fully reversed tension-torsion tests on 2024-T3 tubes) is
built from Gates & Fatemi 2017 (doi:10.1016/j.ijfatigue.2017.03.042).
The life set `24_Al6082_T6_Susmel` (44 bending-torsion tests on 6082-T6, in and out of phase) is
built from Susmel & Petrone 2003 (doi:10.1016/S1566-1369(03)80006-7).
The life set `25_Al7075_T651_Karolczuk` (82 bending-torsion tests on 7075-T651, in phase) is
built from Karolczuk, Kluger & Palin-Luc 2021 (doi:10.1016/j.ijfatigue.2021.106174).
The life set `26_Cr5_WorkRoll_Kim` (42 tension-torsion tests on a 5 % Cr work roll steel, all with
triangular waveforms, given as closed polygonal paths in a `Paths` sheet) is built from Kim et al.
2004 (doi:10.1016/j.ijfatigue.2003.11.005); `23_Al2024_T3_Gates` also holds the 4 triangular-path
tests of Fig. 5 since d153.
The Braun et al. 2024 rows of `8_AISI316L` (hot-rolled 316L sheet, R = 0) are the separate set
`27_AISI316L_Braun` since d160; `8_AISI316L` keeps Janssens' tubes.
The provenance of each workbook, with its open questions, is in
[Experimental_Data/PROVENANCE.md](Experimental_Data/PROVENANCE.md).

## Development

```bash
uv run pytest
uv run ruff check .
uv run black --check .
uv run python tools/generate_method_docs.py --check
uv run python tools/generate_workbook_docs.py --check
uv run python tools/check_docs.py
```

CI runs these on Python 3.10-3.13 (plus Windows on 3.12). A change that can alter numerical outputs
also needs `uv run python tools/regression_snapshot.py run/compare` (see
[CONTRIBUTING](CONTRIBUTING.md)). The research provenance behind the catalogue (51-publication
review, assessment, saved bibliographic records) is frozen in
[docs/research](docs/research/README.md). Changes are listed in the [CHANGELOG](CHANGELOG.md), and project decisions in the [decision log](docs/decision-log.md).

## Licence and citation

Copyright (c) 2026 Andrea Chiocca, Michele Sgamma and Tommaso Grossi. `multifat` is released under
the [MIT License](LICENSE). No copyrighted article PDFs are distributed here. When referencing
calculations, cite the software as described in [CITATION.cff](CITATION.cff) with the exact commit,
together with each criterion's original publication from the catalogue.

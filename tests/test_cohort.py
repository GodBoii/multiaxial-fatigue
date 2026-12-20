"""Tests for the frozen v15 comparison cohort, shared-ID scoring and article tables."""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from examples.freeze_v15_cohort import (  # noqa: E402
    DEFAULT_OUT_DIR,
    check_frozen_cohort,
    write_frozen_cohort_outputs,
)
from multifat.report.cohort import (
    FrozenCohort,
    freeze_cohort,
    score_frozen_cohort,
)


def _make_life_csv(
    path: Path,
    *,
    method: str,
    material: str,
    assessed_ids: list[tuple[str, str]],
    extra_ids: list[tuple[str, str]] = (),
    assessed_errors: list[float] | None = None,
    extra_errors: list[float] | None = None,
    assessed_flags: list[int] | None = None,
    nf_pred: list[float] | None = None,
    validation_level: str = "within_batch",
) -> None:
    rows = []
    for i, (spec, obs_id) in enumerate(assessed_ids):
        err = 0.10 if assessed_errors is None else assessed_errors[i]
        flg = 1 if assessed_flags is None else assessed_flags[i]
        pred = 1e5 if nf_pred is None else nf_pred[i]
        rows.append(
            {
                "Method": method,
                "Material": material,
                "Specimen_id": spec,
                "Observation_id": obs_id,
                "Flag": flg,
                "Error_load": err,
                "Nf_exp": 1e5,
                "Nf_expected": pred,
                "Validation_level": validation_level if flg == 1 else "design",
            }
        )
    for i, (spec, obs_id) in enumerate(extra_ids):
        err = 0.90 if extra_errors is None else extra_errors[i]
        rows.append(
            {
                "Method": method,
                "Material": material,
                "Specimen_id": spec,
                "Observation_id": obs_id,
                "Flag": 1,
                "Error_load": err,
                "Nf_exp": 1e5,
                "Nf_expected": 1e5,
                "Validation_level": validation_level,
            }
        )
    pd.DataFrame(rows).to_csv(path, index=False)


def test_freeze_cohort_susmel_gates_and_exclusions(tmp_path: Path) -> None:
    """Susmel pins Tables 4-5 (28 tests), Gates pins 24 shared tests, exclusions recorded."""
    cohort = freeze_cohort(
        ("Al6082_T6_Susmel", "Al2024_T3_Gates", "Ti6Al4V_Meneghetti", "Ti6Al4V_Delahay"),
        cohort_id="v15-test",
    )
    by_mat = {m.material: m for m in cohort.materials}

    susmel = by_mat["Al6082_T6_Susmel"]
    assert susmel.assessment == "fatigue_life"
    assert susmel.n_total == 44
    assert susmel.n_reference_axial == 8
    assert susmel.n_reference_torsion == 8
    assert susmel.n_out_of_scope_polygon == 0
    assert susmel.n_runouts == 0
    assert susmel.n_assessed == 28
    assert susmel.cohort_status == "included"
    assert len(susmel.assessed_observations) == 28
    assert len(susmel.excluded_observations) == 16
    assert susmel.workbook_sha256
    assert susmel.dataset_fingerprint

    gates = by_mat["Al2024_T3_Gates"]
    assert gates.n_total == 49
    assert gates.n_reference_axial == 6
    assert gates.n_reference_torsion == 15
    assert gates.n_out_of_scope_polygon == 4
    assert gates.n_runouts == 3
    assert gates.n_assessed == 24
    assert gates.cohort_status == "included"

    assert by_mat["Ti6Al4V_Meneghetti"].n_assessed == 0
    assert by_mat["Ti6Al4V_Meneghetti"].cohort_status == "excluded"

    assert by_mat["Ti6Al4V_Delahay"].n_assessed == 2
    assert by_mat["Ti6Al4V_Delahay"].cohort_status == "excluded"

    # JSON round-trip is lossless
    manifest_path = cohort.write_json(tmp_path / "cohort_manifest.json")
    loaded = FrozenCohort.from_json(manifest_path)
    assert loaded == cohort


def test_score_frozen_cohort_shared_ids_exclusions_and_cross_batch(tmp_path: Path) -> None:
    """Methods are scored strictly on shared IDs; incomplete/non-finite/cross-batch excluded."""
    cohort = freeze_cohort(("Al6082_T6_Susmel",), cohort_id="v15-unit", min_coverage=1)
    susmel = cohort.materials[0]
    shared = [(r.specimen_id, r.observation_id) for r in susmel.assessed_observations]
    torsion_refs = [
        (r.specimen_id, r.observation_id)
        for r in susmel.excluded_observations
        if r.loading_role == "reference_torsion"
    ]
    assert len(shared) == 28
    assert len(torsion_refs) == 8

    res_dir = tmp_path / "snap"
    res_dir.mkdir()

    # CROSSLAND has Flag=1 on both the 28 shared tests (err=0.10) AND the 8 torsion refs (err=0.90)
    _make_life_csv(
        res_dir / "CROSSLAND_Al6082_T6_Susmel.csv",
        method="CROSSLAND",
        material="Al6082_T6_Susmel",
        assessed_ids=shared,
        extra_ids=torsion_refs,
        assessed_errors=[0.10] * 28,
        extra_errors=[0.90] * 8,
    )
    # FS has Flag=1 only on the 28 shared tests (err=0.20)
    _make_life_csv(
        res_dir / "FS_Al6082_T6_Susmel.csv",
        method="FS",
        material="Al6082_T6_Susmel",
        assessed_ids=shared,
        assessed_errors=[0.20] * 28,
    )
    # BOLCHOUN uses 1 of the 28 shared tests as design (Flag=0) -> excluded
    _make_life_csv(
        res_dir / "BOLCHOUN_Al6082_T6_Susmel.csv",
        method="BOLCHOUN",
        material="Al6082_T6_Susmel",
        assessed_ids=shared,
        assessed_flags=[0] + [1] * 27,
    )
    # SINES has 1 non-finite Error_load and +inf life prediction -> excluded from load, kept in life diag
    _make_life_csv(
        res_dir / "SINES_Al6082_T6_Susmel.csv",
        method="SINES",
        material="Al6082_T6_Susmel",
        assessed_ids=shared,
        assessed_errors=[float("nan")] + [0.15] * 27,
        nf_pred=[float("inf")] + [1e5] * 27,
    )
    # MATAKE marked cross_batch -> rejected from within-batch ranking
    _make_life_csv(
        res_dir / "MATAKE_Al6082_T6_Susmel.csv",
        method="MATAKE",
        material="Al6082_T6_Susmel",
        assessed_ids=shared,
        validation_level="cross_batch",
    )
    # TVEIT2025 is in RANKING_HOLD -> rejected
    _make_life_csv(
        res_dir / "TVEIT2025_Al6082_T6_Susmel.csv",
        method="TVEIT2025",
        material="Al6082_T6_Susmel",
        assessed_ids=shared,
    )

    ev = score_frozen_cohort(res_dir, cohort, seed=0, n_boot=50, paired_n_boot=50)
    scored = ev.cell_stats_life.set_index("Method")
    assert set(scored.index) == {"CROSSLAND", "FS"}
    # CROSSLAND's 0.90 errors on the 8 torsion reference tests MUST NOT enter its RMS
    assert scored.loc["CROSSLAND", "n"] == 28
    assert np.isclose(scored.loc["CROSSLAND", "rms"], 0.10)
    assert scored.loc["FS", "n"] == 28
    assert np.isclose(scored.loc["FS", "rms"], 0.20)

    excl = ev.exclusions.set_index("Method")["Reason"].to_dict()
    assert excl["BOLCHOUN"] == "missing_shared_assessed_ids"
    assert excl["SINES"] == "nonfinite_error_load"
    assert excl["MATAKE"] == "cross_batch_excluded"
    assert excl["TVEIT2025"] == "ranking_hold"

    # Life diagnostics still report SINES's +inf prediction on the shared cohort
    sines_diag = ev.life_diagnostics[ev.life_diagnostics["Method"] == "SINES"].iloc[0]
    assert int(sines_diag["n_life"]) == 28
    assert int(sines_diag["n_inf_pred"]) == 1
    assert not bool(sines_diag["in_load_ranking"])

    # Output writing + integrity check + tamper detection
    out_dir = tmp_path / "frozen_out"
    write_frozen_cohort_outputs(ev, out_dir)
    assert check_frozen_cohort(out_dir) == []
    assert (out_dir / "tables" / "table_cohort_datasets.tex").is_file()
    assert (out_dir / "tables" / "table_ranking_life.tex").is_file()
    assert (out_dir / "tables" / "table_cross_batch.tex").is_file()

    # Tampering a table is detected by check_frozen_cohort
    tampered = out_dir / "tables" / "table_ranking_life.tex"
    tampered.write_text(tampered.read_text(encoding="utf-8") + "% tampered\n", encoding="utf-8")
    problems = check_frozen_cohort(out_dir)
    assert any("table_ranking_life.tex" in p for p in problems)


def test_committed_v15_cohort_integrity() -> None:
    """Committed v15 frozen cohort artifacts pass internal hash verification."""
    if not (DEFAULT_OUT_DIR / "cohort_manifest.json").is_file():
        pytest.skip("v15 frozen cohort not yet generated")
    assert check_frozen_cohort(DEFAULT_OUT_DIR) == []

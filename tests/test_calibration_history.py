"""Calibration history (issue #15): persistent ids, no overwriting, selection and compatibility."""

from __future__ import annotations

import json

import pytest

from multifat.cli.pipeline import main as pipeline_main
from multifat.cli.pipeline import run_workbook
from multifat.cli.records import (
    archive_record,
    check_record_compatibility,
    content_signature,
    describe_procedures,
    find_record,
)
from workbook_factory import SUMMARY_HEADERS, SUMMARY_VALUES, write_workbook


def _no_k_fi(path):
    keep = [i for i, h in enumerate(SUMMARY_HEADERS) if not h.startswith("k FI")]
    return write_workbook(
        path,
        summary_headers=[SUMMARY_HEADERS[i] for i in keep],
        summary_values=[SUMMARY_VALUES[i] for i in keep],
    )


def test_signature_ignores_time_git_and_paths_only():
    record = {
        "params": {"k_FI": 0.3},
        "provenance": {"created_utc": "a", "git": {"commit": "x"}, "workbook": "p/W.xlsx", "n": 1},
    }
    moved = json.loads(json.dumps(record))
    moved["provenance"].update(created_utc="b", git={"commit": "y"}, workbook="q/W.xlsx")
    assert content_signature(record) == content_signature(moved)
    changed = json.loads(json.dumps(record))
    changed["params"]["k_FI"] = 0.31
    assert content_signature(record) != content_signature(changed)


def test_archive_never_overwrites_and_reuses_equivalent_records(tmp_path):
    first = archive_record({"params": {"k_FI": 0.3}}, tmp_path, "M")
    again = archive_record({"params": {"k_FI": 0.3}}, tmp_path, "M")
    other = archive_record({"params": {"k_FI": 0.4}}, tmp_path, "M")
    assert again == (first[0], first[1], True) and first[2] is False
    assert other[0] != first[0] and len(list((tmp_path / "M").glob("*.json"))) == 2
    stored = json.loads(first[1].read_text(encoding="utf-8"))
    assert stored["calibration_id"] == first[0]
    assert find_record(tmp_path, "M", first[0]) == first[1]
    with pytest.raises(FileNotFoundError, match="available"):
        find_record(tmp_path, "M", "nope")


def test_pipeline_archives_and_results_refer_to_the_record(tmp_path):
    wb = _no_k_fi(tmp_path / "H.xlsx")
    res = tmp_path / "res"
    run_workbook(wb, models=["FIN"], results_dir=res)
    side = json.loads((res / "H_calibration.json").read_text(encoding="utf-8"))
    calibration_id = side["calibration_id"]
    archived = res / "calibrations" / "H" / f"{calibration_id}.json"
    assert archived.is_file() and side["calibration_procedure"] == 2
    report = (res / "H_run_report.tsv").read_text(encoding="utf-8").splitlines()
    assert report[0].split("\t")[-1] == "calibration_id"
    assert report[1].split("\t")[-1] == calibration_id
    # An equivalent rerun keeps the same record (no duplicate)
    run_workbook(wb, models=["FIN"], results_dir=res)
    assert len(list((res / "calibrations" / "H").glob("*.json"))) == 1


def test_selection_by_id_reuses_constants(tmp_path):
    wb = _no_k_fi(tmp_path / "S.xlsx")
    first = tmp_path / "first"
    run_workbook(wb, models=["FIN"], results_dir=first)
    side = json.loads((first / "S_calibration.json").read_text(encoding="utf-8"))
    out = tmp_path / "second"
    with pytest.raises(SystemExit) as done:
        pipeline_main(
            [
                str(wb), "--models", "FIN", "--results-dir", str(out), "--no-compare",
                "--calibration-archive", str(first / "calibrations"),
                "--calibration-id", side["calibration_id"],
            ]
        )  # fmt: skip
    assert done.value.code in (0, None)
    reused = json.loads((out / "S_calibration.json").read_text(encoding="utf-8"))
    assert reused["params"]["k_FI"] == side["params"]["k_FI"]
    assert reused["constants_source"]["calibration_id"] == side["calibration_id"]
    assert "warning" not in reused["constants_source"]


def test_incompatible_records_are_rejected(tmp_path):
    record = {"params": {"k_FI": 0.3}, "provenance": {"failure_fingerprint": "x"}}
    assert "insufficiently documented" in check_record_compatibility(record, {})[0]
    for old_revision in ("1999-01-01-old", "2026-10-07-audit1"):
        record["provenance"]["implementation_revision"] = old_revision
        assert "other formulations" in check_record_compatibility(record, {})[0]
    wb = _no_k_fi(tmp_path / "Old.xlsx")
    stale = tmp_path / "stale.json"
    stale.write_text(json.dumps(record), encoding="utf-8")
    with pytest.raises(ValueError, match="other formulations"):
        run_workbook(wb, models=["FIN"], results_dir=tmp_path / "res", constants=stale)


def test_record_states_mode_schema_and_procedure_of_each_constant(tmp_path):
    """Issue #14 (protocol 6a): every record names its mode and how each constant was obtained."""
    wb = _no_k_fi(tmp_path / "H.xlsx")
    res = tmp_path / "res"
    run_workbook(wb, models=["FIN"], results_dir=res)
    side = json.loads((res / "H_calibration.json").read_text(encoding="utf-8"))
    assert (side["record_schema"], side["calibration_mode"]) == ("1.2", "scatter")
    k_fi = side["procedures"]["k_FI"]
    assert (k_fi["kind"], k_fi["verification"], k_fi["used"]) == (
        "scatter_minimisation",
        "repository_alternative",
        True,
    )
    assert k_fi["search"] == [0.0, 3.0] and "ln N" in k_fi["objective"]
    assert "design_case_ids" in k_fi
    assert "summary_manifest" in side and "Sigm1" in side["summary_manifest"]
    assert "censoring" in side and side["censoring"]["workflow"] == "fatigue_life"
    archived = res / "calibrations" / "H" / f"{side['calibration_id']}.json"
    assert json.loads(archived.read_text(encoding="utf-8"))["procedures"] == side["procedures"]
    val = json.loads((res / "H_validation.json").read_text(encoding="utf-8"))
    assert val["schema"] == "multifat-validation-manifest/1.1"
    roles = val["observation_roles"]
    assert set(roles["held_out_case_ids"]).isdisjoint(roles["master_curve_design_case_ids"])
    for ids in roles["calibration_design_case_ids"].values():
        assert set(roles["held_out_case_ids"]).isdisjoint(ids)
    assert set(roles["held_out_case_ids"]).isdisjoint(roles["runout_case_ids"])
    assert "censoring" in val and val["censoring"]["runout_case_ids"] == roles["runout_case_ids"]


def test_procedure_descriptors_never_invent_a_procedure():
    record = {
        "params": {"k_FS": 1.0, "sigma_f": 900.0, "k_FI": 0.2, "X": 1.0},
        "source": {
            "k_FS": "scatter minimisation on uniaxial + torsion tests",
            "sigma_f": "Basquin fit on the workbook's R = -1 tests",
            "k_FI": "Findley (1959) Eq. (30) from Sigm1/Taum1",
        },
        "author": {"k_FI": {"procedure": "Findley (1959) Eq. (30) from Sigm1/Taum1"}},
    }
    out = describe_procedures(record, {"sigma_f": 1000.0, "k_FS": None})
    assert out["k_FS"]["verification"] == "maintainer_defined" and out["k_FS"]["used"]
    assert out["sigma_f"]["kind"] == "basquin_fit" and out["sigma_f"]["used"] is False
    assert out["k_FI"]["kind"] == "author_procedure"
    assert out["X"] == {"kind": "unknown", "verification": "unknown", "reference": "", "used": True}


def test_summary_manifest_traces_limits_and_marks_untraced_constants():
    """Issue #14: Summary-supplied constants report provenance without inventing specimen IDs."""
    from multifat.cli.records import describe_censoring, describe_summary_constants

    block = {
        "material": {
            "Tensile_fatigue_limit_MPa": 420.0,
            "Torsional_fatigue_limit_MPa": 260.0,
            "k_FS": 0.6,
        },
        "fatigue_limit_sources": {
            "Sigm1": [{"excel_row": 2, "value_MPa": 420.0, "reference_cycles": 1e6}],
        },
        "cases": {},
        "runouts": {9: {}, 10: {}},
    }
    manifest = describe_summary_constants(block)
    assert manifest["Sigm1"]["provenance_status"] == "traced_to_summary_sources"
    assert manifest["Sigm1"]["sources"][0]["reference_cycles"] == 1e6
    assert manifest["Taum1"]["provenance_status"] == "untraced_in_workbook"
    assert manifest["k_FS"]["provenance_status"] == "untraced_in_workbook"
    assert manifest["k_FS"]["design_case_ids"] == []
    censoring = describe_censoring(block, "fatigue_life")
    assert censoring["n_runouts"] == 2 and censoring["runout_case_ids"] == [9, 10]
    assert "Flag = 2" in censoring["runout_policy"]

"""Overlay layer: as-supplied workbooks plus declared corrections reproduce the revised dataset.

The workbooks edited after supply are kept byte-identical to their source; their corrections
are shipped with the package. Each overlay is found by the SHA-256 of the file it was written against,
so it follows a copy of that file and never applies to an edited one.
"""

import hashlib
import json
from pathlib import Path
import warnings

import pytest
from openpyxl import load_workbook

from multifat.imp.experimental_data import (
    import_experimental_data_grouped_by_material,
    load_material_workbook,
)
from multifat.imp import overlays as overlays_mod
from multifat.imp.overlays import (
    OverlayError,
    _apply_one,
    _column_index,
    apply_overlay_to_workbook,
    load_overlay,
    overlay_path,
)
from multifat.imp.schema import ValidationReport, workbook_files
from multifat.report.subsets import dataset_fingerprint

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "Experimental_Data"
# Every workbook has an overlay since the Material class column (issue #176, d147).
OVERLAID = sorted(p.stem for p in FOLDER.glob("*.xlsx"))


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.mark.parametrize("stem", OVERLAID)
def test_overlay_names_the_as_supplied_bytes(stem):
    path = overlay_path(FOLDER / f"{stem}.xlsx")
    assert path is not None
    overlay = json.loads(path.read_text(encoding="utf-8"))
    assert overlay["base_sha256"] == _sha256(FOLDER / f"{stem}.xlsx")
    assert overlay["operations"], "an overlay with no operations should not exist"


@pytest.mark.parametrize("stem", OVERLAID)
def test_overlay_reproduces_expected_fingerprint(stem):
    overlay = json.loads(overlay_path(FOLDER / f"{stem}.xlsx").read_text(encoding="utf-8"))
    data = load_material_workbook(FOLDER / f"{stem}.xlsx")
    (block,) = data.values()
    assert block["overlay"]["sha256"] is not None
    assert block["overlay"]["operations"] == len(overlay["operations"])
    assert dataset_fingerprint(block) == overlay["expected_fingerprint"]


def test_aisi316l_counts_match_provenance():
    block = load_material_workbook(FOLDER / "8_AISI316L.xlsx")["AISI316L"]
    assert len(block["cases"]) == 31  # d128: the author's corrected workbook, no added rows
    assert len(block["runouts"]) == 13


def test_overlay_off_gives_the_as_supplied_dataset():
    on = load_material_workbook(FOLDER / "8_AISI316L.xlsx")["AISI316L"]
    off = load_material_workbook(FOLDER / "8_AISI316L.xlsx", overlay=False)["AISI316L"]
    assert off["overlay"] is None
    assert len(off["cases"]) == 31
    assert on["material"]["E_MPa"] == 193000.0
    assert off["material"]["E_MPa"] != on["material"]["E_MPa"]


def test_no_overlay_for_workbooks_without_one(tmp_path):
    import sys

    sys.path.insert(0, str(Path(__file__).parent))
    from workbook_factory import write_workbook

    block = next(iter(load_material_workbook(write_workbook(tmp_path / "W.xlsx")).values()))
    assert block["overlay"] is None
    assert "material_class" not in block["material"]


@pytest.mark.parametrize("stem", OVERLAID)
def test_every_workbook_declares_its_material_class(stem):
    """Issue #176 (d147): the class gates the steel-form uniform material law."""
    (block,) = load_material_workbook(FOLDER / f"{stem}.xlsx").values()
    assert block["material"]["material_class"] in {
        "steel", "cast iron", "aluminium alloy", "titanium alloy"
    }  # fmt: skip


def test_folder_import_applies_overlays_by_default():
    data = import_experimental_data_grouped_by_material(FOLDER)
    assert data["CX18"]["material"]["nu"] == 0.3
    assert data["AISI316L"]["overlay"]["name"] == "8_AISI316L.overlay.json"


def test_tampered_from_value_aborts(tmp_path):
    wb = load_workbook(FOLDER / "8_AISI316L.xlsx", data_only=True)
    wb["Summary"]["E2"].value = 1.0
    with pytest.raises(OverlayError, match="expected"):
        apply_overlay_to_workbook(wb, FOLDER / "8_AISI316L.xlsx")


@pytest.mark.parametrize(
    ("op", "match"),
    [
        (
            {
                "op": "set_case",
                "authors": "Janssens",
                "specimen": "Uniaxial_1",
                "field": "Number of cycles to failure",
                "from": -1,
                "to": 100,
            },
            "expected",
        ),
        (
            {
                "op": "set_case",
                "authors": "Janssens",
                "specimen": "NoSuchSpecimen",
                "field": "Number of cycles to failure",
                "from": 1,
                "to": 2,
            },
            "need 1",
        ),
        (
            {
                "op": "set_case",
                "authors": "Janssens",
                "specimen": "Uniaxial_1",
                "field": "NoSuchColumn",
                "from": 1,
                "to": 2,
            },
            "no column headed",
        ),
        (
            {"op": "add_case", "row": 2, "values": {"Specimen name": "Dup"}},
            "is not empty",
        ),
        ({"op": "delete_case"}, "unknown overlay operation"),
    ],
)
def test_apply_one_rejects_invalid_operations(op, match):
    wb = load_workbook(FOLDER / "8_AISI316L.xlsx", data_only=True)
    with pytest.raises(OverlayError, match=match):
        _apply_one(wb, op)


def test_load_overlay_rejects_unsupported_schema_version(tmp_path):
    bad = tmp_path / "bad.overlay.json"
    bad.write_text(json.dumps({"schema_version": 99, "operations": []}), encoding="utf-8")
    with pytest.raises(OverlayError, match="unsupported schema_version"):
        load_overlay(bad)


def test_duplicate_base_hash_overlays_abort(tmp_path, monkeypatch):
    same_hash = "0" * 64
    for name in ("a.overlay.json", "b.overlay.json"):
        (tmp_path / name).write_text(
            json.dumps({"schema_version": 1, "base_sha256": same_hash, "operations": []}),
            encoding="utf-8",
        )
    monkeypatch.setattr(overlays_mod, "OVERLAY_DIR", tmp_path)
    overlays_mod._overlays_by_base_hash.cache_clear()
    try:
        with pytest.raises(OverlayError, match="name the same base file"):
            overlays_mod._overlays_by_base_hash()
    finally:
        overlays_mod._overlays_by_base_hash.cache_clear()


def test_renamed_copy_keeps_its_overlay(tmp_path):
    copy = tmp_path / "some_other_name.xlsx"
    copy.write_bytes((FOLDER / "8_AISI316L.xlsx").read_bytes())
    (block,) = load_material_workbook(copy).values()
    assert block["overlay"]["name"] == "8_AISI316L.overlay.json"
    assert len(block["cases"]) == 31


def test_modified_workbook_is_not_overlaid(tmp_path):
    wb = load_workbook(FOLDER / "8_AISI316L.xlsx", data_only=True)
    copy = tmp_path / "8_AISI316L.xlsx"
    wb.save(copy)  # same content, different bytes: no overlay is written against it
    assert overlay_path(copy) is None
    with pytest.warns(RuntimeWarning, match="overlay was not applied"):
        assert apply_overlay_to_workbook(wb, copy) is None

    report = ValidationReport(file=copy.name)
    with pytest.warns(RuntimeWarning, match="overlay was not applied"):
        load_material_workbook(copy, report=report)
    assert any("overlay was not applied" in warning for warning in report.warnings)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        load_material_workbook(copy, overlay=False)
    assert not [w for w in caught if issubclass(w.category, RuntimeWarning)]

    renamed = tmp_path / "other_name.xlsx"
    wb.save(renamed)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        assert apply_overlay_to_workbook(wb, renamed) is None
    assert not [w for w in caught if issubclass(w.category, RuntimeWarning)]


def test_experimental_data_manifest_is_current():
    manifest_path = FOLDER / "MANIFEST.json"
    assert manifest_path.is_file(), "Experimental_Data/MANIFEST.json is missing"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    files = workbook_files(FOLDER)
    assert set(manifest) == {p.name for p in files}
    for path in files:
        entry = manifest[path.name]
        assert entry["sha256"] == _sha256(path), (
            f"{path.name}: SHA-256 differs from MANIFEST.json; "
            "supplied workbooks must not be edited in place"
        )
        (block,) = load_material_workbook(path).values()
        assert entry["dataset_fingerprint"] == dataset_fingerprint(
            block
        ), f"{path.name}: dataset_fingerprint differs from MANIFEST.json"


def test_aisi316l_has_only_the_authors_corrected_tests():
    """d128: the eight Janssens Table-4 points that d056 added from the paper are not in the
    author's corrected workbook (28 Oct 2026) and are no longer added."""
    raw = json.loads(overlay_path(FOLDER / "8_AISI316L.xlsx").read_text(encoding="utf-8"))
    assert not [op for op in raw["operations"] if op["op"] == "add_case"]
    block = load_material_workbook(FOLDER / "8_AISI316L.xlsx")["AISI316L"]
    names = {
        c["meta"]["specimen_id"] for c in [*block["cases"].values(), *block["runouts"].values()]
    }
    added = {"Uniaxial_10", "Uniaxial_14", "Torsional_8", "Torsional_9", "Non_prop_12"}
    assert not names & added


def test_reis_fatigue_limits_are_the_authors_trend_lines_at_1e6():
    """d100: Sigm1, Taum1 of 42CrMo4_Reis = Anes et al. IJF 62 (2014) Table 5 at N = 1e6."""
    block = load_material_workbook(FOLDER / "14_42CrMo4_Reis.xlsx")["42CrMo4_Reis"]
    assert block["material"]["Tensile_fatigue_limit_MPa"] == 452.0
    assert block["material"]["Torsional_fatigue_limit_MPa"] == 372.0
    (src,) = block["fatigue_limit_sources"]["Sigm1"]
    assert src["reference"] == "10.1016/j.ijfatigue.2013.05.004"
    assert src["reference_cycles"] == 1e6 and src["loading"] == "push-pull"
    # the Table 4 trend lines behind Table 5 (sigma_a = 1204.3 N^-0.071, tau_a = 864.78 N^-0.061)
    assert abs(1204.3 * 1e6**-0.071 - 452.0) < 1.0
    assert abs(864.78 * 1e6**-0.061 - 372.0) < 1.0
    off = load_material_workbook(FOLDER / "14_42CrMo4_Reis.xlsx", overlay=False)["42CrMo4_Reis"]
    assert off["material"]["Tensile_fatigue_limit_MPa"] is None


def test_ti6al4v_summary_keeps_only_the_meneghetti_batch():
    """d108: every failure is Meneghetti's; the Delahay 2006 row no longer enters the values."""
    block = load_material_workbook(FOLDER / "1_Ti6Al4V_Meneghetti.xlsx")["Ti6Al4V_Meneghetti"]
    m = block["material"]
    assert (m["Tensile_strength_MPa"], m["Yield_strength_MPa"]) == (980.0, 915.0)
    assert (m["Tensile_fatigue_limit_MPa"], m["Torsional_fatigue_limit_MPa"]) == (500.0, 422.5)
    for key in ("Sigm1", "Taum1"):
        assert [s["authors"] for s in block["fatigue_limit_sources"][key]] == ["Meneghetti et al."]
    # d109: the 4 Delahay rows (endurance limits entered as run-outs) leave the dataset
    assert (len(block["cases"]), len(block["runouts"])) == (10, 0)
    off = load_material_workbook(FOLDER / "1_Ti6Al4V_Meneghetti.xlsx", overlay=False)[
        "Ti6Al4V_Meneghetti"
    ]
    assert off["material"]["Tensile_strength_MPa"] == 1035.0  # supplied average of both rows
    assert (len(off["cases"]), len(off["runouts"])) == (10, 4)


def _drop(row=58, **check):
    return {"op": "drop_case", "row": row, "authors": "Delahay T", "specimen": "SPECIMEN_5",
            "check": check}  # fmt: skip


def test_drop_case_clears_the_checked_row_only():
    wb = load_workbook(FOLDER / "1_Ti6Al4V_Meneghetti.xlsx", data_only=True)
    ws = wb["Dataset"]
    before = [[c.value for c in r] for r in ws.iter_rows(min_row=57, max_row=59)]
    _apply_one(wb, _drop(**{"Amplitute AXIAL stress  (MPa)": 652}))
    assert all(c.value is None for c in ws[58])
    assert [c.value for c in ws[57]] == before[0] and [c.value for c in ws[59]] == before[2]


@pytest.mark.parametrize(
    ("op", "match"),
    [
        (_drop(row=57), "expected 'Delahay T'"),
        (_drop(**{"Amplitute AXIAL stress  (MPa)": 583}), "expected 583"),
        (_drop(**{"No such column": 1}), "no column headed"),
    ],
)
def test_drop_case_rejects_a_row_that_does_not_match(op, match):
    wb = load_workbook(FOLDER / "1_Ti6Al4V_Meneghetti.xlsx", data_only=True)
    with pytest.raises(OverlayError, match=match):
        _apply_one(wb, op)


def test_al7075_limits_at_the_pedranz_basis_and_measured_plastic_terms():
    """d111: Pedranz 2025 Appendix B Table 5 limits at 5e6; Benedetti 2021 Table 4 eps'_f, c."""
    block = load_material_workbook(FOLDER / "Al7075_T6.xlsx")["Al7075_T6"]
    m = block["material"]
    assert (m["Tensile_fatigue_limit_MPa"], m["Torsional_fatigue_limit_MPa"]) == (143.8, 100.9)
    (sigm1,) = block["fatigue_limit_sources"]["Sigm1"]
    assert sigm1["reference_cycles"] == 5e6 and sigm1["loading"] == "push-pull"
    assert sigm1["reference"] == "10.1016/j.ijmecsci.2025.109961"
    assert (m["epsilon_f"], m["c_fat"], m["c0"]) == (0.131, -0.674, -0.674)
    assert m["gamma_f"] == pytest.approx(3**0.5 * 0.131, abs=1e-6)
    # sigma'_f and b stay the Basquin fit of the HCF tests (the LCF values extrapolate 2x high)
    assert m["sigma_f"] is None and m["b_fat"] is None
    assert not block["identity_issues"]
    off = load_material_workbook(FOLDER / "Al7075_T6.xlsx", overlay=False)["Al7075_T6"]
    assert off["material"]["Tensile_fatigue_limit_MPa"] == 150.0


def _axial_torsion_limits(block):
    """(sigma_a, tau_a, phase) of the limit states, phases from the harmonic tensors."""
    import numpy as np

    out = []
    for entry in block["runouts"].values():
        h = entry["harmonics"]
        sa = float(np.hypot(h["S_sin"][1, 1], h["S_cos"][1, 1]))
        ta = float(np.hypot(h["S_sin"][0, 1], h["S_cos"][0, 1]))
        if sa and ta:
            cos_d = (h["S_sin"][1, 1] * h["S_sin"][0, 1] + h["S_cos"][1, 1] * h["S_cos"][0, 1]) / (
                sa * ta
            )
            phase = round(float(np.degrees(np.arccos(np.clip(cos_d, -1, 1)))))
        else:
            phase = 0
        out.append((round(sa), round(ta), phase))
    return sorted(out)


def test_xc18_limits_follow_lasserre1992_table4():
    """d121: the CX18 workbook holds XC18 (Lasserre & Froustey 1992, Tables 2 and 4)."""
    block = load_material_workbook(FOLDER / "2_CX18.xlsx")["CX18"]
    mat = block["material"]
    assert (mat["Tensile_fatigue_limit_MPa"], mat["Torsional_fatigue_limit_MPa"]) == (310, 179)
    assert (mat["Tensile_strength_MPa"], mat["Yield_strength_MPa"], mat["E_MPa"]) == (
        520,
        350,
        210000,
    )
    assert _axial_torsion_limits(block) == [
        (0, 179, 0),
        (230, 133, 0),
        (230, 133, 45),
        (242, 140, 90),
        (310, 0, 0),
    ]


def test_30ncd16_no_longer_holds_the_xc18_rows():
    """d121: the five XC18 rows (Table 4) are cleared from 30NCD16; its Table 3 rows remain."""
    block = load_material_workbook(FOLDER / "4_30NCD16.xlsx")["30NCD16"]
    limits = _axial_torsion_limits(block)
    assert len(limits) == 27  # d127: six duplicated limit states (rows 20, 29, 36-39) removed
    assert not {(310, 0, 0), (0, 179, 0), (242, 140, 90)} & set(limits)
    assert (485, 280, 0) in limits and (480, 277, 90) in limits


@pytest.mark.parametrize(
    "stem, material, rows, loadings",
    [
        ("2_CX18", "CX18", range(2, 7), ["bending"]),
        # d123: Summary row 3 and Dataset rows 29-39 are Froustey & Lasserre 1989 (plane bending);
        # rows 17-28 are not printed in that paper and stay as supplied
        # (d127 cleared rows 29 and 36-39, duplicates of rows 6 and 8-11)
        ("4_30NCD16", "30NCD16", [*range(2, 12), *range(30, 36)], ["bending", "plane bending"]),
    ],
)
def test_lasserre1992_limits_are_bending(stem, material, rows, loadings):
    """d122/d123: Lasserre & Froustey 1992 and 1989 combine bending and torsion, not tension."""
    path = FOLDER / f"{stem}.xlsx"
    block = load_material_workbook(path)[material]
    assert [s.get("loading") for s in block["fatigue_limit_sources"]["Sigm1"]] == loadings
    wb = load_workbook(path, data_only=True)
    apply_overlay_to_workbook(wb, path)
    ws = wb["Dataset"]
    column = _column_index(ws, "derived from (AXIAL/BENDING) load")
    labels = {r: ws.cell(r, column).value for r in range(2, ws.max_row + 1)}
    assert {labels[r] for r in rows} == {"BENDING"}
    assert {v for r, v in labels.items() if r not in rows and v} <= {"AXIAL"}  # unchecked rows
    assert all(labels[r] is None for r in (20, 29, 36, 37, 38, 39)) or stem != "4_30NCD16"


def test_s65a_workbook_holds_bomas2010_sae52100():
    """d124: every row is a smooth variant of Bomas et al. 2010 Table 3 (SAE 52100, 1e7 cycles)."""
    block = load_material_workbook(FOLDER / "13_S65A.xlsx")["S65A"]
    mat = block["material"]
    assert (mat["Tensile_fatigue_limit_MPa"], mat["Torsional_fatigue_limit_MPa"]) == (866, 541)
    assert (mat["Tensile_strength_MPa"], mat["Yield_strength_MPa"], mat["E_MPa"]) == (
        2467,
        2115,
        202000,
    )
    assert [s.get("loading") for s in block["fatigue_limit_sources"]["Sigm1"]] == ["push-pull"]
    wb = load_workbook(FOLDER / "13_S65A.xlsx", data_only=True)
    apply_overlay_to_workbook(wb, FOLDER / "13_S65A.xlsx")
    ws = wb["Dataset"]
    col = {
        h: _column_index(ws, h)
        for h in ("Mean AXIAL stress  (MPa)", "Amplitute AXIAL stress  (MPa)")
    }
    # S_m = S_a (1 + R) / (1 - R) for the R = 0.1, 0.4, 0.5, 0.6 variants 4-7 (rows 3-6)
    for row, ratio in ((3, 0.1), (4, 0.4), (5, 0.5), (6, 0.6)):
        s_a = ws.cell(row, col["Amplitute AXIAL stress  (MPa)"]).value
        s_m = ws.cell(row, col["Mean AXIAL stress  (MPa)"]).value
        assert s_m == pytest.approx(s_a * (1 + ratio) / (1 - ratio), abs=0.1)


def test_santus_limits_follow_benedetti2022_table12():
    """d126: 412 / 328 MPa at 5e6 cycles (Table 12); the supplied 433 / 344 MPa have no source."""
    block = load_material_workbook(FOLDER / "6_42CrMo4_Santus.xlsx")["42CrMo4_Santus"]
    mat = block["material"]
    assert (mat["Tensile_fatigue_limit_MPa"], mat["Torsional_fatigue_limit_MPa"]) == (412, 328)


def test_set_case_by_row_checks_authors_and_specimen():
    wb = load_workbook(FOLDER / "2_CX18.xlsx", data_only=True)
    op = {
        "op": "set_case",
        "row": 4,
        "authors": "Lasserre S, Froustey C.",
        "specimen": "SPECIMEN_2",
        "field": "Phase TORSIONAL load (°)",
        "from": 60,
        "to": 0,
    }
    with pytest.raises(OverlayError, match="Specimen name"):
        _apply_one(wb, op)
    _apply_one(wb, op | {"specimen": "SPECIMEN_1"})


@pytest.mark.parametrize(
    "stem, sig0, tau0",
    [("3_25CrMo4", 600.0, None), ("5_34Cr4", 640.0, None), ("22_34Cr4_FKM105", 530.0, 350.0)],
)
def test_fatlim_repeated_load_limits(stem, sig0, tau0):
    """d133: s_0 and t_0 of Boehme & Papuga (2024), Table 2 (maximum stress of the R = 0 cycle)."""
    (block,) = load_material_workbook(FOLDER / f"{stem}.xlsx").values()
    material = block["material"]
    assert material["Tensile_fatigue_R0_MPa"] == sig0
    assert material["Torsional_fatigue_R0_MPa"] == tau0
    # a maximum stress, not an amplitude: s_0 / 2 below s_-1
    assert sig0 / 2 < material["Tensile_fatigue_limit_MPa"] < sig0

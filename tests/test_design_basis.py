"""Tests behind constants supplied in the Summary are design rows for every method (d155)."""

import json

import pytest

import multifat.cli.run as runmod
from multifat.imp import design_basis
from multifat.imp.design_basis import DesignBasisError, resolve_design_basis

TORSION = ["P9T1", "P10T2", "P11T3", "P12T3", "P13T1", "P14T2", "P15T4", "P16T4"]


def test_susmel_torsion_tests_inform_taum1():
    data, mat = runmod.load_material("24_Al6082_T6_Susmel")
    ids = data[mat]["design_basis"]["Taum1"]
    assert sorted(data[mat]["cases"][i]["meta"]["specimen_id"] for i in ids) == sorted(TORSION)


@pytest.mark.parametrize("model", ["MWCM", "FIN"])
def test_they_are_design_rows_not_assessed(model):
    data, mat = runmod.load_material("24_Al6082_T6_Susmel")
    params = runmod.build_params(runmod.exp.get_material_properties(data, material=mat))
    R_list = runmod.build_R_list(n1=runmod.DCMESH_N1, n2=runmod.DCMESH_N2)
    if model == "FIN":
        params["k_FI"] = 0.3
    ev = runmod.evaluate_model(data, mat, model, params, R_list)
    torsion = set(data[mat]["design_basis"]["Taum1"])
    assert torsion == set(ev.extra["ids"]) and not torsion & set(ev.case_ids)
    assert len(ev.case_ids) == 28  # Tables 4-5, the bending-torsion tests


def test_a_stale_declaration_stops_the_import(tmp_path, monkeypatch):
    spec = {"expected_fingerprint": "0" * 64, "constants": []}
    (tmp_path / "X.json").write_text(json.dumps(spec))
    monkeypatch.setattr(design_basis, "FOLDER", tmp_path)
    with pytest.raises(DesignBasisError, match="fingerprint"):
        resolve_design_basis("X.xlsx", {"material": {}, "cases": {}})


def test_no_declaration_means_no_design_basis():
    assert resolve_design_basis("no_such_workbook.xlsx", {"cases": {}}) == {}

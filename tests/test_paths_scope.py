"""Polygonal path cases skipped per test by models without a polygon reduction (decision d151).

A model that only knows single harmonics runs on the other tests of the dataset; each polygon
test it cannot evaluate is written with Flag = 3 (no value, no error) and never reaches a fit,
a design set or a statistic.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np
import pytest

import multifat.cli.run as runmod
from multifat.imp.paths import HarmonicsUnavailable
from multifat.report.export_csv import OUT_OF_SCOPE_FLAG

sys.path.insert(0, str(Path(__file__).parent))
from test_paths_import import PROP, TRI, _extrema, _path_workbook  # noqa: E402

pytestmark = pytest.mark.filterwarnings("ignore:.*does not match any overlay:RuntimeWarning")


@pytest.fixture(scope="module")
def polygon_data(tmp_path_factory):
    folder = tmp_path_factory.mktemp("paths")
    rows = [("TRI", _extrema(TRI), 20000), ("PROP", _extrema(PROP), 30000)]
    _path_workbook(folder, {"TRI": TRI, "PROP": PROP}, rows)
    plain = runmod.load_material("23_Al2024_T3_Gates")[0]
    return runmod.load_material("23_Al2024_T3_Gates", data_folder=folder), plain


@pytest.mark.parametrize("model,capable", [("SWT", False), ("MWCM", True), ("CROSSLAND", True)])
def test_polygon_case_scope_and_the_rest_unchanged(polygon_data, tmp_path, model, capable):
    """SWT has no polygon reduction (the Tri test is Flag 3); MWCM and CROSSLAND have one."""
    (data, material), plain = polygon_data
    params = runmod.build_params(runmod.exp.get_material_properties(data, material=material))
    R_list = runmod.build_R_list(n1=runmod.DCMESH_N1, n2=runmod.DCMESH_N2)
    ev = runmod.evaluate_model(data, material, model, params, R_list)
    tri = [c for c, b in data[material]["cases"].items() if b["meta"]["specimen_id"] == "PATH_TRI"]
    ours = {"kind": "case", "id": tri[0], "Nexp": 20000.0}
    if capable:
        assert ev.out_of_scope == [] and tri[0] in ev.case_ids
        value = ev.values[ev.case_ids.index(tri[0])][""]
        assert np.isfinite(value) and value > 0
    else:
        # with the four Gates Tri tests of the workbook itself (d153)
        assert ours in ev.out_of_scope and len(ev.out_of_scope) == 5
        assert tri[0] not in ev.case_ids
    # the proportional path is an ordinary (converted) test
    prop = [
        c for c, b in data[material]["cases"].items() if b["meta"]["specimen_id"] == "PATH_PROP"
    ]
    assert prop[0] in ev.case_ids
    # the other tests keep their values (the master curve is fitted on the same design set)
    ref = runmod.evaluate_model(plain, material, model, params, R_list)
    common = {c: v for c, v in zip(ev.case_ids, ev.values)}
    for c, v in zip(ref.case_ids, ref.values):
        assert common[c][""] == pytest.approx(v[""], rel=1e-12)

    path = runmod.write_variant(ev, "", tmp_path)
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    (row,) = [r for r in rows if r["Specimen_id"] == "PATH_TRI"]
    if capable:
        assert int(row["Flag"]) == 1 and float(row["CP_value"]) == pytest.approx(value)
        assert row["Loading_type"] == "Multiaxial non-proportional"
    else:
        assert int(row["Flag"]) == OUT_OF_SCOPE_FLAG
        assert row["Validation_level"] == "out_of_scope"
        assert np.isnan(float(row["CP_value"])) and np.isnan(float(row["Error_ln"]))
        assert rows[-1]["Specimen_id"] == "PATH_TRI"  # appended after the run-outs


def test_loading_type_of_a_polygon_case():
    label = runmod.classify_loading_type(H=HarmonicsUnavailable(), meta={})
    assert label == "Multiaxial non-proportional"


def test_common_scope_compares_methods_on_the_same_tests():
    """d152: a polygon test out of one method's scope leaves every method's statistics."""
    import pandas as pd

    from multifat.report.subsets import common_scope

    rows = [
        ("M", "A", "o1", 1), ("M", "A", "o2", 1), ("M", "A", "o3", 3),
        ("M", "B", "o1", 1), ("M", "B", "o2", 1), ("M", "B", "o3", 1),
        ("N", "A", "o3", 1),  # same id in another material: kept
    ]  # fmt: skip
    df = pd.DataFrame(rows, columns=["Material", "Method", "Observation_id", "Flag"])
    main, polygon = common_scope(df)
    assert set(map(tuple, main[["Material", "Method", "Observation_id"]].values)) == {
        ("M", "A", "o1"), ("M", "A", "o2"), ("M", "B", "o1"), ("M", "B", "o2"), ("N", "A", "o3"),
    }  # fmt: skip
    assert list(map(tuple, polygon[["Method", "Observation_id"]].values)) == [("B", "o3")]
    plain = df[df["Flag"] != 3]
    assert common_scope(plain)[0] is plain and common_scope(plain)[1].empty


def test_fatigue_index_summary_drops_out_of_scope_limits_for_every_method():
    import pandas as pd

    from multifat.eval.endurance import fatigue_index_summary

    nan = float("nan")
    df = pd.DataFrame(
        [
            ("FS", "S1", 1e6, 0.1, 0.1, 0.0, "within_batch"),
            ("FS", "S2", 1e6, 0.3, 0.3, 0.1, "within_batch"),
            ("CROSSLAND", "S1", 1e6, 0.2, 0.2, 0.0, "within_batch"),
            ("CROSSLAND", "S2", 1e6, nan, nan, nan, "out_of_scope"),
        ],
        columns=["Method", "Specimen_id", "N_ref", "FI_axial", "FI_torsion", "FI_load",
                 "Validation_level"],
    )  # fmt: skip
    summary = fatigue_index_summary(df, "X").set_index("Method")
    assert summary.loc["FS", "n"] == 1 and summary.loc["FS", "FI_axial_mean"] == pytest.approx(0.1)
    assert summary.loc["CROSSLAND", "n"] == 1 and summary.loc["CROSSLAND", "n_nonfinite"] == 0


def test_harmonic_only_method_refuses_a_path():
    from multifat.models.errors import LoadingScopeError
    from multifat.models.registry import get_models

    model = get_models(["FIN"])[0]
    z = np.zeros((3, 3))
    path = {"S": np.stack([z, z + np.eye(3)]), "E": np.stack([z, z])}
    with pytest.raises(LoadingScopeError):
        model.evaluate_case(S0=z, E0=z, S1=z, E1=z, params={}, R_list=np.eye(3)[None], path=path)


def test_polygon_limit_is_never_a_reference_and_its_index_is_computed():
    """Fatigue-index path (d152): a polygon run-out is not an R = -1 reference, and a
    polygon-capable method computes its DP through ``endurance.evaluate``."""
    from multifat.eval.endurance import _pure_reversed, case_from_block, damage
    from multifat.models.registry import get_models

    case = {"path": {"S": np.zeros((3, 3, 3)), "E": np.zeros((3, 3, 3))}, "meta": {}}
    assert not _pure_reversed(case, (1, 1), 1e-9)
    verts = np.stack([np.diag([0.0, -200.0, 0.0]), np.zeros((3, 3)), np.zeros((3, 3))])
    verts[1, 1, 1] = verts[2, 1, 1] = 200.0
    verts[1, 0, 1] = verts[1, 1, 0] = 100.0
    verts[2, 0, 1] = verts[2, 1, 0] = -100.0
    block = {"path": {"S": verts, "E": verts / 2e5}, "meta": {"Nf_cycles": 1e6}}
    R_list = runmod.build_R_list(n1=runmod.DCMESH_N1, n2=runmod.DCMESH_N2)
    params = {"Sigm1": 300.0, "Taum1": 200.0}
    model = get_models(["MATAKE"])[0]
    critical = damage(model, params, case_from_block(block), R_list)
    largest = damage(model, params, case_from_block(block), R_list, variant="_ext")
    # axial plane: tau_a = 100 (shear points 0, +-100) and sigma_max = 200, so the plane of
    # largest tau_a has tau_a >= 100 and the largest DP over planes is at least the axial DP
    assert critical >= 100.0 - 1e-9
    assert largest >= 100.0 + (2 * 200.0 / 300.0 - 1) * 200.0 - 1e-9 and largest >= critical

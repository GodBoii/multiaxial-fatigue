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


@pytest.mark.parametrize("model", ["CROSSLAND", "MWCM"])
def test_polygon_case_is_out_of_scope_and_the_rest_unchanged(polygon_data, tmp_path, model):
    (data, material), plain = polygon_data
    params = runmod.build_params(runmod.exp.get_material_properties(data, material=material))
    R_list = runmod.build_R_list(n1=runmod.DCMESH_N1, n2=runmod.DCMESH_N2)
    ev = runmod.evaluate_model(data, material, model, params, R_list)
    tri = [c for c, b in data[material]["cases"].items() if b["meta"]["specimen_id"] == "PATH_TRI"]
    assert ev.out_of_scope == [{"kind": "case", "id": tri[0], "Nexp": 20000.0}]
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
    assert int(row["Flag"]) == OUT_OF_SCOPE_FLAG
    assert row["Validation_level"] == "out_of_scope"
    assert np.isnan(float(row["CP_value"])) and np.isnan(float(row["Error_ln"]))
    assert rows[-1]["Specimen_id"] == "PATH_TRI"  # appended after the run-outs


def test_loading_type_of_a_polygon_case():
    label = runmod.classify_loading_type(H=HarmonicsUnavailable(), meta={})
    assert label == "Multiaxial non-proportional"

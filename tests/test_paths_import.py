"""Closed polygonal load paths of the optional Paths sheet (decision d151).

The importer accepts a proportional path (stored as the equivalent sinusoid) and a convex planar
single loop (stored as a polygon whose harmonic tensors are out of scope); every other path is
excluded at import because it needs multiaxial cycle counting.
"""

from __future__ import annotations

import shutil

import numpy as np
import openpyxl
import pytest

pytestmark = pytest.mark.filterwarnings("ignore:.*does not match any overlay:RuntimeWarning")

from multifat.imp.experimental_data import load_material_workbook
from multifat.imp.paths import HarmonicsUnavailable, classify_path, is_polygon_case
from multifat.imp.schema import WorkbookError
from multifat.models.errors import LoadingScopeError

GATES = "Experimental_Data/23_Al2024_T3_Gates.xlsx"

# Gates & Fatemi (2017) Fig. 5 "Tri" path in (axial, shear): vertices (-sa, 0), (sa, ta), (sa, -ta)
TRI = [(0, -200.0, 0.0), (0, 200.0, 100.0), (0, 200.0, -100.0)]
# in-phase triangular waves: the segment from (-200, -100) to (200, 100), mid vertex on the line
PROP = [(0, -200.0, -100.0), (0, 0.0, 0.0), (0, 200.0, 100.0), (0, 0.0, 0.0)]
# self-crossing quadrilateral (a bow tie)
BOWTIE = [(0, -200.0, -100.0), (0, 200.0, 100.0), (0, 200.0, -100.0), (0, -200.0, 100.0)]


def _path_workbook(tmp_path, paths, rows, with_time=None):
    """Copy of the Gates workbook with extra Dataset rows naming paths, and a Paths sheet."""
    out = tmp_path / "23_Al2024_T3_Gates.xlsx"
    shutil.copy(GATES, out)
    wb = openpyxl.load_workbook(out)
    ws = wb["Dataset"]
    header_row = [c.value for c in ws[1]]
    # the workbook may already name paths (the Gates Tri tests, d153): reuse its column and sheet
    col = header_row.index("Path") + 1 if "Path" in header_row else ws.max_column + 1
    ws.cell(row=1, column=col, value="Path")
    template = [c.value for c in ws[2]]
    for name, (mean, amp), life in rows:
        r = ws.max_row + 1
        for j, v in enumerate(template, start=1):
            ws.cell(row=r, column=j, value=v)
        ws.cell(row=r, column=4, value=f"PATH_{name}")
        ws.cell(row=r, column=5, value=life)
        ws.cell(row=r, column=12, value=0)
        ws.cell(row=r, column=14, value=0)
        for j, v in zip(
            (15, 16, 17, 18, 20, 21), (mean[0], amp[0], mean[1], amp[1], mean[2], amp[2])
        ):
            ws.cell(row=r, column=j, value=v)
        ws.cell(row=r, column=col, value=name)
    if "Paths" in wb.sheetnames:
        sheet = wb["Paths"]
        if with_time:
            sheet.cell(row=1, column=6, value="Time (s)")
    else:
        sheet = wb.create_sheet("Paths")
        header = ["Path", "Vertex", "Radial (MPa)", "Axial (MPa)", "Shear (MPa)"]
        if with_time:
            header.append("Time (s)")
        sheet.append(header)
    for name, verts in paths.items():
        times = (with_time or {}).get(name)
        for k, v in enumerate(verts):
            sheet.append([name, k + 1, *v] + ([times[k]] if times is not None else []))
    wb.save(out)
    return out


def _extrema(verts):
    v = np.asarray(verts, dtype=float)
    return 0.5 * (v.max(0) + v.min(0)), 0.5 * (v.max(0) - v.min(0))


def _load(tmp_path, paths, names, **kw):
    rows = [(n, _extrema(paths[n]), 10000 + i) for i, n in enumerate(names)]
    out = _path_workbook(tmp_path, paths, rows, **kw)
    return load_material_workbook(out)["Al2024_T3_Gates"]


def _case(block, specimen):
    for case in list(block["cases"].values()) + list(block["runouts"].values()):
        if case["meta"]["specimen_id"] == specimen:
            return case
    return None


def test_classify_path_shapes():
    assert classify_path(np.array(TRI)).kind == "polygon"
    assert classify_path(np.array(PROP)).kind == "proportional"
    assert "non-convex" in classify_path(np.array(BOWTIE)).reason
    # the same triangle traversed twice per period
    assert classify_path(np.array(TRI + TRI)).kind == "excluded"
    # a segment run twice per period has four reversals
    double = [(0, -1.0, 0.0), (0, 1.0, 0.0), (0, -1.0, 0.0), (0, 1.0, 0.0)]
    assert "several reversals" in classify_path(np.array(double)).reason
    # non-planar: all three components vary independently
    skew = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 1)]
    assert "non-planar" in classify_path(np.array(skew, dtype=float)).reason
    # an extra vertex on an edge does not change a convex polygon
    tri_mid = [TRI[0], (0, 0.0, 50.0), TRI[1], TRI[2]]
    assert classify_path(np.array(tri_mid)).kind == "polygon"
    assert classify_path(np.array([(0, 1.0, 1.0)] * 3)).reason == "constant load (no cycle)"


def test_polygon_case_refuses_harmonic_access(tmp_path):
    block = _load(tmp_path, {"TRI": TRI}, ["TRI"])
    case = _case(block, "PATH_TRI")
    assert is_polygon_case(case) and case["meta"]["path_kind"] == "polygon"
    np.testing.assert_allclose(case["path"]["S"][1], [[0, 100, 0], [100, 200, 0], [0, 0, 0]])
    assert isinstance(case["harmonics"], HarmonicsUnavailable)
    with pytest.raises(LoadingScopeError):
        case["harmonics"]["S_sin"]
    with pytest.raises(LoadingScopeError):
        case.get("harmonics") or {}  # the truth test is refused too
    with pytest.raises(LoadingScopeError):
        case[1][1]["stress"]
    # strains follow vertex by vertex from E and nu
    E, nu = block["material"]["E_MPa"], block["material"]["nu"]
    assert case["path"]["E"][1][1, 1] == pytest.approx((200 - nu * 0) / E)


def test_proportional_path_becomes_a_sinusoid(tmp_path):
    block = _load(tmp_path, {"PROP": PROP}, ["PROP"])
    case = _case(block, "PATH_PROP")
    assert not is_polygon_case(case) and case["meta"]["path_kind"] == "proportional"
    h = case["harmonics"]
    np.testing.assert_allclose(h["S_mean"], 0.0, atol=1e-12)
    np.testing.assert_allclose(h["S_sin"], [[0, 100, 0], [100, 200, 0], [0, 0, 0]])
    np.testing.assert_allclose(h["S_cos"], 0.0)
    np.testing.assert_allclose(case[1][1]["stress"] - case[1][2]["stress"], 2 * h["S_sin"])


def test_other_paths_are_excluded(tmp_path):
    block = _load(tmp_path, {"BOW": BOWTIE}, ["BOW"])
    assert _case(block, "PATH_BOW") is None
    (entry,) = [e for e in block["excluded_observations"] if e["specimen_id"] == "PATH_BOW"]
    assert "non-convex" in entry["reason"]


def test_existing_rows_are_untouched(tmp_path):
    plain = load_material_workbook(GATES)["Al2024_T3_Gates"]
    block = _load(tmp_path, {"TRI": TRI, "PROP": PROP}, ["TRI", "PROP"])
    assert len(block["cases"]) == len(plain["cases"]) + 2
    for cid, case in plain["cases"].items():
        other = block["cases"][cid]
        if is_polygon_case(case):  # the Gates Tri tests of the workbook itself (d153)
            np.testing.assert_array_equal(case["path"]["S"], other["path"]["S"])
            continue
        for key in ("S_mean", "S_sin", "S_cos", "E_mean", "E_sin", "E_cos"):
            np.testing.assert_array_equal(case["harmonics"][key], other["harmonics"][key])


def test_row_must_match_its_path(tmp_path):
    rows = [("TRI", (np.zeros(3), np.array([0.0, 150.0, 100.0])), 5000)]
    out = _path_workbook(tmp_path, {"TRI": TRI}, rows)
    with pytest.raises(WorkbookError, match="do not match"):
        load_material_workbook(out)
    rows = [("NOPE", _extrema(TRI), 5000)]
    out = _path_workbook(tmp_path, {"TRI": TRI}, rows)
    with pytest.raises(WorkbookError, match="not in the Paths sheet"):
        load_material_workbook(out)


def test_vertex_times(tmp_path):
    closed = TRI + [TRI[0]]
    block = _load(tmp_path, {"TRI": closed}, ["TRI"], with_time={"TRI": [0.0, 1.0, 2.0, 3.0]})
    path = _case(block, "PATH_TRI")["path"]
    assert len(path["S"]) == 3 and path["period"] == 3.0
    np.testing.assert_array_equal(path["time"], [0.0, 1.0, 2.0])
    with pytest.raises(WorkbookError, match="repeat its first vertex"):
        _load(tmp_path, {"TRI": TRI}, ["TRI"], with_time={"TRI": [0.0, 1.0, 2.0]})

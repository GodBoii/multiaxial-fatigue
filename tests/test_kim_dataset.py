"""Cr5_WorkRoll_Kim: life dataset from Kim, Nam, Kwak & Hwang (2004) (decision d153).

Source: Int J Fatigue 26 (2004) 683-689, doi:10.1016/j.ijfatigue.2003.11.005, Section 2 and
Tables 2-4, transcribed in Experimental_Data/sources/Kim2004/work_roll_steel_tables.csv;
tools/build_kim_work_roll.py documents the scope and builds the workbook. Every test used a
triangular waveform, so each is a closed polygonal path (Paths sheet, d151).
"""

import sys
from pathlib import Path

import numpy as np
import openpyxl
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from build_kim_work_roll import (  # noqa: E402
    SOURCE,
    basquin_strengths,
    build,
    path_vertices,
    read_transcription,
    triangle,
)

from multifat.imp.experimental_data import load_material_workbook  # noqa: E402
from multifat.imp.paths import is_polygon_case  # noqa: E402

WORKBOOK = ROOT / "Experimental_Data" / "26_Cr5_WorkRoll_Kim.xlsx"
PROPS, TESTS = read_transcription()


def _rows(path, sheet):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    return [tuple(r) for r in wb[sheet].iter_rows(values_only=True)]


def test_committed_workbook_is_the_build(tmp_path):
    info = build(SOURCE, tmp_path / "kim.xlsx")
    for sheet in ("Summary", "Dataset", "Paths"):
        assert _rows(tmp_path / "kim.xlsx", sheet) == _rows(WORKBOOK, sheet)
    assert (info["Sigm1"], info["Taum1"], info["rows"]) == (536.6, 650.8, 42)


def test_tables_2_to_4_counts():
    """Table 2: 19 uniaxial (4 series) and 6 torsion tests; Tables 3-4: 17 combined tests."""
    counts = {}
    for t in TESTS:
        counts[t["loading"]] = counts.get(t["loading"], 0) + 1
    assert counts == {"uniaxial": 19, "torsion": 6, "axial-torsional": 17}


def test_triangle_wave_and_vertices():
    np.testing.assert_allclose(triangle([0, 0.125, 0.25, 0.5, 0.75, 1.0]), [0, 0.5, 1, 0, -1, 0])
    # in phase: the peaks coincide, a segment traversed back and forth
    assert path_vertices(100.0, 0.0, 50.0, 0.0) == [(100.0, 50.0), (-100.0, -50.0)]
    # 90 deg: the shear peaks at the axial zeros, a rhombus
    verts = path_vertices(100.0, 0.0, 50.0, 90.0)
    assert sorted(verts) == sorted([(100.0, 0.0), (0.0, 50.0), (-100.0, 0.0), (0.0, -50.0)])
    # A2 of Table 3 (phase 58 deg): shear at the axial peak = tau_a * 4 (1/4 - 58/360)
    a2 = path_vertices(748.0, 0.0, 433.0, 58.0)
    assert a2[0][0] == pytest.approx(748.0)
    assert a2[0][1] == pytest.approx(433.0 * 4 * (0.25 - 58 / 360))


def test_workbook_import():
    block = load_material_workbook(WORKBOOK)["Cr5_WorkRoll_Kim"]
    assert (len(block["cases"]), len(block["runouts"])) == (42, 0)
    assert block["excluded_observations"] == []
    kinds = [c["meta"]["path_kind"] for c in block["cases"].values()]
    # Table 2 tests are segments (sinusoid of the same extrema); every combined test, at measured
    # phases 7-108 deg, is a convex parallelogram
    assert kinds.count("proportional") == 25 and kinds.count("polygon") == 17
    for case in block["cases"].values():
        if is_polygon_case(case):
            assert len(case["path"]["S"]) == 4
    m = block["material"]
    assert (m["E_MPa"], m["nu"], m.get("material_class")) == (197000.0, 0.3, "steel")
    assert (m["Tensile_fatigue_limit_MPa"], m["Torsional_fatigue_limit_MPa"]) == (536.6, 650.8)


def test_proportional_tests_keep_their_extrema():
    """U3-900: amplitude 900, mean -100 (compressive, checked on the page image)."""
    block = load_material_workbook(WORKBOOK)["Cr5_WorkRoll_Kim"]
    (case,) = [c for c in block["cases"].values() if c["meta"]["specimen_id"] == "U3-900"]
    h = case["harmonics"]
    assert h["S_mean"][1, 1] == pytest.approx(-100.0)
    assert abs(h["S_sin"][1, 1]) == pytest.approx(900.0)
    assert not np.any(h["S_cos"])


def test_basquin_strengths_at_1e6():
    """d142: repository Basquin fits of the R = -1 series U1 (axial) and T (torsion) at 1e6."""
    sigm1, taum1, fits = basquin_strengths(TESTS)
    assert (fits["axial"]["n"], fits["torsion"]["n"]) == (6, 6)
    assert sigm1 == pytest.approx(536.6, abs=0.05) and taum1 == pytest.approx(650.8, abs=0.05)
    # the axial value is extrapolated: the longest U1 life is 1.3e5 cycles
    assert max(t["N"] for t in TESTS if t["loading"] == "uniaxial" and t["sm"] == 0) < 1.3e5

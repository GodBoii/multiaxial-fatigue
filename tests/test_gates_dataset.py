"""Al2024_T3_Gates: life dataset from Gates & Fatemi (2017) (decision d143).

Source: Int J Fatigue 100 (2017) 322-336, doi:10.1016/j.ijfatigue.2017.03.042, Tables 1 and 2,
transcribed in Experimental_Data/sources/Gates2017/al2024_t3_table2.csv;
tools/build_gates_al2024.py documents the scope and builds the workbook.

The transcription is checked against the numbers Table 2 derives from it: the von Mises stress
amplitude and the nominal ratio k of each test.
"""

import math
import sys
from pathlib import Path

import openpyxl
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from build_gates_al2024 import SOURCE, basquin_strengths, build, read_transcription  # noqa: E402

from multifat.imp.experimental_data import load_material_workbook  # noqa: E402

WORKBOOK = ROOT / "Experimental_Data" / "23_Al2024_T3_Gates.xlsx"
PROPS, TESTS = read_transcription()


def _rows(path, sheet):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    return [tuple(r) for r in wb[sheet].iter_rows(values_only=True)]


def _printed(column):
    with open(SOURCE, encoding="utf-8") as fh:
        lines = [line for line in fh if line.startswith("test,")]
    header = "kind,path,strain_control,k,sigma_a_MPa,sigma_m_MPa,tau_a_MPa,sigma_vm_a_MPa".split(
        ","
    )
    return [line.split(",")[header.index(column)] for line in lines]


def test_committed_workbook_is_the_build(tmp_path):
    info = build(SOURCE, tmp_path / "gates.xlsx")
    for sheet in ("Summary", "Dataset"):
        assert _rows(tmp_path / "gates.xlsx", sheet) == _rows(WORKBOOK, sheet)
    assert (info["Sigm1"], info["Taum1"], info["rows"], info["left_out"]) == (173.4, 141.6, 52, 0)
    assert info["paths"] == 4  # the triangular tests of Fig. 5 (d153)
    assert _rows(tmp_path / "gates.xlsx", "Paths") == _rows(WORKBOOK, "Paths")


def test_table2_counts():
    """Section 2: 12 uniaxial, 15 torsion, 8 STSA, 6 in-phase, 7 90 deg OP and 4 triangular."""
    counts = {}
    for t in TESTS:
        counts[t["path"]] = counts.get(t["path"], 0) + 1
    assert counts == {
        "uniaxial": 12, "torsion": 15, "in-phase": 6, "90 OP": 7, "STSA": 8, "triangular": 4
    }  # fmt: skip
    assert sum(t["runout"] for t in TESTS) == 3
    assert sum(t["strain_control"] for t in TESTS) == 5


def test_printed_von_mises_amplitude_follows_from_the_stresses():
    """Table 2 prints sigma_vm,a: the maximum over the cycle of the von Mises stress.

    Proportional and triangular paths: sqrt(sigma_a^2 + 3 tau_a^2); 90 deg OP: max(sigma_a,
    sqrt(3) tau_a); STSA: sqrt(sigma_m^2 + 3 tau_a^2) (the static stress is included).
    The stresses are printed as integers. Rounding sigma and tau by up to 0.5 MPa each moves the
    von Mises value by at most 0.5 (1 + sqrt(3)) = 1.37 MPa (its partial derivatives are at most 1
    and sqrt(3)), and the printed value adds 0.5 MPa: the tolerance is that bound, 1.9 MPa. Largest
    gap: 90 deg OP 248 / 150 MPa, computed 259.8 against 261 printed.
    """
    for t, printed in zip(TESTS, _printed("sigma_vm_a_MPa")):
        if t["path"] == "90 OP":
            vm = max(t["sa"], math.sqrt(3.0) * t["ta"])
        elif t["path"] == "STSA":
            vm = math.hypot(t["sm"], math.sqrt(3.0) * t["ta"])
        else:
            vm = math.hypot(t["sa"], math.sqrt(3.0) * t["ta"])
        assert vm == pytest.approx(float(printed), abs=1.9), t


def test_printed_ratio_k_follows_from_the_stresses():
    """k = tau_a / sigma_a; for STSA tau_a / sigma_m (it carries the sign of the static stress)."""
    for t, printed in zip(TESTS, _printed("k")):
        if t["path"] in ("uniaxial", "torsion"):
            continue
        k = t["ta"] / (t["sm"] if t["path"] == "STSA" else t["sa"])
        assert k == pytest.approx(float(printed), rel=0.05), t  # k is nominal


def test_summary_limits_are_the_authors_basquin_strengths():
    """sigma_f' (2N)^b and tau_f' (2N)^b0 at 1e6 cycles, Table 1 constants."""
    sigma, tau = basquin_strengths(PROPS)
    assert (round(sigma, 1), round(tau, 1)) == (173.4, 141.6)


def test_workbook_imports_every_single_harmonic_test():
    data = load_material_workbook(WORKBOOK)["Al2024_T3_Gates"]
    # 45 single-harmonic failures, then the 4 triangular paths (d153), and 3 run-outs
    assert (len(data["cases"]), len(data["runouts"])) == (49, 3)
    assert data["excluded_observations"] == []
    material = data["material"]
    assert (material["b_fat"], material["b0"], material["E_MPa"]) == (-0.133, -0.078, 73400.0)


def test_triangular_tests_are_the_fig5_polygons():
    """d153: Fig. 5, one period (-sigma_a, 0) -> (sigma_a, tau_a) -> (sigma_a, -tau_a)."""
    from multifat.imp.paths import is_polygon_case

    data = load_material_workbook(WORKBOOK)["Al2024_T3_Gates"]
    tri = [c for c in data["cases"].values() if is_polygon_case(c)]
    assert [c["meta"]["Nf_cycles"] for c in tri] == [14806, 15000, 70818, 81119]
    for case, (sa, ta) in zip(tri, [(214, 107), (214, 107), (79, 159), (79, 159)]):
        S = case["path"]["S"]
        assert [(v[1, 1], v[0, 1]) for v in S] == [(-sa, 0), (sa, ta), (sa, -ta)]
        assert case["meta"]["path_kind"] == "polygon"

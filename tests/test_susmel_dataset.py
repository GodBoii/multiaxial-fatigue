"""Al6082_T6_Susmel: life dataset from Susmel & Petrone (2003) (decision d144).

Source: ESIS Publication 31 (2003) 83-104, doi:10.1016/S1566-1369(03)80006-7, Tables 2-5 and
Fig. 13, transcribed in Experimental_Data/sources/Susmel2003/al6082_t6_tables.csv;
tools/build_susmel_al6082.py documents the scope and builds the workbook.

The transcription is checked against what the paper derives from it: the ratio lambda of each
test and the Woehler curves of Fig. 13, which the authors fitted (log N on log tau_a, tau_a the
shear stress amplitude on the plane of maximum shear amplitude, from the measured stresses) to the
bending and torsion tests.
"""

import math
import sys
from pathlib import Path

import numpy as np
import openpyxl
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from build_susmel_al6082 import SOURCE, build, read_transcription, workbook_loads  # noqa: E402

from multifat.imp.experimental_data import (  # noqa: E402
    extract_pure_torsion,
    extract_uniaxial_tension,
    load_material_workbook,
)

WORKBOOK = ROOT / "Experimental_Data" / "24_Al6082_T6_Susmel.xlsx"
PROPS, CURVES, TESTS = read_transcription()


def _rows(path, sheet):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    return [tuple(r) for r in wb[sheet].iter_rows(values_only=True)]


def _woehler(table, nominal):
    """Fig. 13 fit: log10 N = a - k log10 tau_a; returns (k, tau_a at N_Ref)."""
    tests = [t for t in TESTS if t["table"] == table]
    loads = [workbook_loads(t) if nominal else t for t in tests]
    tau = np.array([math.hypot(x["sa"] / 2.0, x["ta"]) for x in loads])
    slope, a = np.polyfit(np.log10(tau), np.log10([t["N"] for t in tests]), 1)
    k = -slope
    return k, 10.0 ** ((a - math.log10(CURVES["common"]["N_Ref"])) / k)


def test_committed_workbook_is_the_build(tmp_path):
    info = build(SOURCE, tmp_path / "susmel.xlsx")
    for sheet in ("Summary", "Dataset"):
        assert _rows(tmp_path / "susmel.xlsx", sheet) == _rows(WORKBOOK, sheet)
    assert (info["Sigm1"], info["Taum1"], info["N_ref"], info["rows"]) == (133.0, 76.8, 2e6, 44)


def test_table_counts():
    """p. 90: 44 specimens; Tables 2-5 hold 8, 8, 12 and 16 tests."""
    counts = {}
    for t in TESTS:
        counts[t["table"]] = counts.get(t["table"], 0) + 1
    assert counts == {"2": 8, "3": 8, "4": 12, "5": 16}


def test_printed_lambda_follows_from_the_stresses():
    """lambda = tau_xy,a / sigma_x,a; printed to two decimals (one for the torsion tests)."""
    for t in TESTS:
        if t["table"] == "2":
            continue
        digits = 1 if t["table"] == "3" else 2
        # the stresses are printed as integers: half a unit on sigma_x,a moves lambda by
        # lambda / (2 sigma_x,a), up to 0.35 for the torsion tests
        tol = 0.5 * 10.0**-digits + t["lam"] / (2.0 * t["sa"])
        assert t["ta"] / t["sa"] == pytest.approx(t["lam"], abs=tol), t["specimen"]


@pytest.mark.parametrize(
    "table, curve, k_tol, tau_tol",
    [("2", "bending", 0.02, 0.05), ("3", "torsion", 0.01, 0.05)],
)
def test_fig13_curves_from_the_measured_stresses(table, curve, k_tol, tau_tol):
    """Fig. 13: k_tau and tau_A,Ref (2e6 cycles) of bending (rho = 1) and torsion (rho = 0).

    Fitted on the measured stresses as printed: bending gives k = 6.968 (Fig. 13: 6.98) and
    66.51 MPa (66.5), torsion 7.996 (7.99) and 76.77 MPa (76.8), within the rounding of the
    printed constants and stresses.
    """
    k, tau_ref = _woehler(table, nominal=False)
    assert k == pytest.approx(CURVES[curve]["k_tau"], abs=k_tol)
    assert tau_ref == pytest.approx(CURVES[curve]["tau_A_Ref_MPa"], abs=tau_tol)


def test_nominal_calibration_tests_move_fig13_by_less_than_half_a_percent():
    """d144: Tables 2-3 enter the workbook as nominal loading; the curves barely move."""
    for table, curve in (("2", "bending"), ("3", "torsion")):
        _, tau_ref = _woehler(table, nominal=True)
        assert tau_ref == pytest.approx(CURVES[curve]["tau_A_Ref_MPa"], rel=0.005)


def test_workbook_design_sets_are_the_calibration_tests():
    data = load_material_workbook(WORKBOOK)
    block = data["Al6082_T6_Susmel"]
    assert (len(block["cases"]), len(block["runouts"])) == (44, 0)
    assert (block["material"]["E_MPa"], block["material"]["nu"]) == (69400.0, 0.33)
    assert len(extract_uniaxial_tension(data)["Al6082_T6_Susmel"]["points"]) == 8
    assert len(extract_pure_torsion(data)["Al6082_T6_Susmel"]["points"]) == 8

"""Al7075_T651_Karolczuk: life dataset from Karolczuk, Kluger & Palin-Luc (2021) (decision d145).

Source: Int J Fatigue 147 (2021) 106174, doi:10.1016/j.ijfatigue.2021.106174, Tables 1-2,
transcribed in Experimental_Data/sources/Karolczuk2021/al7075_t651_table1.csv;
tools/build_karolczuk_al7075.py documents the scope and builds the workbook.

The transcription is checked against Table 2: the Kohout-Vechet curves with the printed
coefficients give the printed coefficients of determination on the 19 failures of each series.
The printed RMSE (16.8 and 6.5 MPa) is not reproduced by one consistent definition (SSE/m gives
15.4 and 6.2 MPa, SSE/(m - 4) 17.3 and 7.0 MPa), so it is not tested.
"""

import sys
from pathlib import Path

import numpy as np
import openpyxl
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from build_karolczuk_al7075 import SOURCE, build, kohout_vechet, read_transcription  # noqa: E402

from multifat.imp.experimental_data import (  # noqa: E402
    extract_pure_torsion,
    extract_uniaxial_tension,
    load_material_workbook,
)

WORKBOOK = ROOT / "Experimental_Data" / "25_Al7075_T651_Karolczuk.xlsx"
PROPS, CURVES, TESTS = read_transcription()


def _rows(path, sheet):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    return [tuple(r) for r in wb[sheet].iter_rows(values_only=True)]


def test_committed_workbook_is_the_build(tmp_path):
    info = build(SOURCE, tmp_path / "karolczuk.xlsx")
    for sheet in ("Summary", "Dataset"):
        assert _rows(tmp_path / "karolczuk.xlsx", sheet) == _rows(WORKBOOK, sheet)
    assert (info["Sigm1"], info["Taum1"], info["rows"], info["runouts"]) == (234.5, 127.4, 82, 4)


def test_table1_counts():
    """Table 1: 21 bending, 21 torsion (2 run-outs each), 20 + 20 proportional tests."""
    counts = {}
    for t in TESTS:
        counts[t["series"]] = counts.get(t["series"], 0) + 1
    assert counts == {"bending": 21, "torsion": 21, "ratio 1.02": 20, "ratio 0.50": 20}
    for series in ("bending", "torsion"):
        assert sum(t["runout"] for t in TESTS if t["series"] == series) == 2


@pytest.mark.parametrize("series, column, r2", [("bending", "sa", 0.909), ("torsion", "ta", 0.977)])
def test_table2_coefficient_of_determination(series, column, r2):
    """Table 2: R^2 of the Kohout-Vechet curve on the m = 19 failures of each series."""
    failures = [t for t in TESTS if t["series"] == series and not t["runout"]]
    assert len(failures) == 19
    stress = np.array([t[column] for t in failures])
    fitted = np.array([kohout_vechet(CURVES[series], t["N"]) for t in failures])
    sse = float(((stress - fitted) ** 2).sum())
    sst = float(((stress - stress.mean()) ** 2).sum())
    assert 1.0 - sse / sst == pytest.approx(r2, abs=0.0005)


def test_ratio_series_follow_their_nominal_ratio():
    """tau_a / sigma_a = 1.02 and 0.50 within the integer rounding of the printed stresses."""
    for t in TESTS:
        if t["series"].startswith("ratio"):
            ratio = float(t["series"].split()[1])
            assert t["ta"] / t["sa"] == pytest.approx(ratio, abs=0.5 / t["sa"] * (1 + ratio) + 0.01)


def test_workbook_imports_with_both_design_sets():
    data = load_material_workbook(WORKBOOK)
    block = data["Al7075_T651_Karolczuk"]
    assert (len(block["cases"]), len(block["runouts"])) == (78, 4)
    assert (block["material"]["E_MPa"], block["material"]["nu"]) == (72000.0, 0.33)
    assert len(extract_uniaxial_tension(data)["Al7075_T651_Karolczuk"]["points"]) == 19
    assert len(extract_pure_torsion(data)["Al7075_T651_Karolczuk"]["points"]) == 19

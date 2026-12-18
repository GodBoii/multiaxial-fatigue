"""The 34Cr4 workbooks against Heidenreich, Richter & Zenner (1984), Table 2 (d149).

The transcription is Experimental_Data/sources/HRZ1984/34cr4_table2.csv. Every workbook row that
the paper contains is matched to its series: amplitudes, means and phases agree within the
rounding of the printed ratios. Rows 5-7 of 5_34Cr4 (FatLim HRZ15-17) are not in the paper.
"""

from __future__ import annotations

import csv
from pathlib import Path

import pytest
from openpyxl import load_workbook

from multifat.imp.experimental_data import load_material_workbook
from multifat.imp.overlays import apply_overlay_to_workbook

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "Experimental_Data"
TABLE = DATA / "sources" / "HRZ1984" / "34cr4_table2.csv"

# Workbook column headers (supplied spelling).
AX_A, AX_M = "Amplitute AXIAL stress  (MPa)", "Mean AXIAL stress  (MPa)"
RA_A, RA_M = "Amplitute RADIAL stress  (MPa)", "Mean RADIAL stress  (MPa)"
SH_A, SH_M = "Amplitute SHEAR stress  (MPa)", "Mean SHEAR stress  (MPa)"
PH_AX, PH_SH = "Phase AXIAL load (°)", "Phase TORSIONAL load (°)"
F_AX, F_SH = "Freq AXIAL load[Hz]", "Freq TORSIONAL load [Hz]"

# Workbook sheet row -> (series, charge). None: not in Table 2.
MAP_5 = {
    2: (1, 1),
    3: (2, 1),
    4: (5, 1),
    5: None,
    6: None,
    7: None,
    8: (6, 1),
    9: (7, 1),
    10: (8, 1),
    11: (9, 1),
    12: (10, 1),
    13: (11, 1),
    14: (12, 1),
    15: (13, 1),
    16: (14, 1),
    17: (15, 1),
    18: (16, 1),
    19: (17, 1),
    20: (4, 1),
    21: (18, 1),
}
MAP_22 = {
    r: (s, 3)
    for r, s in zip(range(28, 43), (27, 28, 30, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 29, 31))
}


def _table():
    lines = [ln for ln in TABLE.read_text(encoding="utf-8").splitlines() if not ln.startswith("#")]
    out = {}
    for row in csv.DictReader(lines):
        if row["charge"]:
            out[(int(row["series"]), int(row["charge"]))] = row
    return out


def _rows(name):
    """Dataset rows of a workbook after its overlay, keyed by sheet row."""
    path = DATA / name
    wb = load_workbook(path, data_only=True)
    apply_overlay_to_workbook(wb, path)
    ws = wb["Dataset"]
    header = [c.value for c in ws[1]]
    out = {}
    for cells in ws.iter_rows(min_row=2):
        values = [c.value for c in cells]
        if values[0] is None:
            continue
        out[cells[0].row] = dict(zip(header, values))
    return out


def _f(row, key):
    value = row.get(key)
    return 0.0 if value in (None, "", "Null") else float(value)


def _expected(t):
    """Absolute amplitudes and means (MPa) of one Table 2 series."""
    ref = float(t["limit_MPa"])
    r = {k: float(t[k]) for k in ("sxa", "sxm", "sya", "sym", "txya", "txym")}
    return {k: v * ref for k, v in r.items()}


def _phase(value):
    return float(value) if value not in ("", None) else 0.0


def test_transcription_has_42_series_and_three_charges():
    rows = [
        ln
        for ln in TABLE.read_text(encoding="utf-8").splitlines()
        if ln and not ln.startswith("#") and not ln.startswith("series")
    ]
    assert {int(r.split(",")[0]) for r in rows} == set(range(1, 43))
    assert {r.split(",")[1] for r in rows} == {"1", "2", "3", ""}


@pytest.mark.parametrize("sheet_row,key", sorted(MAP_5.items()))
def test_5_34cr4_rows_match_table2(sheet_row, key):
    row = _rows("5_34Cr4.xlsx")[sheet_row]
    if key is None:
        # FatLim HRZ15-17, "referenced only by Weber": in phase, no matching series.
        assert _f(row, PH_SH) == 0 and _f(row, SH_A) > 0
        table = _table()
        assert not any(
            t["charge"] == "1"
            and t["sxa"] == "1"
            and _phase(t["delta_xy"]) == 0
            and abs(float(t["txya"]) - _f(row, SH_A) / _f(row, AX_A)) < 0.02
            and float(t["txym"]) == 0
            and float(t["sxm"]) == 0
            for t in table.values()
        )
        return
    t = _table()[key]
    exp = _expected(t)
    assert _f(row, AX_A) == pytest.approx(exp["sxa"], abs=0.6)
    assert _f(row, AX_M) == pytest.approx(exp["sxm"], abs=0.6)
    assert _f(row, SH_A) == pytest.approx(exp["txya"], abs=0.6)
    assert _f(row, SH_M) == pytest.approx(exp["txym"], abs=0.6)
    if exp["txya"]:
        assert _f(row, PH_SH) - _f(row, PH_AX) == pytest.approx(_phase(t["delta_xy"]))


def test_21_34cr4_zenner1983_rows_match_table2_charge_2():
    rows = _rows("21_34Cr4_Zenner1983.xlsx")
    table = _table()
    for sheet_row, series in zip(range(22, 28), (19, 20, 23, 24, 25, 21)):
        row = rows[sheet_row]
        t = table[(series, 2)]
        exp = _expected(t)
        assert _f(row, AX_A) == pytest.approx(exp["sxa"], abs=0.6), sheet_row
        assert _f(row, AX_M) == pytest.approx(exp["sxm"], abs=0.6), sheet_row
        assert _f(row, SH_A) == pytest.approx(exp["txya"], abs=0.6), sheet_row
        assert _f(row, SH_M) == pytest.approx(exp["txym"], abs=0.6), sheet_row
        assert _f(row, PH_SH) - _f(row, PH_AX) == pytest.approx(_phase(t["delta_xy"]))
        # d149: series 21 has lambda_xy = 4; the overlay gives the torsion that frequency ratio.
        assert _f(row, F_SH) / _f(row, F_AX) == pytest.approx(float(t["lambda_xy"]))


def test_series_21_is_excluded_as_non_synchronous():
    block = next(iter(load_material_workbook(DATA / "21_34Cr4_Zenner1983.xlsx").values()))
    assert len(block["runouts"]) == 5
    excluded = block["excluded_observations"]
    assert len(excluded) == 1
    assert "frequencies" in str(excluded[0])


@pytest.mark.parametrize("sheet_row,key", sorted(MAP_22.items()))
def test_22_34cr4_fkm105_rows_match_table2_charge_3(sheet_row, key):
    """Series 27-41; the hoop-only series 28 and 30 sit in the axial slot (same uniaxial state)."""
    row = _rows("22_34Cr4_FKM105.xlsx")[sheet_row]
    t = _table()[key]
    exp = _expected(t)
    if key[0] in (28, 30):
        exp["sxa"], exp["sxm"], exp["sya"], exp["sym"] = exp["sya"], exp["sym"], 0.0, 0.0
    assert _f(row, AX_A) == pytest.approx(exp["sxa"], abs=0.6)
    assert _f(row, AX_M) == pytest.approx(exp["sxm"], abs=0.6)
    assert _f(row, RA_A) == pytest.approx(exp["sya"], abs=0.6)
    assert _f(row, RA_M) == pytest.approx(exp["sym"], abs=0.6)
    assert _f(row, SH_A) == pytest.approx(exp["txya"], abs=0.6)
    assert _f(row, SH_M) == pytest.approx(exp["txym"], abs=0.6)

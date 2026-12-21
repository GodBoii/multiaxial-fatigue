"""Summary identity checks: batch IDs, declared aliases and cross-author limit means (d158)."""

import pytest

from multifat.imp import experimental_data as exp
from multifat.imp.experimental_data import load_material_workbook
from multifat.imp.schema import ValidationReport
from workbook_factory import revised_row, write_revised_workbook


def _rows():
    return [
        revised_row(
            {
                "Specimen name": f"T{i}",
                "Number of cycles to failure": n,
                "Amplitute AXIAL stress  (MPa)": s,
            }
        )
        for i, (n, s) in enumerate([(1e4, 600), (3e4, 520), (1e5, 450), (3e5, 400), (1e6, 350)])
    ]


def _summary(name, authors, sigm1, taum1, ratio=-1):
    return [f"doi-{authors}", authors, 2020, name, 206000, 0.3, 900, 750, sigm1, taum1, 2e6, ratio]


def _load(path, overlay=None):
    report = ValidationReport(file=path.name)
    (block,) = load_material_workbook(path, report=report, overlay=overlay).values()
    return block, report


def _identity(tmp_path, stem, names):
    rows = [_summary(name, "A", 420, 300) for name in names]
    path = write_revised_workbook(tmp_path / f"{stem}.xlsx", _rows(), summary_rows=rows)
    return _load(path, overlay=False)[0]["identity_issues"]  # stems of real workbooks


@pytest.mark.parametrize(
    "stem, names",
    [
        ("2_CX18", ["XC18"]),  # d121
        ("1_Ti6Al4V_Meneghetti", ["Ti6Al4V", "Ti64Al4V"]),  # d108, d112
        ("6_42CrMo4_Santus", ["42CrMo4_QT"]),  # d112
    ],
)
def test_declared_alias_is_not_a_conflict(tmp_path, stem, names):
    assert _identity(tmp_path, stem, names) == []


@pytest.mark.parametrize("stem", ["21_34Cr4_Zenner1983", "22_34Cr4_FKM105"])
def test_batch_suffix_is_not_a_conflict(tmp_path, stem):
    assert _identity(tmp_path, stem, ["34Cr4"]) == []


@pytest.mark.parametrize(
    "stem, names",
    [
        ("13_S65A", ["SAE 52100"]),  # d124 keeps the file name, the steels differ
        ("21_34Cr4_Zenner1983", ["42CrMo4"]),
        ("22_34Cr4_FKM105", ["34Cr4_Zenner1983"]),  # another batch of the same material
    ],
)
def test_genuine_conflict_still_warns(tmp_path, stem, names):
    (issue,) = _identity(tmp_path, stem, names)
    assert "conflicts with Summary names" in issue


def test_cross_author_limits_are_averaged_and_flagged(tmp_path):
    rows = [
        _summary("Synthetic steel", "Rossi M, Bianchi L.", 420, 300),
        _summary("Synthetic steel", "Verdi G et al.", 440, 320),
    ]
    path = write_revised_workbook(tmp_path / "Synthetic_steel.xlsx", _rows(), summary_rows=rows)
    block, report = _load(path)
    assert block["material"]["Tensile_fatigue_limit_MPa"] == 430
    assert block["material"]["Torsional_fatigue_limit_MPa"] == 310
    assert block["property_issues"] == {}  # the averages are kept and used
    sigm1, taum1 = [i for i in block["identity_issues"] if "averaged across" in i]
    assert sigm1.startswith("Sigm1 is averaged across 2 author groups")
    assert "420 MPa (row 2, Rossi M, Bianchi L.)" in sigm1
    assert "440 MPa (row 3, Verdi G et al.)" in sigm1
    assert taum1.startswith("Taum1 is averaged")
    assert any(w.startswith("Summary: Taum1 is averaged") for w in report.warnings)


def test_same_authors_are_averaged_without_flag(tmp_path):
    # 30NCD16: Lasserre & Froustey 1992 and Froustey & Lasserre 1989 rows carry one Authors cell
    rows = [
        _summary("Synthetic steel", "Lasserre S, Froustey C.", 710, 450),
        _summary("Synthetic steel", " lasserre s, froustey c ", 660, 410),
    ]
    path = write_revised_workbook(tmp_path / "Synthetic_steel.xlsx", _rows(), summary_rows=rows)
    block, report = _load(path)
    assert block["material"]["Tensile_fatigue_limit_MPa"] == 685
    assert block["material"]["Torsional_fatigue_limit_MPa"] == 430
    assert block["property_issues"] == {}
    assert not any("averaged across" in i for i in block["identity_issues"])
    assert not any("averaged across" in w for w in report.warnings)


def test_rows_not_at_reversed_ratio_are_not_compared(tmp_path):
    rows = [
        _summary("Synthetic steel", "A", 420, 300),
        _summary("Synthetic steel", "B", 600, 500, ratio=0),
    ]
    path = write_revised_workbook(tmp_path / "Synthetic_steel.xlsx", _rows(), summary_rows=rows)
    block = _load(path)[0]
    assert block["property_issues"] == {}
    assert not any("averaged across" in i for i in block["identity_issues"])


def test_declared_compatible_authors_are_not_flagged(tmp_path, monkeypatch):
    monkeypatch.setitem(
        exp.COMPATIBLE_LIMIT_AUTHORS,
        "Synthetic_steel",
        (frozenset({exp._author_group("Santus et al."), exp._author_group("Benedetti et al.")}),),
    )
    rows = [
        _summary("Synthetic steel", "Santus et al.", 420, 300),
        _summary("Synthetic steel", "Benedetti et al.", 440, 320),
    ]
    path = write_revised_workbook(tmp_path / "Synthetic_steel.xlsx", _rows(), summary_rows=rows)
    block, _ = _load(path)
    assert block["material"]["Tensile_fatigue_limit_MPa"] == 430
    assert not any("averaged across" in i for i in block["identity_issues"])


def test_author_group_normalisation():
    assert exp._author_group("Meneghetti et al.") == exp._author_group("MENEGHETTI  ET AL")
    assert exp._author_group("Gates NR, Fatemi A.") == "gates nr fatemi a"
    assert exp._author_group(None) == ""

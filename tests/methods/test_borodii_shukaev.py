"""Borodii & Shukaev (2007) static hardening beta (Eq. 4) and the fit of Eq. (5).

M.V. Borodii, S.M. Shukaev, Int. J. Fatigue 29 (2007) 1184-1191,
doi:10.1016/j.ijfatigue.2006.06.014, checked against the PDF supplied by the maintainer.

Findings:
- Table 3: beta = sigma_u / sigma_y - 1 of 23 materials to print precision;
- 800H [36] prints 1.52 against 530/200 - 1 = 1.65 (strict xfail, unexplained; a yield strength
  of 210 MPa would give 1.52);
- Eq. (5) is checked at the category bounds stated on p. 1187 (beta 0.2 -> about 10 %, beta 1 ->
  about 35 %, the medium category).
"""

import pytest
from _paper import load_table

from multifat.eval.np_sensitivity import np_hardening_borodii_shukaev, static_hardening

TABLE = load_table("borodii2007_table3")


def _rows():
    for row in TABLE.itertuples(index=False):
        marks = []
        if row.material.startswith("800H"):
            marks = [
                pytest.mark.xfail(strict=True, reason="Table 3 prints 1.52; 530/200 - 1 = 1.65")
            ]
        yield pytest.param(row.sy, row.su, row.beta, id=row.material, marks=marks)


@pytest.mark.parametrize("sy, su, printed", list(_rows()))
def test_table3_static_hardening(sy, su, printed):
    decimals = len(str(printed).split(".")[1])
    assert static_hardening(su, sy) == pytest.approx(printed, abs=0.5 * 10**-decimals + 1e-9)


def test_eq5_category_bounds():
    # "up to 10 %" for beta <= 0.2 and "up to 35 %" for beta up to 1 (p. 1187)
    assert np_hardening_borodii_shukaev(0.2) == pytest.approx(0.083, abs=0.001)
    assert np_hardening_borodii_shukaev(1.0) == pytest.approx(0.305, abs=0.001)
    assert np_hardening_borodii_shukaev(0.0) == pytest.approx(10**-1.22)

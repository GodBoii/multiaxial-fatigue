"""k_MGSE from the Basquin constants the models use (issue #177, decision d148)."""

from pathlib import Path

import pytest

from multifat.cli.calibrate import calibrate_workbook
from multifat.eval.material_fits import zhu_k_mgse
from multifat.imp.experimental_data import load_material_workbook

GATES = Path(__file__).resolve().parents[1] / "Experimental_Data" / "23_Al2024_T3_Gates.xlsx"


def test_k_mgse_uses_the_workbook_constants_when_given():
    (block,) = load_material_workbook(GATES).values()
    m = block["material"]
    out = calibrate_workbook(GATES, planes=False, constants=True)
    expected = zhu_k_mgse(m["sigma_f"], m["b_fat"], m["tau_f"], m["b0"], m["E_MPa"], m["nu"])
    assert out["params"]["k_MGSE"] == pytest.approx(expected, rel=1e-12)
    assert out["source"]["k_MGSE"].endswith("(sigma_f, b_fat, tau_f, b0 from the workbook)")
    # The fitted curves are still recorded, but none of their tests are design points of k_MGSE.
    assert out["params"]["sigma_f"] != m["sigma_f"]
    assert out["design_case_ids"]["k_MGSE"] == []

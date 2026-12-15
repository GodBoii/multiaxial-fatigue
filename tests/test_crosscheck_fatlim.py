"""tools/crosscheck_fatlim.py: workbook limit states matched with the FatLim load cases."""

import importlib.util
from pathlib import Path

from multifat.imp.experimental_data import load_material_workbook

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "crosscheck_fatlim", ROOT / "tools" / "crosscheck_fatlim.py"
)
tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tool)


def test_phase_sign_conventions_are_both_accepted():
    a = {"axial": (300, 0, 0), "hoop": (0, 0, 0), "radial": (0, 0, 0), "torsion": (150, 0, 60)}
    b = {**a, "torsion": (150, 0, 300)}
    c = {**a, "torsion": (150, 0, 90)}
    assert tool.same_loads(a, b) and not tool.same_loads(a, c)


def test_34cr4_hrz_limit_states_are_the_twelve_fatlim_items():
    """The 12 FatLim HRZ load cases are rows of 5_34Cr4; its 2 references and 6 more are not."""
    block = next(iter(load_material_workbook(ROOT / "Experimental_Data" / "5_34Cr4.xlsx").values()))
    result = tool.match(block, tool.fatlim_rows(), 1.0, 1.5)
    assert sorted(r for _, r in result["matched"]) == list(range(172, 184))
    assert result["fatlim_limits"] == [(410.0, 256.0)]
    assert sorted(result["unmatched"]) == [2, 3, 5, 6, 7, 10, 12, 20]

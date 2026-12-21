"""The 25CrMo4 limit states are at the staircase life of Troost et al. 1987 (decision d157)."""

from pathlib import Path

import pytest

from multifat.imp.classification import classify_dataset
from multifat.imp.experimental_data import load_material_workbook

WORKBOOK = Path(__file__).resolve().parents[1] / "Experimental_Data" / "3_25CrMo4.xlsx"


@pytest.fixture(scope="module")
def block():
    return load_material_workbook(WORKBOOK)["25CrMo4"]


def test_limit_states_carry_the_staircase_life(block):
    # Troost, Akin & Klubberg (1987), Table 1 p. 482: staircase limits at N_G = 2e6 cycles
    lives = [c["meta"]["Nf_cycles"] for c in block["runouts"].values()]
    assert len(lives) == 11
    assert set(lives) == {2_000_000}


def test_no_runout_below_reference_life_diagnostic(block):
    result = classify_dataset(block, "25CrMo4")
    assert result["workflow"] == "fatigue_limit"
    assert not any("below" in d for d in result["diagnostics"])

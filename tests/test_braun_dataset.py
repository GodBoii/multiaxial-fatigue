"""The Braun et al. 2024 rows of 8_AISI316L form their own batch, 27_AISI316L_Braun (d160)."""

import importlib.util
from pathlib import Path

from openpyxl import load_workbook

from multifat.imp.experimental_data import load_material_workbook

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "Experimental_Data"


def _specimens(block):
    return {
        c["meta"]["specimen_id"] for c in [*block["cases"].values(), *block["runouts"].values()]
    }


def test_braun_rows_leave_the_janssens_dataset():
    janssens = load_material_workbook(FOLDER / "8_AISI316L.xlsx")["AISI316L"]
    braun = load_material_workbook(FOLDER / "27_AISI316L_Braun.xlsx")["AISI316L_Braun"]
    assert (len(janssens["cases"]), len(janssens["runouts"])) == (17, 10)
    assert (len(braun["cases"]), len(braun["runouts"])) == (14, 3)
    assert not _specimens(janssens) & _specimens(braun)
    # Janssens' constants are those of its own R = -1 row (d114)
    m = janssens["material"]
    assert (m["Tensile_strength_MPa"], m["Tensile_fatigue_limit_MPa"]) == (585, 271.6)
    assert m["Torsional_fatigue_limit_MPa"] == 144


def test_braun_has_no_r_m1_limits_nor_bulk_elastic_constants():
    m = load_material_workbook(FOLDER / "27_AISI316L_Braun.xlsx")["AISI316L_Braun"]["material"]
    assert m["Tensile_fatigue_limit_MPa"] is None and m["Torsional_fatigue_limit_MPa"] is None
    assert m["E_MPa"] is None and m["nu"] is None  # d056: X-ray constants are not bulk values


def test_builder_reproduces_the_committed_rows(tmp_path):
    spec = importlib.util.spec_from_file_location(
        "build_braun", ROOT / "tools" / "build_braun_aisi316l.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    rebuilt = module.build(output=tmp_path / "braun.xlsx")
    for sheet in ("Summary", "Dataset"):
        a = load_workbook(rebuilt, data_only=True)[sheet]
        b = load_workbook(FOLDER / "27_AISI316L_Braun.xlsx", data_only=True)[sheet]
        assert list(a.iter_rows(values_only=True)) == list(b.iter_rows(values_only=True))


def test_only_plain_base_material_rows():
    ws = load_workbook(FOLDER / "27_AISI316L_Braun.xlsx", data_only=True)["Dataset"]
    header = [c.value for c in ws[1]]
    rows = list(ws.iter_rows(min_row=2, values_only=True))
    assert len(rows) == 17
    assert {r[header.index("Notched")] for r in rows} == {"No"}


def test_digitised_rows_reproduce_fig13i():
    """Braun et al. 2024, Fig. 13(i), wrought plain, R = 0: Delta sigma_R,50% = 387.8 MPa, k = 8.33.

    Eq. (2), N = 1e6 (Delta sigma / Delta sigma_R)^-k, fitted as log N on log Delta sigma on the
    failures below 1e6 cycles (the paper leaves out those between 1e6 and 2e6). The rows are
    digitised from the figure, which bounds the agreement: 384.6 MPa (-0.8 %) and k = 7.84.
    """
    import numpy as np

    block = load_material_workbook(FOLDER / "27_AISI316L_Braun.xlsx")["AISI316L_Braun"]
    points = []
    for case in block["cases"].values():
        n_f = case["meta"]["Nf_cycles"]
        if n_f < 1e6:
            h = case["harmonics"]
            amplitude = float(np.hypot(h["S_sin"][1, 1], h["S_cos"][1, 1]))  # axial: sigma_yy
            assert h["S_mean"][1, 1] == amplitude  # R = 0
            points.append((2.0 * amplitude, n_f))
    assert len(points) == 13
    slope, intercept = np.polyfit(*np.log10(np.array(points)).T, 1)
    k = -slope
    delta_sigma_r = 10 ** ((intercept - 6.0) / k)
    assert abs(delta_sigma_r / 387.8 - 1.0) < 0.01
    assert abs(k / 8.33 - 1.0) < 0.07

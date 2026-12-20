"""FS on the triangular paths of Gates & Fatemi (2017), Fig. 6 (decisions d152, d153).

Gates NR, Fatemi A, Int J Fatigue 100 (2017) 322-336, doi:10.1016/j.ijfatigue.2017.03.042.
The "discriminating" tests were designed so that the original FS parameter predicts the same
life on the triangular paths (Fig. 5, k = 0.5 and 2) and in torsion with static tension (STSA,
lambda = 0.93): "the original form of the FS parameter predicts the same life in all cases"
(p. 332). Fig. 6 plots these FS lives, computed with k = 1 and the uniaxial properties of
Table 1 through Eq. (2):

    (Delta gamma_max / 2)(1 + k sigma_n,max / sigma_y)
        = [(1 + nu_e) sigma_f'/E (2N)^b + (1 + nu_p) eps_f' (2N)^c] [1 + k sigma_f'/(2 sigma_y) (2N)^b]

with nu_p = 0.5. The stresses come from the workbook `23_Al2024_T3_Gates` (Table 2): the
triangles as polygons of the Paths sheet, STSA as one harmonic. The strains of Table 2 are
elastic (gamma_a = tau_a / G), as in the repository.

The lives of Fig. 6 are reproduced on the plane of largest FS damage (the `_ext` variant), the
critical-plane reading of the paper's text (p. 323: the critical plane "taken to be the one
experiencing the largest cumulative damage"). On the plane of largest shear strain range (the
`""` variant) the k = 2 path and STSA give longer lives (about 113 000 and 96 000), which the
figure does not show; the test records this difference.

Tolerance: one pixel of the digitised bars is 0.66 % in 2Nf, and the stresses of Table 2 are
printed to the MPa: 0.5 MPa on tau_a = 159 MPa moves 2Nf of the k = 2 path by 1.7 %, on
sigma_a = 79 MPa by 0.5 %. Together about 2.9 %, so the lives are compared within 3 %; the
largest deviation is +1.9 % (k = 2), the others +0.1 % and +0.4 %.
"""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
import pytest
from scipy.optimize import brentq

from multifat.cli.run import DCMESH_N1, DCMESH_N2, build_R_list
from multifat.imp.experimental_data import extract_tensor, load_material_workbook
from multifat.imp.paths import is_polygon_case
from multifat.models.registry import get_models

ROOT = Path(__file__).resolve().parents[2]
FIG6 = ROOT / "tests" / "data" / "papers" / "gates2017_fig6.csv"
WORKBOOK = ROOT / "Experimental_Data" / "23_Al2024_T3_Gates.xlsx"
NU_PLASTIC = 0.5
K_FIG6 = 1.0


def _fig6():
    with open(FIG6, encoding="utf-8") as fh:
        return list(csv.DictReader(line for line in fh if not line.startswith("#")))


def _eq2_reversals(dp: float, m: dict) -> float:
    """2Nf from Eq. (2) with the Table 1 constants, k = 1."""

    def residual(x):
        strain = (1 + m["nu"]) * m["sigma_f"] / m["E_MPa"] * x ** m["b_fat"]
        strain += (1 + NU_PLASTIC) * m["epsilon_f"] * x ** m["c_fat"]
        normal = 1 + K_FIG6 * m["sigma_f"] / (2 * m["Yield_strength_MPa"]) * x ** m["b_fat"]
        return strain * normal - dp

    return brentq(residual, 1.0, 1e12)


@pytest.fixture(scope="module")
def evaluated():
    block = load_material_workbook(WORKBOOK)["Al2024_T3_Gates"]
    m = block["material"]
    params = dict(E=m["E_MPa"], nu=m["nu"], Sy=m["Yield_strength_MPa"], k_FS=K_FIG6)
    model = get_models(["FS"])[0]
    R_list = build_R_list(n1=DCMESH_N1, n2=DCMESH_N2)
    data = {"Al2024_T3_Gates": block}
    values = {}
    for cid, case in block["cases"].items():
        h_sa = case["path"]["S"][:, 1, 1].max() if is_polygon_case(case) else None
        if is_polygon_case(case):
            key = f"Tri_k{0.5 if h_sa == 214 else 2}"
            z = np.zeros((3, 3))
            res = model.evaluate_case(
                S0=z, E0=z, S1=z, E1=z, params=params, R_list=R_list, path=case["path"]
            )
        else:
            H = case["harmonics"]
            if not (H["S_mean"][1, 1] == 150 and H["S_sin"][0, 1] == 140):
                continue  # STSA, lambda = 0.93, tensile static stress
            key = "STSA_0.93"
            S0, E0, S1, E1, H = extract_tensor(data, "Al2024_T3_Gates", cid, include_harmonics=True)
            res = model.evaluate_case(
                S0=S0, E0=E0, S1=S1, E1=E1, params=params, R_list=R_list, harmonics=H
            )
        values[key] = res.values
    return values, m


@pytest.mark.parametrize("row", _fig6(), ids=lambda r: r["path"])
def test_fig6_fs_lives_on_the_plane_of_largest_damage(evaluated, row):
    values, m = evaluated
    reversals = _eq2_reversals(values[row["path"]]["_ext"], m)
    assert reversals == pytest.approx(float(row["fs_2Nf_fig6"]), rel=0.03)


def test_fig6_needs_the_plane_of_largest_damage(evaluated):
    """On the plane of largest shear strain range the k = 2 path is far from Fig. 6."""
    values, m = evaluated
    reversals = _eq2_reversals(values["Tri_k2"][""], m)
    assert reversals > 1.2 * 83100

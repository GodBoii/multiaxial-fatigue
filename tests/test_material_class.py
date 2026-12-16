"""Material class gates the steel-form uniform material law (issue #176, decision d147)."""

import pytest
from openpyxl import Workbook

from multifat.eval.material_fits import strain_life_fill
from multifat.imp.experimental_data import summary_material_class
from multifat.models.errors import MissingParamsError
from multifat.models.utils.fatigue_estimation import ensure_axial_fatigue_props


def _summary(values):
    wb = Workbook()
    ws = wb.active
    ws.append(["Material name", "Material class"])
    for v in values:
        ws.append(["X", v])
    ws.append(["Average", values[-1]])
    return ws, len(values) + 2


def test_class_is_read_normalised_and_checked():
    ws, avg = _summary(["Aluminum  Alloy"])
    assert summary_material_class(ws, 1, avg) == ("aluminium alloy", None)
    ws, avg = _summary(["steel", "titanium alloy"])
    assert summary_material_class(ws, 1, avg)[0] is None
    assert "differs" in summary_material_class(ws, 1, avg)[1]
    ws, avg = _summary(["brass"])
    assert "not recognised" in summary_material_class(ws, 1, avg)[1]


@pytest.mark.parametrize("material_class", [None, "steel"])
def test_steel_or_undeclared_keeps_the_estimate(material_class):
    fill = strain_life_fill(800.0, 210000.0, material_class)
    assert set(fill) == {"epsilon_f", "c_fat", "gamma_f", "c0"}
    params = {"Su": 800.0, "E": 210000.0, "material_class": material_class}
    assert ensure_axial_fatigue_props(params).sigma_f == pytest.approx(1200.0)


@pytest.mark.parametrize("material_class", ["aluminium alloy", "titanium alloy", "cast iron"])
def test_other_classes_get_no_estimate(material_class):
    assert strain_life_fill(500.0, 70000.0, material_class) == {}
    params = {"Su": 500.0, "E": 70000.0, "material_class": material_class}
    with pytest.raises(MissingParamsError, match="#176"):
        ensure_axial_fatigue_props(params)

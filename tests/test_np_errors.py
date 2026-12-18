"""Load error against the non-proportionality of the test (examples/np_errors.py, phase 4).

Synthetic checks of the path measures of a harmonic case, the classes and the within-material
contrast; the committed table is checked against the current models and workbooks by its
manifest, as the homepage ranking.
"""

import importlib.util
import pathlib

import numpy as np
import pandas as pd
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("np_errors", ROOT / "examples" / "np_errors.py")
np_errors = importlib.util.module_from_spec(spec)
spec.loader.exec_module(np_errors)


def harmonic(eps_a, gam_a, phase_deg, nu=0.3):
    """Elastic strain harmonics of a tube: axial eps (slot yy), shear gamma (slot xy)."""
    d = np.radians(phase_deg)
    E_sin, E_cos = np.zeros((3, 3)), np.zeros((3, 3))
    E_sin[1, 1] = eps_a
    E_sin[0, 0] = E_sin[2, 2] = -nu * eps_a
    E_sin[0, 1] = E_sin[1, 0] = gam_a / 2 * np.cos(d)
    E_cos[0, 1] = E_cos[1, 0] = -gam_a / 2 * np.sin(d)
    return {"E_mean": np.zeros((3, 3)), "E_sin": E_sin, "E_cos": E_cos}


def test_path_measures_of_harmonic_cases():
    f0, F0 = np_errors.path_measures(harmonic(1e-3, 1e-3, 0))
    assert f0 == pytest.approx(0.0, abs=1e-6) and F0 == pytest.approx(0.0, abs=1e-6)
    f90, F90 = np_errors.path_measures(harmonic(1e-3, 1.3e-3, 90))
    # gamma/sqrt3 = 0.75 eps: an ellipse in the Itoh plane (f_NP < 1), F = 1 for lambda = 1 + nu
    assert 0.5 < f90 < 1.0 and F90 == pytest.approx(1.0, abs=1e-4)
    assert np_errors.np_class(f0) == "proportional"
    assert np_errors.np_class(0.3) == "moderate"
    assert np_errors.np_class(f90) == "strong"


def test_contrast_is_within_material():
    rng = np.random.default_rng(0)
    rows = []
    # material A: strong tests biased by +0.1; material B: no effect but a different level
    for material, shift, level in (("A", 0.1, 0.0), ("B", 0.0, -0.3)):
        for cls, f in (("proportional", 0.0), ("strong", 0.9)):
            e = level + (shift if cls == "strong" else 0.0) + 0.01 * rng.standard_normal(20)
            rows += [("fatigue_life", material, "M1", x, f, f) for x in e]
    df = pd.DataFrame(rows, columns=["assessment", "material", "method", "error", "f_np", "F"])
    df["np_class"] = df["f_np"].map(np_errors.np_class)
    df["approach"] = "Invariant"
    table = np_errors.summary(df)
    (c,) = table[table["level"] == "contrast"].itertuples()
    assert c.n_materials == 2
    assert c.bias == pytest.approx(0.05, abs=0.01)  # median of +0.1 and 0
    assert set(table["level"]) == {"approach", "approach_material", "method", "contrast"}


def test_committed_table_matches_models_and_workbooks():
    """The manifest of np_errors.csv names the current models and dataset fingerprints."""
    assert np_errors.main(["--check"]) == 0

"""Comparisons on shared observations, per material (decision d155)."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from freeze_cohort import shared_rows  # noqa: E402


def _rows(spec):
    return pd.DataFrame(
        [dict(Material=m, Method=k, Observation_id=o, Flag=f, Error_load=e)
         for m, k, o, f, e in spec]
    )  # fmt: skip


def test_methods_share_the_observations_all_of_them_assess():
    rows = _rows(
        [("M", "A", o, 1, 0.1) for o in ("o1", "o2", "o3")]
        + [("M", "B", o, 1, 0.2) for o in ("o1", "o2")]  # B does not assess o3
        + [("M", "B", "o3", 3, np.nan)]
    )
    shared = shared_rows(rows, ["A", "B"])
    assert set(shared["Observation_id"]) == {"o1", "o2"}
    assert sorted(shared["Method"].value_counts().to_dict().items()) == [("A", 2), ("B", 2)]


def test_a_method_with_a_nonfinite_error_leaves_the_material():
    rows = _rows(
        [("M", "A", o, 1, 0.1) for o in ("o1", "o2", "o3")]
        + [("M", "C", "o1", 1, 0.3), ("M", "C", "o2", 1, np.inf), ("M", "C", "o3", 1, 0.3)]
    )
    shared = shared_rows(rows, ["A", "C"])
    assert set(shared["Method"]) == {"A"} and len(shared) == 3  # A keeps all its tests


def test_materials_are_independent():
    rows = _rows([("M", "A", "o1", 1, 0.1), ("N", "B", "p1", 1, 0.2), ("N", "A", "p2", 1, 0.1)])
    shared = shared_rows(rows, ["A", "B"])
    # M: only A is present, all its tests; N: A and B share nothing
    assert set(map(tuple, shared[["Material", "Observation_id"]].values)) == {("M", "o1")}

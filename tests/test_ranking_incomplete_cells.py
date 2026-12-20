"""A method with a non-finite load error on an assessed test is not scored on that material.

Dropping only that test would compare the method with the others on an easier subset
(scientific review, decision d125).
"""

import numpy as np
import pandas as pd

from multifat.report.ranking import compute_cell_stats


def test_incomplete_cell_is_left_out():
    rows = []
    for method in ("A", "B"):
        for i in range(6):
            e = 0.1 if i < 4 else 0.5  # the two hard tests carry the large errors
            if method == "B" and i >= 4:
                e = np.inf  # B cannot evaluate the hard tests
            rows.append(dict(Method=method, Material="M", Error_load=e, Flag=1))
    cells = compute_cell_stats(pd.DataFrame(rows), min_tests=3)
    assert set(cells["Method"]) == {"A"}
    assert int(cells["n"].iloc[0]) == 6


def _cell(method, errors, predictions, material="M"):
    return [
        dict(Method=method, Material=material, Error_load=e, Flag=1, Nf_exp=1e5, Nf_expected=n,
             Loading_type="Tensile")
        for e, n in zip(errors, predictions)
    ]  # fmt: skip


def test_life_diagnostics_survive_an_excluded_cell():
    """#183 follow-up: 4 failures, one +inf prediction without a load error, two within x3.

    The load ranking leaves the cell out (d125), but the life report keeps all four tests:
    1 infinite prediction and f3 = 2/4, not 0 and 2/3.
    """
    from multifat.report.ranking import compute_life_stats, evaluate_ranking

    excluded = _cell("FIN", [0.1, 0.2, 0.9, np.nan], [1.5e5, 0.6e5, 9e5, np.inf])
    complete = _cell("FS", [0.1, 0.1, 0.2, 0.3], [1.2e5, 0.8e5, 2e5, 5e5])
    df = pd.DataFrame(excluded + complete)
    life = compute_life_stats(df).set_index("Method")
    assert life.loc["FIN", "n_life"] == 4 and life.loc["FIN", "n_inf_pred"] == 1
    assert life.loc["FIN", "n_within3"] == 2 and life.loc["FIN", "f3"] == 0.5
    cells = compute_cell_stats(df, min_tests=3)
    assert set(cells["Method"]) == {"FS"}  # the load rule is unchanged
    a = cells.set_index("Method").loc["FS"]
    assert (a["n_load"], a["n_life"]) == (4, 4) and a["f3"] == 0.75
    res = evaluate_ranking(df, min_tests=3, min_coverage=1, n_boot=10)
    flags = res.life_stats.set_index("Method")["in_load_ranking"]
    assert flags["FS"] and not flags["FIN"]
    lt = res.loading_type_stats.set_index("Method")
    assert (
        lt.loc["FIN", "n_life"] == 4
        and lt.loc["FIN", "n_inf_pred"] == 1
        and lt.loc["FIN", "f3"] == 0.5
    )
    assert lt.loc["FIN", "n_load"] == 3  # three finite load errors in that group

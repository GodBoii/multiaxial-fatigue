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

"""Calibration of plane constants by the procedures of the original papers (issue #14, d140).

Findley (1959), doi:10.1115/1.4008327: fully reversed torsion and bending at the same life give
``f = t_-1 sqrt(1 + k^2)`` (Eq. 19) and ``f = f_-1 (k + sqrt(1 + k^2)) / 2`` (Eq. 24); equating
them (Eq. 30) gives, with ``r = f_-1 / t_-1``::

    k = (2 - r) / (2 sqrt(r - 1)),        1 < r < 2

Li, Wang, Li & Qiu (2021), doi:10.1016/j.euromechsol.2021.104353, Section 2.4, Eqs. (31)-(32):
the torsional constants are fitted on the fully reversed torsion tests, then::

    P_F(L) = sum_i [ tau_f'^2/G (2 N_i)^(2 b0) + tau_f' gamma_f' (2 N_i)^(b0 + c0)
                     - (dsigma_i deps_i / 8) ((1 + nu) + L (1 - nu) / 2) ]^2

over the fully reversed uniaxial failures, and L is the value of 0, 0.01, ..., 10 that minimises
P_F.

Repository choices:
  - Findley: r is the ratio of the workbook R = -1 fitted reference strengths Sigm1 / Taum1
    (maintainer decision d140), which must refer to the same number of cycles; outside
    1 < r < 2, or with reference strengths at different cycles, the procedure is unavailable
    and no constant is returned (never a fall-back to the scatter fit). Because Sigm1 and Taum1
    on fatigue-life workbooks are typically fitted from R = -1 axial and torsion S-N curves at
    a reference life, they are labelled as fitted reference strengths rather than test-free
    constants, and their Summary provenance is retained in the calibration record;
  - Li: the workbooks give elastic strains only, so the plastic term tau_f' gamma_f'
    (2 N)^(b0 + c0) cannot be fitted and is omitted; tau_f' and b0 are the Basquin fit of the
    R = -1 torsion failures (2 N convention), G = E / (2 (1 + nu)); the left-hand side of each
    uniaxial test is the LI damage parameter on its critical plane (Eq. 31 for R = -1 tension),
    linear in L because the critical plane does not depend on L.
"""

from __future__ import annotations

import math
from typing import Sequence

import numpy as np

L_GRID = np.round(np.arange(0.0, 10.0 + 1e-9, 0.01), 2)  # Li et al. (2021), Section 2.4 step (3)


class AuthorCalibrationUnavailable(ValueError):
    """The data cannot support the original paper's calibration procedure."""


def findley_k_from_limits(f_m1: float, t_m1: float) -> float:
    """Eq. (30) of Findley (1959) solved for k from the R = -1 bending and torsion strengths."""
    r = float(f_m1) / float(t_m1)
    if not (1.0 < r < 2.0):
        raise AuthorCalibrationUnavailable(
            f"Findley Eq. (30) needs 1 < f_-1/t_-1 < 2; the R = -1 limits give {r:.4g}"
        )
    return (2.0 - r) / (2.0 * math.sqrt(r - 1.0))


def findley_author(limit_sources: dict, f_m1: float | None, t_m1: float | None) -> dict:
    """k_FI from the workbook R = -1 fitted reference strengths, with the record of the procedure."""
    if f_m1 is None or t_m1 is None:
        raise AuthorCalibrationUnavailable(
            "Findley Eq. (30) needs both R = -1 fitted reference strengths"
        )
    cycles = {
        key: {s.get("reference_cycles") for s in (limit_sources or {}).get(key, [])}
        for key in ("Sigm1", "Taum1")
    }
    if cycles["Sigm1"] and cycles["Taum1"] and cycles["Sigm1"] != cycles["Taum1"]:
        raise AuthorCalibrationUnavailable(
            "Findley Eq. (30) needs the two R = -1 fitted reference strengths at the same life; "
            f"the workbook gives {sorted(cycles['Sigm1'], key=str)} and "
            f"{sorted(cycles['Taum1'], key=str)} cycles"
        )
    k = findley_k_from_limits(f_m1, t_m1)
    return {
        "k_FI": k,
        "procedure": "Findley (1959) Eq. (30): k from fitted reference strengths f_-1/t_-1 at the same life",
        "input_role": "fitted_reference_strengths",
        "inputs": {
            "Sigm1": float(f_m1),
            "Taum1": float(t_m1),
            "ratio": float(f_m1) / float(t_m1),
            "reference_cycles": {
                key: sorted(c for c in vals if c is not None) for key, vals in cycles.items()
            },
        },
        "limit_sources": {
            key: list((limit_sources or {}).get(key, [])) for key in ("Sigm1", "Taum1")
        },
    }


def li_objective(
    L: np.ndarray,
    lhs0: Sequence[float],
    lhs1: Sequence[float],
    Nf: Sequence[float],
    tau_f: float,
    b0: float,
    G: float,
) -> np.ndarray:
    """P_F of Eq. (32) for each L; lhs0, lhs1 are the uniaxial left-hand sides at L = 0 and 1."""
    lhs0, lhs1 = np.asarray(lhs0, float), np.asarray(lhs1, float)
    rhs = tau_f**2 / G * (2.0 * np.asarray(Nf, float)) ** (2.0 * b0)
    L = np.atleast_1d(np.asarray(L, float))
    lhs = lhs0[None, :] + L[:, None] * (lhs1 - lhs0)[None, :]
    return np.sum((rhs[None, :] - lhs) ** 2, axis=1)


def li_author(
    lhs0: Sequence[float],
    lhs1: Sequence[float],
    Nf: Sequence[float],
    tau_f: float,
    b0: float,
    E: float,
    nu: float,
) -> dict:
    """L of Li et al. (2021), Eqs. (31)-(32), on the grid 0..10 step 0.01, with its record."""
    if len(Nf) < 2:
        raise AuthorCalibrationUnavailable("Li Eq. (32) needs fully reversed uniaxial failures")
    G = float(E) / (2.0 * (1.0 + float(nu)))
    p_f = li_objective(L_GRID, lhs0, lhs1, Nf, tau_f, b0, G)
    i = int(np.argmin(p_f))
    return {
        "L_LI": float(L_GRID[i]),
        "procedure": "Li et al. (2021) Eqs. (31)-(32): L on 0..10 step 0.01, elastic torsion curve",
        "at_bound": bool(i in (0, len(L_GRID) - 1)),
        "P_F_min": float(p_f[i]),
        "inputs": {"tau_f": float(tau_f), "b0": float(b0), "G": G, "n_uniaxial": len(Nf)},
    }

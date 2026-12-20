"""Sines (1959) criterion, in the form restated and applied by Papadopoulos et al. (1997),
Eqs. (62)-(64), p. 9:

    sqrt(J2,a) + kappa sigma_H,m <= t_-1,   kappa = sqrt(3) f_-1 / sigma_f                  (64)

Here sigma_f denotes the ultimate tensile strength (Su). The paper evaluates Eq. (64) in its
Table 1. This form follows from Sines' own calibration, Eq. (63),
kappa = 3 t_-1/f_0 - sqrt(3), together with the Goodman estimate
f_0 = f_-1/(1 + f_-1/sigma_f), but only when t_-1 = f_-1/sqrt(3) (the torsion-to-bending
ratio implied by Sines' criterion). The repository implementation adheres to the printed
Eq. (64), hence kappa is independent of t_-1. The fatigue index returned is LHS / t_-1.

Repository choices:
  - the printed Eq. (64) coefficient, so reversed tension at f_-1 gives f_-1 / (sqrt(3) t_-1);
  - sqrt(J2,a) is the hypersphere radius (MCC), the default ``np_j2_rule = "mcc"``; the minimum
    circumscribed ellipsoid sqrt(a^2 + b^2) of Papuga, Cízová & Karolczuk (2021), Eq. (57), is
    available as ``np_j2_rule = "mce"`` (option ``--j2-amplitude mce``);
  - the fatigue-limit index is used as the damage parameter of the shared master curve
    DP = A N^b for finite-life comparisons.

User guide: docs/method-guides/SINES.md.
"""

from __future__ import annotations

from typing import Mapping

import numpy as np

from ..base import CaseResult
from .stress_invariants import (
    harmonic_parts,
    hydrostatic_amplitude_mean,
    sqrt_j2_amplitude,
)


def sines_kappa(f_m1: float, sigma_f: float) -> float:
    """kappa of Eq. (64)."""
    return np.sqrt(3.0) * f_m1 / sigma_f


def sines_index(S_mean, S_sin, S_cos, t_m1: float, kappa: float, rule: str = "mcc") -> float:
    _, sigma_H_m = hydrostatic_amplitude_mean(S_mean, S_sin, S_cos)
    return (sqrt_j2_amplitude(S_sin, S_cos, rule) + kappa * sigma_H_m) / t_m1


class Sines:
    name = "SINES"
    np_j2_rule = "mcc"  # sqrt(J2,a) rule; see multifat.eval.j2_amplitude_option

    @property
    def path_support(self) -> str:
        # MCE is defined only for single-harmonic ellipses (decision Q3).
        return "polygon" if self.np_j2_rule == "mcc" else "harmonic"

    def required_params(self) -> set[str]:
        return {"Sigm1", "Taum1", "Su"}

    def evaluate_case(
        self,
        *,
        S0,
        E0,
        S1,
        E1,
        params: Mapping[str, float],
        R_list=None,
        harmonics=None,
        path=None,
    ) -> CaseResult:
        f_m1, t_m1, su = (float(params[k]) for k in ("Sigm1", "Taum1", "Su"))
        if path is not None:
            from .polygon_invariants import (
                polygon_hydrostatic_extrema,
                polygon_sqrt_j2_amplitude,
            )

            S_path = np.asarray(path["S"], dtype=float)
            _, sigma_H_m, _ = polygon_hydrostatic_extrema(S_path)
            j2_a = polygon_sqrt_j2_amplitude(S_path, self.np_j2_rule)
            return CaseResult(values={"": float((j2_a + sines_kappa(f_m1, su) * sigma_H_m) / t_m1)})
        S_mean, S_sin, S_cos = harmonic_parts(S0, S1, harmonics)
        return CaseResult(
            values={
                "": sines_index(S_mean, S_sin, S_cos, t_m1, sines_kappa(f_m1, su), self.np_j2_rule)
            }
        )

"""Crossland (1956) fatigue criterion in the form restated by Papadopoulos et al. (1997),
Eqs. (65)-(66) on p. 9:

    sqrt(J2,a) + kappa * sigma_H,max <= lambda,   kappa = 3 t_-1/f_-1 - sqrt(3),   lambda = t_-1

where sigma_H,max = sigma_H,a + sigma_H,m (Eq. 45). The returned fatigue index is LHS / lambda
(equal to 1 on the fatigue limit; Papadopoulos' error index is I = 100 (index - 1), Eq. 85).

Repository choices:
  - sqrt(J2,a) is the exact enclosing radius of the single-harmonic deviatoric ellipse (MCC, the
    hypersphere of Papadopoulos et al. 1997), the default ``np_j2_rule = "mcc"``. The minimum
    circumscribed ellipsoid sqrt(a^2 + b^2) of Papuga, Cízová & Karolczuk (2021), Eq. (57), is
    available as ``np_j2_rule = "mce"`` (option ``--j2-amplitude mce``); it makes the criterion
    independent of the phase shift in tension-torsion (their Eq. 81). The calibration on fully
    reversed tension and torsion is the same for both rules (proportional paths, b = 0);
  - the fatigue-limit index is used as the damage parameter of the shared master curve
    DP = A N^b for finite-life comparisons (not part of Crossland's criterion);
  - t_-1/f_-1 < 1/sqrt(3) raises MaterialScopeError (decision d125): kappa < 0 would make a
    tensile hydrostatic stress lower the damage.

User guide: docs/method-guides/CROSSLAND.md.
"""

from __future__ import annotations

from typing import Mapping

import numpy as np

from ..base import CaseResult
from .stress_invariants import (
    harmonic_parts,
    hydrostatic_amplitude_mean,
    sqrt_j2_amplitude,
    require_positive_hydrostatic_weight,
)


def crossland_index(S_mean, S_sin, S_cos, f_m1: float, t_m1: float, rule: str = "mcc") -> float:
    kappa = 3.0 * t_m1 / f_m1 - np.sqrt(3.0)
    sigma_H_a, sigma_H_m = hydrostatic_amplitude_mean(S_mean, S_sin, S_cos)
    return (sqrt_j2_amplitude(S_sin, S_cos, rule) + kappa * (sigma_H_a + sigma_H_m)) / t_m1


class Crossland:
    name = "CROSSLAND"
    np_j2_rule = "mcc"  # sqrt(J2,a) rule; see multifat.eval.j2_amplitude_option

    @property
    def path_support(self) -> str:
        # MCE is defined only for single-harmonic ellipses (decision Q3).
        return "polygon" if self.np_j2_rule == "mcc" else "harmonic"

    def required_params(self) -> set[str]:
        return {"Sigm1", "Taum1"}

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
        f_m1, t_m1 = float(params["Sigm1"]), float(params["Taum1"])
        require_positive_hydrostatic_weight(self.name, f_m1, t_m1)
        if path is not None:
            from .polygon_invariants import (
                polygon_hydrostatic_extrema,
                polygon_sqrt_j2_amplitude,
            )

            S_path = np.asarray(path["S"], dtype=float)
            kappa = 3.0 * t_m1 / f_m1 - np.sqrt(3.0)
            _, _, sigma_H_max = polygon_hydrostatic_extrema(S_path)
            j2_a = polygon_sqrt_j2_amplitude(S_path, self.np_j2_rule)
            return CaseResult(values={"": float((j2_a + kappa * sigma_H_max) / t_m1)})
        S_mean, S_sin, S_cos = harmonic_parts(S0, S1, harmonics)
        return CaseResult(
            values={
                "": crossland_index(
                    S_mean,
                    S_sin,
                    S_cos,
                    f_m1,
                    t_m1,
                    self.np_j2_rule,
                )
            }
        )

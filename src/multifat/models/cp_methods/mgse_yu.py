"""MGSE_YU: Yu, Zhu, Liu & Liu (2017) modified generalized strain energy critical-plane parameter.

Z.-Y. Yu, S.-P. Zhu, Q. Liu, Y. Liu, Materials 10 (2017) 923, doi:10.3390/ma10080923, Eq. (11),
p. 4, on a critical plane "close to the maximum shear strain plane"::

    MGSE = tau_max dgamma/2 + sigma_n,max deps/2
         = tau_f'^2/G (2 N_f)^(2 b0) + tau_f' gamma_f' (2 N_f)^(b0 + c0)

dgamma and deps are the shear and normal strain ranges on the plane, tau_max and sigma_n,max the
maximum shear and normal stresses on it (in fully reversed torsion tau_max = dtau/2, Eq. 9).

Repository choices:
  - candidate plane normal = local z; normal stress/strain zz, shear (xz, yz);
  - critical plane (d132): the plane of maximum shear strain amplitude, the plane the paper
    names ("close to the maximum shear strain plane", p. 4), ties resolved towards the larger MGSE;
    ``MGSE_YU_ext`` keeps the maximum MGSE over all planes (the rule before d132, which made
    MGSE_YU equal to GSE of Ince & Glinka 2014);
  - sigma_n,max is clipped at zero (a compressive peak adds no damage); the paper does not say;
  - elastic workbook strains; life from the shared master curve DP = A N^b instead of the
    torsional strain-life relation of Eq. (11).
"""

from __future__ import annotations

from typing import Mapping
import numpy as np
from multifat.models.utils.tensors import as33 as _as33
from multifat.models.utils.batch import check_planes, tau_max_planes as _tau_max_planes

from ..base import CPPlaneResult


class MGSE_Yu:
    name = "MGSE_YU"
    dp_degree = 2  # DP quadratic in the stress amplitude (elastic energy) (d136)

    def required_params(self) -> set[str]:
        # No extra material constants required.
        return set()

    def evaluate_on_plane(
        self, *, S0r, E0r, S1r, E1r, params: Mapping[str, float]
    ) -> CPPlaneResult:
        S0r = _as33("S0r", S0r)
        S1r = _as33("S1r", S1r)
        E0r = _as33("E0r", E0r)
        E1r = _as33("E1r", E1r)

        # Normal stress max (tensile only)
        sigma_z0 = max(float(S0r[2, 2]), 0.0)
        sigma_z1 = max(float(S1r[2, 2]), 0.0)
        sigma_n_max = max(sigma_z0, sigma_z1)

        # Shear stress magnitude at max/min load step
        tau_0 = float(np.hypot(S0r[0, 2], S0r[1, 2]))
        tau_1 = float(np.hypot(S1r[0, 2], S1r[1, 2]))
        tau_max = float(params.get("_tau_max", max(tau_0, tau_1)))

        # Normal strain range on plane
        d_eps = abs(float(E0r[2, 2] - E1r[2, 2]))

        # Shear strain range on plane
        d_gam_xz = float(E0r[0, 2] - E1r[0, 2])
        d_gam_yz = float(E0r[1, 2] - E1r[1, 2])
        d_gam = 2.0 * float(np.hypot(d_gam_xz, d_gam_yz))

        damage = float(tau_max * (0.5 * d_gam) + sigma_n_max * (0.5 * d_eps))
        # Critical plane: maximum shear strain amplitude (Yu et al. 2017, p. 4; d132)
        metric = 0.5 * d_gam
        return CPPlaneResult(damage=damage, metric=metric)

    def evaluate_on_planes(
        self, *, S0r, E0r, S1r, E1r, params: Mapping[str, float], tau_max=None, strain_ranges=None
    ):
        """All planes at once; bit-identical to ``evaluate_on_plane`` per plane."""
        check_planes(S0r, E0r, S1r, E1r)
        sigma_n_max = np.maximum(np.maximum(S0r[:, 2, 2], 0.0), np.maximum(S1r[:, 2, 2], 0.0))
        tau_max_plane = _tau_max_planes(S0r, S1r, params, tau_max)
        d_eps = np.abs(E0r[:, 2, 2] - E1r[:, 2, 2])
        d_gam = 2.0 * np.hypot(E0r[:, 0, 2] - E1r[:, 0, 2], E0r[:, 1, 2] - E1r[:, 1, 2])
        damage = tau_max_plane * (0.5 * d_gam) + sigma_n_max * (0.5 * d_eps)
        return damage, 0.5 * d_gam

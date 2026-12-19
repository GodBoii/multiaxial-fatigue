# fatigue_cp/models/cp_adapter.py
from __future__ import annotations

from typing import Mapping

import numpy as np

from multifat.eval.evaluator import best_cp_for_case
from multifat.imp.paths import POLYGON_SCOPE
from multifat.models.base import CaseResult, CriticalPlaneMethod
from multifat.models.errors import LoadingScopeError


class CPModelAdapter:
    """
    Wraps a CriticalPlaneMethod (plane-level plugin) into a FatigueModel (case-level model).
    Produces two variants:
      ""     -> by_metric (legacy NAME)
      "_ext" -> ext       (legacy NAME_ext)
    """

    def __init__(self, method: CriticalPlaneMethod):
        self._m = method
        self.name = method.name
        self.optional_params = getattr(method, "optional_params", {})
        if hasattr(method, "comparison_capabilities"):
            self.comparison_capabilities = method.comparison_capabilities
        # Native life law of the plane method, if any (see multifat.cli.run.write_variant).
        for attr in (
            "native_life",
            "life_fit",
            "expected_dp_at_life",
            "design_loading",
            "fitted_constants",
            "input_classes",
            "dp_degree",
            "path_support",
        ):
            if hasattr(method, attr):
                setattr(self, attr, getattr(method, attr))

    def required_params(self) -> set[str]:
        return self._m.required_params()

    def _evaluate_path(self, path, params, R_list) -> CaseResult:
        """Closed polygonal path (d151): only methods declaring a polygon reduction."""
        if getattr(self._m, "path_support", "harmonic") != "polygon":
            raise LoadingScopeError(f"{self.name}: {POLYGON_SCOPE}")
        if getattr(self._m, "scope_probe", None) is not None:
            raise LoadingScopeError(f"{self.name}: plane scope check undefined on a polygonal path")
        zero = np.zeros((3, 3))
        best = best_cp_for_case(
            S0=zero,
            E0=zero,
            S1=zero,
            E1=zero,
            R_list=R_list,
            method=self._m,
            params=params,
            S_path=np.asarray(path["S"], dtype=float),
            E_path=np.asarray(path["E"], dtype=float),
        )
        if not getattr(self._m, "ext_variant", True):
            return CaseResult(values={"": float(best.by_metric)})
        return CaseResult(values={"": float(best.by_metric), "_ext": float(best.ext)})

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
        if R_list is None:
            raise ValueError(f"{self.name}: R_list is required for CP models")
        if path is not None:
            return self._evaluate_path(path, params, R_list)

        S_sin = S_cos = E_sin = E_cos = None
        if harmonics is not None:
            S_sin = harmonics.get("S_sin")
            S_cos = harmonics.get("S_cos")
            E_sin = harmonics.get("E_sin")
            E_cos = harmonics.get("E_cos")

        best = best_cp_for_case(
            S0=S0,
            E0=E0,
            S1=S1,
            E1=E1,
            R_list=R_list,
            method=self._m,
            params=params,
            S_sin=S_sin,
            S_cos=S_cos,
            E_sin=E_sin,
            E_cos=E_cos,
        )
        # Optional scope check on the critical plane (e.g. MDC: fully reversed normal stress only).
        # ``scope_probe`` is a plane method with the same selection metric whose damage is the
        # scope quantity; ``check_scope`` raises LoadingScopeError on its value at the critical plane.
        probe = getattr(self._m, "scope_probe", None)
        if probe is not None:
            on_plane = best_cp_for_case(
                S0=S0,
                E0=E0,
                S1=S1,
                E1=E1,
                R_list=R_list,
                method=probe,
                params=params,
                S_sin=S_sin,
                S_cos=S_cos,
                E_sin=E_sin,
                E_cos=E_cos,
            )
            self._m.check_scope(float(on_plane.by_metric), S0=S0, S1=S1, harmonics=harmonics)
        if not getattr(self._m, "ext_variant", True):
            return CaseResult(values={"": float(best.by_metric)})
        return CaseResult(
            values={
                "": float(best.by_metric),
                "_ext": float(best.ext),
            }
        )

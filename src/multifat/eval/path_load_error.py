"""Path-grouped S-N interpolation for native-life load-equivalent error (issue #37).

For a native-life model whose cycle-by-cycle integration makes per-test bisection expensive
(e.g. TVEIT2025), tests sharing the same normalised stress-history ray::

    sigma_i(t) = r_i * sigma_rep(t),    r_i = L_i / L_rep > 0

lie on a single model S-N curve N_native(s * sigma_rep). Building one adaptive S-N curve per
distinct loading path and reading s* for every test on that path cuts evaluations from ~40 per
test to ~15-25 per path while matching ``native_life_load_error`` within ~0.1-0.2 % in load.

Repository choices:
  - loading paths are grouped purely by normalised stress (and elastic strain) harmonic tensors
    (``S_mean``, ``S_sin``, ``S_cos``), never by text labels;
  - interpolation is linear in ln N vs ln s on smooth finite segments; where the curve exhibits
    a sharp step or an endurance-limit jump from infinite to finite life, the transition interval
    is bisected to ``load_tol`` and s* is taken from the tight bracket rather than a straight
    line across the step;
  - singleton paths (one test only) delegate directly to ``native_life_load_error``;
  - the solver is general and applies to any native-life model (MDC, MMCCM, MOREL,
    LIUMAHADEVAN, TVEIT2025).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Sequence

import numpy as np

from multifat.eval.endurance import scaled_case
from multifat.eval.load_error import LOG_S_MAX, native_life_load_error
from multifat.models.errors import LoadingScopeError

DEFAULT_PATH_TOL = 1e-3
DEFAULT_LOAD_TOL = 1e-3
DEFAULT_N_GRID = 8
DEFAULT_MAX_LOG_LIFE_GAP = 0.6
DEFAULT_MAX_DX = 0.04


@dataclass(frozen=True)
class PathGroup:
    """Tests lying on the same normalised stress/strain loading ray."""

    indices: tuple[int, ...]
    representative_index: int
    representative_scale: float
    relative_scales: tuple[float, ...]


@dataclass(frozen=True)
class PathSNCurve:
    """Evaluated model S-N curve along one normalised loading path."""

    log_scales: tuple[float, ...]
    lives: tuple[float, ...]
    fatigue_limit_scale: float
    n_evaluations: int


def _case_direction(case: dict[str, Any]) -> tuple[float, np.ndarray, np.ndarray | None]:
    """Return (scale L, unit stress vector, scaled strain vector or None)."""
    harm = case.get("H") or {}
    s_mean = np.asarray(harm.get("S_mean", np.zeros((3, 3))), dtype=float).ravel()
    s_sin = np.asarray(harm.get("S_sin", np.zeros((3, 3))), dtype=float).ravel()
    s_cos = np.asarray(harm.get("S_cos", np.zeros((3, 3))), dtype=float).ravel()
    s_vec = np.concatenate([s_mean, s_sin, s_cos])
    scale = float(np.linalg.norm(s_vec))
    if not (math.isfinite(scale) and scale > 0.0):
        return float("nan"), s_vec, None
    u_stress = s_vec / scale

    e_keys = ("E_mean", "E_sin", "E_cos")
    if all(k in harm and harm[k] is not None for k in e_keys):
        e_vec = np.concatenate([np.asarray(harm[k], dtype=float).ravel() for k in e_keys])
        if np.all(np.isfinite(e_vec)):
            return scale, u_stress, e_vec / scale
    return scale, u_stress, None


def group_cases_by_path(
    cases: Sequence[dict[str, Any]],
    *,
    path_tol: float = DEFAULT_PATH_TOL,
) -> list[PathGroup]:
    """Group load cases by normalised stress/strain tensors (never by text labels)."""
    raw_groups: list[list[tuple[int, float, np.ndarray, np.ndarray | None]]] = []

    for idx, case in enumerate(cases):
        scale, u_stress, u_strain = _case_direction(case)
        if not (math.isfinite(scale) and scale > 0.0):
            raw_groups.append([(idx, float("nan"), u_stress, u_strain)])
            continue

        matched = False
        for grp in raw_groups:
            _, ref_scale, ref_stress, ref_strain = grp[0]
            if not math.isfinite(ref_scale):
                continue
            if float(np.linalg.norm(u_stress - ref_stress)) > path_tol:
                continue
            if (u_strain is None) != (ref_strain is None):
                continue
            if u_strain is not None and ref_strain is not None:
                e_ref_norm = max(
                    float(np.linalg.norm(u_strain)),
                    float(np.linalg.norm(ref_strain)),
                    1e-12,
                )
                if float(np.linalg.norm(u_strain - ref_strain)) > path_tol * e_ref_norm:
                    continue
            grp.append((idx, scale, u_stress, u_strain))
            matched = True
            break

        if not matched:
            raw_groups.append([(idx, scale, u_stress, u_strain)])

    groups: list[PathGroup] = []
    for grp in raw_groups:
        if len(grp) == 1:
            idx, scale, _, _ = grp[0]
            groups.append(
                PathGroup(
                    indices=(idx,),
                    representative_index=idx,
                    representative_scale=scale,
                    relative_scales=(1.0 if math.isfinite(scale) else float("nan"),),
                )
            )
            continue

        # Pick median-load member as representative for good numerical conditioning
        ordered_by_scale = sorted(grp, key=lambda item: item[1])
        rep_idx, rep_scale, _, _ = ordered_by_scale[len(ordered_by_scale) // 2]
        indices = tuple(item[0] for item in grp)
        rel_scales = tuple(item[1] / rep_scale for item in grp)
        groups.append(
            PathGroup(
                indices=indices,
                representative_index=rep_idx,
                representative_scale=rep_scale,
                relative_scales=rel_scales,
            )
        )
    return groups


def _eval_native_life(
    model: Any,
    params: dict[str, Any],
    case: dict[str, Any],
    scale: float,
    R_list: Any,
    fit: Any,
    variant: str,
) -> float:
    """Evaluate native life at ``scale * case``; returns >0, +inf, or NaN if undefined."""
    try:
        scaled = scaled_case(case, scale)
        result = model.evaluate_case(
            S0=scaled["S0"],
            E0=scaled["E0"],
            S1=scaled["S1"],
            E1=scaled["E1"],
            params=params,
            R_list=R_list,
            harmonics=scaled["H"],
        )
        aux = {"dp": float(result.values.get(variant, np.nan)), **result.aux}
        nf = float(np.asarray(model.native_life(aux, params, fit), dtype=float))
    except LoadingScopeError:
        return float("nan")
    if math.isnan(nf) or nf <= 0.0:
        return float("nan")
    return nf


def build_path_sn_curve(
    model: Any,
    params: dict[str, Any],
    case: dict[str, Any],
    R_list: Any,
    fit: Any,
    target_lives: Sequence[float],
    relative_scales: Sequence[float],
    *,
    variant: str = "",
    load_tol: float = DEFAULT_LOAD_TOL,
    n_grid: int = DEFAULT_N_GRID,
    max_log_life_gap: float = DEFAULT_MAX_LOG_LIFE_GAP,
) -> PathSNCurve:
    """Build an adaptive S-N curve along one path covering ``target_lives``."""
    valid_targets = [float(n) for n in target_lives if math.isfinite(n) and n > 0.0]
    valid_scales = [float(r) for r in relative_scales if math.isfinite(r) and r > 0.0]
    if not valid_targets or not valid_scales:
        return PathSNCurve((), (), float("nan"), 0)

    n_min, n_max = min(valid_targets), max(valid_targets)
    points: dict[float, float] = {}
    eval_count = 0

    def sample(x: float) -> float:
        nonlocal eval_count
        key = round(x, 12)
        if key in points:
            return points[key]
        eval_count += 1
        nf = _eval_native_life(model, params, case, math.exp(x), R_list, fit, variant)
        points[key] = nf
        return nf

    # Step A: bracket the target life range [n_min, n_max]
    x_lo = math.log(min(valid_scales))
    x_hi = math.log(max(valid_scales))
    if abs(x_hi - x_lo) < 1e-6:
        x_lo -= 0.1
        x_hi += 0.1

    nf_lo = sample(x_lo)
    step = 0.25
    for _ in range(30):
        if math.isnan(nf_lo) or nf_lo >= n_max:
            break
        x_next = x_lo - step
        if x_next < -LOG_S_MAX:
            break
        x_lo = x_next
        nf_lo = sample(x_lo)
        step = min(step * 1.5, 0.5)

    nf_hi = sample(x_hi)
    step = 0.25
    for _ in range(30):
        if math.isnan(nf_hi) or (math.isfinite(nf_hi) and nf_hi <= n_min):
            break
        x_next = x_hi + step
        if x_next > LOG_S_MAX:
            break
        x_hi = x_next
        nf_hi = sample(x_hi)
        step = min(step * 1.5, 0.5)

    # If the upper bracket landed in NaN (scope edge), pull back to find the highest valid load
    if math.isnan(nf_hi):
        valid_xs = [x for x, n in points.items() if not math.isnan(n)]
        if valid_xs:
            lo_ok, hi_bad = max(valid_xs), x_hi
            for _ in range(16):
                if hi_bad - lo_ok <= load_tol:
                    break
                mid = 0.5 * (lo_ok + hi_bad)
                nf_mid = sample(mid)
                if math.isnan(nf_mid):
                    hi_bad = mid
                else:
                    lo_ok = mid
                    if math.isfinite(nf_mid) and nf_mid <= n_min:
                        break

    # Step B: locate and refine the endurance-limit transition (inf -> finite)
    def sorted_valid() -> list[tuple[float, float]]:
        return sorted((x, n) for x, n in points.items() if not math.isnan(n))

    for _ in range(24):
        sv = sorted_valid()
        inf_fin_pair = None
        for (xa, na), (xb, nb) in zip(sv, sv[1:]):
            if math.isinf(na) and math.isfinite(nb):
                inf_fin_pair = (xa, xb)
                break
        if inf_fin_pair is None or (inf_fin_pair[1] - inf_fin_pair[0]) <= load_tol:
            break
        sample(0.5 * (inf_fin_pair[0] + inf_fin_pair[1]))

    # Step C: coarse grid across the finite-life region covering [n_min, n_max]
    sv = sorted_valid()
    finite_pts = [(x, n) for x, n in sv if math.isfinite(n)]
    if len(finite_pts) >= 2 and n_grid >= 2:
        x_fin_lo = finite_pts[0][0]
        x_fin_hi = finite_pts[-1][0]
        # Narrow to the sub-range that brackets [n_min, n_max]
        above_max = [x for x, n in finite_pts if n >= n_max]
        below_min = [x for x, n in finite_pts if n <= n_min]
        if above_max:
            x_fin_lo = max(above_max)
        if below_min:
            x_fin_hi = min(below_min)
        if x_fin_hi > x_fin_lo + load_tol:
            for x in np.linspace(x_fin_lo, x_fin_hi, n_grid + 2)[1:-1]:
                sample(float(x))

    # Step D: adaptive refinement on intervals containing target lives
    for _ in range(40):
        sv = sorted_valid()
        to_bisect: list[float] = []
        for (xa, na), (xb, nb) in zip(sv, sv[1:]):
            dx = xb - xa
            if dx <= load_tol:
                continue
            has_target = any(na >= t >= nb for t in valid_targets)
            if not has_target:
                continue
            if math.isinf(na) and math.isfinite(nb):
                to_bisect.append(0.5 * (xa + xb))
            elif math.isfinite(na) and math.isfinite(nb):
                d_log_n = abs(math.log(na) - math.log(nb))
                if d_log_n > max_log_life_gap or dx > DEFAULT_MAX_DX:
                    to_bisect.append(0.5 * (xa + xb))
        if not to_bisect:
            break
        for xm in to_bisect:
            sample(xm)

    sv_all = sorted(points.items())
    log_scales = tuple(x for x, _ in sv_all)
    lives = tuple(n for _, n in sv_all)

    # Fatigue limit scale: lowest finite load adjacent to an infinite point
    sv_valid = sorted_valid()
    fatigue_limit_scale = float("nan")
    for (_, na), (xb, nb) in zip(sv_valid, sv_valid[1:]):
        if math.isinf(na) and math.isfinite(nb):
            fatigue_limit_scale = math.exp(xb)
            break

    return PathSNCurve(
        log_scales=log_scales,
        lives=lives,
        fatigue_limit_scale=fatigue_limit_scale,
        n_evaluations=eval_count,
    )


def interpolate_path_load_error(
    curve: PathSNCurve,
    Nf: float,
    relative_scale: float,
    *,
    load_tol: float = DEFAULT_LOAD_TOL,
) -> float:
    """Read e_L = ln(1 / s*) for one test from its path S-N curve.

    Uses linear interpolation in ln N vs ln s on smooth finite segments and takes the bracket
    midpoint on sharp steps or endurance-limit transitions (never extrapolating or drawing a
    straight line across an infinite-to-finite step).
    """
    if not (
        math.isfinite(Nf) and Nf > 0.0 and math.isfinite(relative_scale) and relative_scale > 0
    ):
        return float("nan")

    pts = list(zip(curve.log_scales, curve.lives))
    for (xa, na), (xb, nb) in zip(pts, pts[1:]):
        if math.isnan(na) or math.isnan(nb):
            continue
        if not (na >= Nf >= nb):
            continue

        if na == Nf:
            x_star = xa
        elif nb == Nf:
            x_star = xb
        elif math.isinf(na) and math.isfinite(nb):
            # Step across the endurance limit: use the tight bracket, never linear interpolation
            if xb - xa > 4.0 * load_tol:
                return float("nan")
            x_star = 0.5 * (xa + xb)
        elif math.isfinite(na) and math.isfinite(nb):
            if (xb - xa) <= load_tol or na == nb:
                x_star = 0.5 * (xa + xb)
            else:
                log_na = math.log(na)
                log_nb = math.log(nb)
                t = (log_na - math.log(Nf)) / (log_na - log_nb)
                x_star = xa + t * (xb - xa)
        else:
            return float("nan")
        return math.log(relative_scale) - x_star

    return float("nan")


def evaluate_native_load_errors_by_path(
    model: Any,
    params: dict[str, Any],
    cases: Sequence[dict[str, Any]],
    R_list: Any,
    fit: Any,
    lives: Sequence[float],
    *,
    variant: str = "",
    path_tol: float = DEFAULT_PATH_TOL,
    load_tol: float = DEFAULT_LOAD_TOL,
    n_grid: int = DEFAULT_N_GRID,
    max_log_life_gap: float = DEFAULT_MAX_LOG_LIFE_GAP,
) -> tuple[list[float], list[PathGroup], list[PathSNCurve | None]]:
    """Evaluate e_L for a batch of native-life tests by grouping onto normalised loading paths.

    Returns ``(errors, groups, curves)`` where ``curves[k]`` is ``None`` for singleton groups
    that delegated directly to ``native_life_load_error``.
    """
    n_cases = len(cases)
    if len(lives) != n_cases:
        raise ValueError(f"cases ({n_cases}) and lives ({len(lives)}) must have equal length")

    errors = [float("nan")] * n_cases
    groups = group_cases_by_path(cases, path_tol=path_tol)
    curves: list[PathSNCurve | None] = []

    for grp in groups:
        if len(grp.indices) == 1:
            idx = grp.indices[0]
            errors[idx] = native_life_load_error(
                model, params, cases[idx], R_list, fit, float(lives[idx]), variant=variant
            )
            curves.append(None)
            continue

        rep_case = cases[grp.representative_index]
        grp_lives = [float(lives[i]) for i in grp.indices]
        curve = build_path_sn_curve(
            model,
            params,
            rep_case,
            R_list,
            fit,
            grp_lives,
            grp.relative_scales,
            variant=variant,
            load_tol=load_tol,
            n_grid=n_grid,
            max_log_life_gap=max_log_life_gap,
        )
        curves.append(curve)
        for idx, rel_scale in zip(grp.indices, grp.relative_scales):
            errors[idx] = interpolate_path_load_error(
                curve, float(lives[idx]), rel_scale, load_tol=load_tol
            )

    return errors, groups, curves


def native_life_load_errors_by_path(
    model: Any,
    params: dict[str, Any],
    cases: Sequence[dict[str, Any]],
    R_list: Any,
    fit: Any,
    lives: Sequence[float],
    *,
    variant: str = "",
    path_tol: float = DEFAULT_PATH_TOL,
    load_tol: float = DEFAULT_LOAD_TOL,
    n_grid: int = DEFAULT_N_GRID,
    max_log_life_gap: float = DEFAULT_MAX_LOG_LIFE_GAP,
) -> list[float]:
    """Evaluate e_L for a batch of native-life tests via path-grouped S-N interpolation."""
    errors, _, _ = evaluate_native_load_errors_by_path(
        model,
        params,
        cases,
        R_list,
        fit,
        lives,
        variant=variant,
        path_tol=path_tol,
        load_tol=load_tol,
        n_grid=n_grid,
        max_log_life_gap=max_log_life_gap,
    )
    return errors

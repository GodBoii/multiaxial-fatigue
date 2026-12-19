"""Continuous critical-plane search: grid, analytical seed planes, and local refinement.

A finite grid of planes only slightly underestimates the maximum damage, yet the damage
computed on the plane that maximises the selection metric carries a first-order error: the
metric is stationary at its peak while the damage is not (finding F2). The search therefore

1. evaluates the global grid;
2. adds analytical candidate planes following Chiocca et al. (2023, IJMS 242:107974;
   2024, IJF 182:108191): principal and conjugate (±45 deg) directions of the stress/strain
   range tensors on all three Mohr circles, sweeps along the largest Mohr circles of the
   range and load-step tensors and, for single-harmonic loading, the same eigen-planes of
   2 (S cos phi - C sin phi), whose maximum over phi is the longest-chord range of any plane;
3. refines the strongest candidates (ranked by metric and by damage) with a pattern search on
   the plane normal, starting from the best few planes and from the best planes of further
   distinct basins (planes separated by at least ``_BASIN_SEP_DEG``), so that each of several
   tied maxima gets refined, not just the one the grid happens to sample best.

The damage on the critical plane is the largest damage among planes whose metric matches the
maximum within the relative tolerance ``TIE_RTOL``: the conjugate critical planes of Chiocca
et al. (2023), Eq. (12), share the same metric but have different normal stress.

4. explores the conjugates of the best planes (scientific review, December 2026): the planes
   whose normal lies in a best plane (a ring of ``_N_RING`` normals orthogonal to it, rotated
   90 deg) are evaluated and the near-peak ones refined on the metric. In a tube test a plane
   and its conjugate carry the same shear amplitude; without this pass which of the two the
   search found depended on the orientation of the stress tensor, and so did the tie rule.
"""

from __future__ import annotations

from collections import OrderedDict
from typing import Mapping

import numpy as np

TIE_RTOL = 1e-8
_N_SEEDS = 4
_N_BASINS = 4
_BASIN_SEP_DEG = 10.0
_N_ITER = 26
_STEP0, _SHRINK = 0.06, 0.55
_PHI = np.linspace(0.0, np.pi, 24, endpoint=False)
_OMEGA = np.linspace(0.0, np.pi, 36, endpoint=False)
_OFFSETS = np.concatenate([np.eye(3), -np.eye(3)])
_N_RING = 36  # normals orthogonal to a best plane, over 180 deg
_RING_RTOL = 1e-3  # ring planes within this fraction of the peak metric are refined
_N_RING_PLANES = 4  # best planes (distinct basins) whose conjugate ring is explored
# richer pattern for the conjugate refinement: the metric ridge of a conjugate plane need not be
# aligned with the coordinate axes, where the 6 axis offsets stall short of the peak
_OFFSETS_RING = np.array(
    [d for d in np.vstack([np.eye(3), -np.eye(3)])]
    + [
        s1 * np.eye(3)[i] + s2 * np.eye(3)[j]
        for i in range(3)
        for j in range(i + 1, 3)
        for s1 in (1.0, -1.0)
        for s2 in (1.0, -1.0)
    ]
)
_N_ITER_RING = 40
# tie-key exploration (methods with ``tie_key_on_planes``): ridge projection and its tolerance
_N_ITER_PROJECT = 12
_RIDGE_RTOL = 1e-9
_STEP_MIN = 1e-6
_N_ITER_TIE = 120


def frames_from_normals(normals: np.ndarray) -> np.ndarray:
    """Orthonormal frames (P, 3, 3) whose third column is the plane normal.

    The in-plane axes are arbitrary: every critical-plane method uses only the plane-normal
    component and the magnitude of the in-plane shear vector.
    """
    normals = np.asarray(normals, dtype=float)
    normals = normals / np.linalg.norm(normals, axis=1, keepdims=True)
    ref = np.where((np.abs(normals[:, 0]) < 0.9)[:, None], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0])
    e1 = np.cross(normals, ref)
    e1 /= np.linalg.norm(e1, axis=1, keepdims=True)
    return np.stack([e1, np.cross(normals, e1), normals], axis=2)


def _principal_and_conjugate_normals(tensor: np.ndarray) -> list[np.ndarray]:
    """Principal directions plus the six ±45 deg conjugate directions of a symmetric tensor."""
    _, evecs = np.linalg.eigh(0.5 * (tensor + tensor.T))
    normals = [evecs[:, 0], evecs[:, 1], evecs[:, 2]]
    for p, q in ((2, 0), (2, 1), (1, 0)):
        normals += [
            (evecs[:, p] + evecs[:, q]) / np.sqrt(2.0),
            (evecs[:, p] - evecs[:, q]) / np.sqrt(2.0),
        ]
    return normals


def _mohr_circle_normals(tensor: np.ndarray) -> np.ndarray:
    """Normals along the largest Mohr circle of ``tensor`` (rotation about its middle eigenvector)."""
    _, evecs = np.linalg.eigh(0.5 * (tensor + tensor.T))
    cos_w, sin_w = np.cos(_OMEGA)[:, None], np.sin(_OMEGA)[:, None]
    return cos_w * evecs[:, 2] + sin_w * evecs[:, 0]


def seed_normals(
    *,
    S0,
    E0,
    S1,
    E1,
    S_sin=None,
    S_cos=None,
    E_sin=None,
    E_cos=None,
    S_path=None,
    E_path=None,
) -> np.ndarray:
    """Analytical candidate plane normals for one load case (see the module docstring).

    For a closed polygonal path (d151) the seeds are the principal and Mohr-circle planes of
    every vertex and every vertex-to-vertex difference, of stress and strain.
    """
    candidates = []
    if S_path is not None:
        from multifat.eval.polygon_planes import polygon_seed_tensors

        valid = polygon_seed_tensors(S_path)
        if E_path is not None and np.isfinite(E_path).all():
            valid += polygon_seed_tensors(E_path)
        S_sin = S_cos = E_sin = E_cos = None
    else:
        s0, s1, e0, e1 = (np.asarray(x, dtype=float) for x in (S0, S1, E0, E1))
        # Undefined strains (no E or nu) yield no seeds.
        valid = [t for t in (s0 - s1, e0 - e1, s0, s1) if np.isfinite(t).all()]
    for t in valid:
        candidates += _principal_and_conjugate_normals(t)
    for t in valid:
        candidates += list(_mohr_circle_normals(t))
    for sine, cosine in ((S_sin, S_cos), (E_sin, E_cos)):
        if sine is None or cosine is None:
            continue
        sine, cosine = np.asarray(sine, dtype=float), np.asarray(cosine, dtype=float)
        if not np.any(cosine) or not (np.isfinite(sine).all() and np.isfinite(cosine).all()):
            continue
        for phi in _PHI:
            candidates += _principal_and_conjugate_normals(
                2.0 * (sine * np.cos(phi) - cosine * np.sin(phi))
            )
    normals = np.asarray(candidates)
    nonzero = np.linalg.norm(normals, axis=1) > 1e-12
    return normals[nonzero] / np.linalg.norm(normals[nonzero], axis=1, keepdims=True)


def _best_per_basin(normals, values, count, blocked):
    """Indices of the best planes from up to ``count`` separate basins (n and -n denote the
    same plane) lying outside the neighbourhoods of the planes listed in ``blocked``."""
    cos_min_sep = np.cos(np.radians(_BASIN_SEP_DEG))
    available = np.ones(len(values), dtype=bool)
    for b in blocked:
        available &= np.abs(normals @ normals[b]) < cos_min_sep
    chosen = []
    for _ in range(count):
        if not available.any():
            break
        idx = int(np.flatnonzero(available)[np.argmax(values[available])])
        chosen.append(idx)
        available &= np.abs(normals @ normals[idx]) < cos_min_sep
    return chosen


def search(evaluate_normals, grid_normals, grid_damage, grid_metric, seed_normals):
    """Grid, seeds, and pattern-search refinement.

    ``evaluate_normals(normals) -> (damage, metric)``. Returns ``(all_damage, all_metric,
    selection_damage, selection_metric, selection_normals)``: the first pair spans every evaluated plane (for
    the overall maximum damage) and the rest spans the selectable planes (grid, seeds,
    converged refinement points). Planes visited midway through the pattern search are kept
    out of the selection: near the flat metric maximum they would enter the tie set while
    carrying a first-order damage error.
    """
    seed_damage, seed_metric = evaluate_normals(seed_normals)
    normals = np.concatenate([grid_normals, seed_normals])
    damage = np.concatenate([grid_damage, seed_damage])
    metric = np.concatenate([grid_metric, seed_metric])

    unit = normals / np.linalg.norm(normals, axis=1, keepdims=True)
    starts, kinds = [], []
    for kind, values in enumerate((metric, damage)):  # 0: maximise metric, 1: maximise damage
        top = list(np.argsort(values, kind="stable")[-_N_SEEDS:])
        picked = top + _best_per_basin(unit, values, _N_BASINS, top)
        starts.append(normals[picked])
        kinds += [kind] * len(picked)
    cur = np.concatenate(starts)
    cur = cur / np.linalg.norm(cur, axis=1, keepdims=True)
    kinds = np.asarray(kinds)
    cur_damage, cur_metric = evaluate_normals(cur)
    best = np.where(kinds == 0, cur_metric, cur_damage)
    step = _STEP0
    pool_damage, pool_metric = [damage, cur_damage], [metric, cur_metric]
    for _ in range(_N_ITER):
        trial = (cur[:, None, :] + step * _OFFSETS[None]).reshape(-1, 3)
        trial /= np.linalg.norm(trial, axis=1, keepdims=True)
        trial_damage, trial_metric = evaluate_normals(trial)
        pool_damage.append(trial_damage)
        pool_metric.append(trial_metric)
        values = np.where(np.repeat(kinds, len(_OFFSETS)) == 0, trial_metric, trial_damage).reshape(
            len(cur), -1
        )
        pick = np.argmax(values, axis=1)
        improved = values[np.arange(len(cur)), pick] > best
        trial = trial.reshape(len(cur), -1, 3)
        cur = np.where(improved[:, None], trial[np.arange(len(cur)), pick], cur)
        best = np.where(improved, values[np.arange(len(cur)), pick], best)
        step *= _SHRINK
    fin_damage, fin_metric = evaluate_normals(cur)
    selection_damage = np.concatenate([damage, fin_damage])
    selection_metric = np.concatenate([metric, fin_metric])
    selection_normals = np.concatenate([normals, cur])
    return (
        np.concatenate(pool_damage + [fin_damage]),
        np.concatenate(pool_metric + [fin_metric]),
        selection_damage,
        selection_metric,
        selection_normals,
    )


def _ring(normal: np.ndarray) -> np.ndarray:
    """``_N_RING`` unit normals orthogonal to ``normal`` (the planes containing it)."""
    n = normal / np.linalg.norm(normal)
    helper = np.eye(3)[int(np.argmin(np.abs(n)))]
    u = np.cross(n, helper)
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    theta = np.linspace(0.0, np.pi, _N_RING, endpoint=False)
    return np.cos(theta)[:, None] * u + np.sin(theta)[:, None] * v


def _refine_metric(evaluate_normals, starts):
    """Pattern search maximising the metric from ``starts``; returns pooled and final values."""
    cur = starts / np.linalg.norm(starts, axis=1, keepdims=True)
    cur_damage, cur_metric = evaluate_normals(cur)
    best = cur_metric
    pool_damage, pool_metric = [cur_damage], [cur_metric]
    step = _STEP0
    for _ in range(_N_ITER_RING):
        trial = (cur[:, None, :] + step * _OFFSETS_RING[None]).reshape(-1, 3)
        trial /= np.linalg.norm(trial, axis=1, keepdims=True)
        trial_damage, trial_metric = evaluate_normals(trial)
        pool_damage.append(trial_damage)
        pool_metric.append(trial_metric)
        values = trial_metric.reshape(len(cur), -1)
        pick = np.argmax(values, axis=1)
        improved = values[np.arange(len(cur)), pick] > best
        trial = trial.reshape(len(cur), -1, 3)
        cur = np.where(improved[:, None], trial[np.arange(len(cur)), pick], cur)
        best = np.where(improved, values[np.arange(len(cur)), pick], best)
        if not improved.any():
            step *= _SHRINK
    fin_damage, fin_metric = evaluate_normals(cur)
    return pool_damage + [fin_damage], pool_metric + [fin_metric], fin_damage, fin_metric, cur


def _project_on_ridge(evaluate_normals, normals, step):
    """Short metric pattern search from ``normals`` (start step ``step``): back onto the ridge."""
    cur = normals / np.linalg.norm(normals, axis=1, keepdims=True)
    best = evaluate_normals(cur)[1]
    for _ in range(_N_ITER_PROJECT):
        trial = (cur[:, None, :] + step * _OFFSETS_RING[None]).reshape(-1, 3)
        trial /= np.linalg.norm(trial, axis=1, keepdims=True)
        values = evaluate_normals(trial)[1].reshape(len(cur), -1)
        pick = np.argmax(values, axis=1)
        improved = values[np.arange(len(cur)), pick] > best
        trial = trial.reshape(len(cur), -1, 3)
        cur = np.where(improved[:, None], trial[np.arange(len(cur)), pick], cur)
        best = np.where(improved, values[np.arange(len(cur)), pick], best)
        step *= _SHRINK
    return cur, best


_TIE_CACHE_SIZE = 512
_TIE_CACHE: "OrderedDict[tuple, np.ndarray]" = OrderedDict()


def tie_cache_key(name: str, params: Mapping[str, float], case: Mapping) -> tuple | None:
    """Key of a case up to a positive scale factor of its whole load history.

    A load-scaling search (fatigue index, load-equivalent error) evaluates the same case at many
    factors. The planes tied on a metric that is homogeneous of degree one in the stress, and the
    order of a tie key of degree one, do not change with the factor, so the exploration of the
    tie set is done once per scale-free case (``explore_tie_key``). The key holds the method,
    its parameters, the shear rule and the stress tensors divided by their largest entry.
    """
    arrays = [case.get(k) for k in ("S0", "S1", "S_sin", "S_cos", "S_path")]
    stress = np.concatenate([np.asarray(a, dtype=float).ravel() for a in arrays if a is not None])
    scale = float(np.max(np.abs(stress))) if stress.size else 0.0
    if not np.isfinite(scale) or scale == 0.0:
        return None
    return (
        name,
        tuple(sorted((str(k), repr(v)) for k, v in params.items())),
        str(case.get("shear_rule")),
        np.round(stress / scale, 12).tobytes(),
    )


def explore_tie_key(evaluate_normals, key_of, pooled, selection_normals, cache_key=None):
    """Add the tied planes of largest tie key to the pooled and selectable planes.

    For a method with its own tie rule (``tie_key_on_planes``) the planes tying the maximum
    metric can form a continuum (a cone of maximum shear amplitude), of which the search samples
    only a few points. When the tied planes differ in key and lie in at least three separate
    basins (a continuum, not a conjugate pair), a pattern search moves along the tie
    set from the tied planes of largest key in distinct basins: each trial step is projected
    back onto the metric maximum, and accepted if it still ties the peak (``_RIDGE_RTOL``) and
    raises the key. A final metric refinement polishes the points; those tying the peak within
    ``TIE_RTOL`` are added, the others discarded. With ``cache_key`` (``tie_cache_key``) the
    refined points of an earlier exploration of the same scale-free case are reused.
    """
    all_damage, all_metric, selection_damage, selection_metric = pooled
    if len(selection_normals) != len(selection_metric):
        raise ValueError("selectable planes and metric differ in length")
    if not np.all(np.isfinite(selection_metric)):
        return pooled, selection_normals
    unit = selection_normals / np.linalg.norm(selection_normals, axis=1, keepdims=True)
    peak = float(np.max(selection_metric))
    tied = np.flatnonzero(selection_metric >= peak - TIE_RTOL * abs(peak) - 1e-14)
    key = key_of(unit[tied])
    top = float(np.max(key))
    if top - float(np.min(key)) <= TIE_RTOL * abs(top) + 1e-14:
        return pooled, selection_normals  # one key on every tied plane: nothing to choose
    if len(_best_per_basin(unit[tied], key, 3, [])) < 3:
        return pooled, selection_normals  # isolated tied planes (e.g. a conjugate pair)
    cached = None if cache_key is None else _TIE_CACHE.get(cache_key)
    if cached is not None:
        _TIE_CACHE.move_to_end(cache_key)
        fin = cached
        fin_damage, fin_metric = evaluate_normals(fin)
        pool_damage, pool_metric = [fin_damage], [fin_metric]
        return _add_tie_points(
            pooled, selection_normals, fin, fin_damage, fin_metric, pool_damage, pool_metric,
            key_of, peak, top,
        )  # fmt: skip
    floor = peak - _RIDGE_RTOL * abs(peak) - 1e-14
    cur = unit[tied][_best_per_basin(unit[tied], key, _N_BASINS, [])]
    best = key_of(cur)
    step = _STEP0
    for _ in range(_N_ITER_TIE):
        trial = (cur[:, None, :] + step * _OFFSETS_RING[None]).reshape(-1, 3)
        trial, metric = _project_on_ridge(evaluate_normals, trial, 0.5 * step)
        values = np.where(metric >= floor, key_of(trial), -np.inf).reshape(len(cur), -1)
        pick = np.argmax(values, axis=1)
        improved = values[np.arange(len(cur)), pick] > best
        trial = trial.reshape(len(cur), -1, 3)
        cur = np.where(improved[:, None], trial[np.arange(len(cur)), pick], cur)
        best = np.where(improved, values[np.arange(len(cur)), pick], best)
        if not improved.any():
            step *= _SHRINK
            if step < _STEP_MIN:
                break
    pool_damage, pool_metric, fin_damage, fin_metric, fin = _refine_metric(evaluate_normals, cur)
    if cache_key is not None:
        _TIE_CACHE[cache_key] = fin
        while len(_TIE_CACHE) > _TIE_CACHE_SIZE:
            _TIE_CACHE.popitem(last=False)
    return _add_tie_points(
        pooled, selection_normals, fin, fin_damage, fin_metric, pool_damage, pool_metric,
        key_of, peak, top,
    )  # fmt: skip


def _add_tie_points(
    pooled, selection_normals, fin, fin_damage, fin_metric, pool_damage, pool_metric, key_of,
    peak, top,
):  # fmt: skip
    """Append the refined tie points that tie the peak and raise the key to the pools."""
    all_damage, all_metric, selection_damage, selection_metric = pooled
    # only points that tie the peak and raise the key beyond the tie tolerance: otherwise the
    # sampled planes already hold the largest key, and a refined neighbour would only add noise
    keep = (fin_metric >= peak - TIE_RTOL * abs(peak) - 1e-14) & (
        key_of(fin) > top + TIE_RTOL * abs(top) + 1e-14
    )
    return (
        np.concatenate([all_damage, *pool_damage]),
        np.concatenate([all_metric, *pool_metric]),
        np.concatenate([selection_damage, fin_damage[keep]]),
        np.concatenate([selection_metric, fin_metric[keep]]),
    ), np.concatenate([selection_normals, fin[keep]])


def explore_conjugates(evaluate_normals, pooled, selection_normals):
    """Add the refined conjugates of the best planes to the pooled and selectable planes."""
    all_damage, all_metric, selection_damage, selection_metric = pooled
    if not np.all(np.isfinite(selection_metric)):
        return pooled, selection_normals
    unit = selection_normals / np.linalg.norm(selection_normals, axis=1, keepdims=True)
    peak = float(np.max(selection_metric))
    best = _best_per_basin(unit, selection_metric, _N_RING_PLANES, [])
    best = [i for i in best if selection_metric[i] >= peak - _RING_RTOL * abs(peak)]
    ring = np.concatenate([_ring(unit[i]) for i in best])
    ring_damage, ring_metric = evaluate_normals(ring)
    near = ring_metric >= peak - _RING_RTOL * abs(peak)
    # Only converged conjugates in a new basin are added, to both pools: raw ring points and
    # pattern-search trials near an already known plane would add offset copies of it (to the
    # tie set, or to the overall maximum of a metric = damage criterion).
    add_all_d, add_all_m = [], []
    # raw ring planes are not converged: like mid-search planes they stay out of the selection
    add_sel_d, add_sel_m, add_sel_n = [], [], []
    if near.any():
        ring_unit = ring[near]
        starts = [
            ring_unit[j] for j in _best_per_basin(ring_unit, ring_metric[near], _N_RING_PLANES, [])
        ]
        _, _, fd, fm, fn = _refine_metric(evaluate_normals, np.asarray(starts))
        # keep only conjugates in a new basin: a refined point that fell back onto a plane the
        # search already has would only add a slightly offset copy of it to the tie set
        tied = selection_metric >= peak - TIE_RTOL * abs(peak) - 1e-14
        known = unit[tied]
        fu = fn / np.linalg.norm(fn, axis=1, keepdims=True)
        cos_sep = np.cos(np.radians(_BASIN_SEP_DEG))
        new = np.all(np.abs(fu @ known.T) < cos_sep, axis=1)
        add_sel_d.append(fd[new])
        add_sel_m.append(fm[new])
        add_sel_n.append(fn[new])
        add_all_d.append(fd[new])
        add_all_m.append(fm[new])
    pooled = (
        np.concatenate([all_damage] + add_all_d),
        np.concatenate([all_metric] + add_all_m),
        np.concatenate([selection_damage] + add_sel_d),
        np.concatenate([selection_metric] + add_sel_m),
    )
    return pooled, np.concatenate([selection_normals] + add_sel_n)


def critical_only(method) -> bool:
    """True for methods whose damage is defined only on the critical plane (no ``_ext``)."""
    return not getattr(method, "ext_variant", True)


def select_with_ties(
    name: str,
    all_damage,
    all_metric,
    selection_damage,
    selection_metric,
    BestCP,
    critical_only=False,
    selection_tie_key=None,
):
    """Largest damage overall; among the selectable planes, the largest damage among those
    tying the maximum metric (``TIE_RTOL``). With ``critical_only`` (methods defining damage
    only on the selected plane, ``ext_variant = False``) the damage may be +inf away from it
    and ``ext`` repeats ``by_metric``. With ``selection_tie_key`` (a method's own tie rule,
    ``tie_key_on_planes``) the tied planes are first narrowed to those of the largest key
    (same tolerance); the larger damage then decides among those."""
    if critical_only:
        if not np.all(np.isfinite(all_metric)) or np.any(np.isnan(all_damage)):
            raise ValueError(f"{name}: nonfinite selection metric or NaN plane damage")
    else:
        for values in (all_damage, all_metric):
            if not np.all(np.isfinite(values)):
                raise ValueError(f"{name}: nonfinite plane damage or selection metric")
    peak = float(np.max(selection_metric))
    tied = selection_metric >= peak - TIE_RTOL * abs(peak) - 1e-14
    if selection_tie_key is not None:
        key = np.asarray(selection_tie_key, dtype=float)
        top = float(np.max(key[tied]))
        tied = tied & (key >= top - TIE_RTOL * abs(top) - 1e-14)
    at_peak = float(np.max(selection_damage[tied]))
    ext = at_peak if critical_only else float(np.max(all_damage))
    return BestCP(ext=ext, by_metric=at_peak)


def refined_best(
    method,
    params: Mapping[str, float],
    case: Mapping,
    grid,
    R_list,
    prepare,
    evaluate,
    BestCP,
    return_normals: bool = False,
):
    """Refined critical-plane values; ``grid`` is the prepared grid PlaneSet of the case."""
    grid_damage, grid_metric = evaluate(method, grid, params)
    options = dict(
        tau_max=grid.tau_max is not None,
        strain_ranges=grid.strain_ranges is not None,
        shear_rule=case["shear_rule"],
        E=params.get("E"),
        nu=params.get("nu"),
    )
    tensors = {k: case[k] for k in ("S0", "E0", "S1", "E1", "S_sin", "S_cos", "E_sin", "E_cos")}
    if case.get("S_path") is not None:  # closed polygonal path (d151)
        tensors.update(S_path=case["S_path"], E_path=case.get("E_path"))

    def evaluate_normals(normals):
        planes = prepare(R_list=frames_from_normals(normals), **tensors, **options)
        return evaluate(method, planes, params)

    seeds = seed_normals(**tensors)
    grid_normals = np.asarray(R_list, dtype=float)[:, :, 2]
    *pooled, selection_normals = search(
        evaluate_normals, grid_normals, grid_damage, grid_metric, seeds
    )
    pooled, selection_normals = explore_conjugates(
        evaluate_normals, tuple(pooled), selection_normals
    )
    key = None
    key_fn = getattr(method, "tie_key_on_planes", None)
    if key_fn is not None:

        def key_of(normals):
            planes = prepare(R_list=frames_from_normals(normals), **tensors, **options)
            return np.asarray(key_fn(S0r=planes.S0r, S1r=planes.S1r), dtype=float)

        pooled, selection_normals = explore_tie_key(
            evaluate_normals,
            key_of,
            tuple(pooled),
            selection_normals,
            cache_key=tie_cache_key(method.name, params, case),
        )
        # the method's own tie rule, evaluated on the planes tied on the metric only
        selection_metric = pooled[3]
        peak = float(np.max(selection_metric))
        tied = selection_metric >= peak - TIE_RTOL * abs(peak) - 1e-14
        key = np.full(len(selection_metric), -np.inf)
        tied_idx = np.flatnonzero(tied)
        tied_unit = selection_normals[tied_idx]
        tied_unit = tied_unit / np.linalg.norm(tied_unit, axis=1, keepdims=True)
        tied_key = key_of(tied_unit)
        # one plane per basin, the one of largest key: near a flat key maximum, neighbouring
        # points must not tie on the key and let the damage choose among them
        keep = _best_per_basin(tied_unit, tied_key, len(tied_idx), [])
        key[tied_idx[keep]] = tied_key[keep]
    best = select_with_ties(
        method.name,
        *pooled,
        BestCP,
        critical_only=critical_only(method),
        selection_tie_key=key,
    )
    if return_normals:
        return best, selection_normals
    return best

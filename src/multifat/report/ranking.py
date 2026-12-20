"""Relative RMS load error ranking, complexity axis and family selection (issue #57, decision d116).

Implements the cross-material ranking KPI:
  - Accuracy KPI Z_m: average relative log-RMS load error vs the material median.
  - Complexity: explicit (p_in, p_fit) counts reported beside the accuracy KPI.
  - Family-wise 1-SE selection: simplest criterion (min p_in, p_fit) among models
    statistically indistinguishable from the family best (Z <= Z_best + SE_best).
  - Leave-one-material-out stability check.
  - Equivalence class detection.
  - Dataset-level paired bootstrap (decision d137): SE(Z) over the choice of datasets and the
    pairwise probability that one criterion scores better than another, reported beside the
    cell bootstrap SE, which stays the SE of the ranking and of lambda.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

from multifat.models.complexity import get_model_complexity

LN11 = math.log(1.1)


@dataclass(frozen=True)
class PairedBootstrap:
    """Dataset-level paired bootstrap of Z (decision d137).

    ``se``: one row per ranked method, columns ``Method``, ``Z``, ``SE_dataset``, ``K``.
    ``pairs``: one row per pair (``Method_A`` before ``Method_B`` alphabetically) sharing at least
    one dataset, columns ``dZ`` (mean of z_A - z_B over the shared datasets), ``SE_dZ``,
    ``P_A_better`` (share of resamples with dZ < 0) and ``K_shared`` (datasets scored by both).
    """

    se: pd.DataFrame
    pairs: pd.DataFrame
    n_boot: int
    seed: int


@dataclass(frozen=True)
class RankingResult:
    """Complete results from the ranking evaluation."""

    cell_stats: pd.DataFrame
    method_ranking: pd.DataFrame
    family_selection: pd.DataFrame
    equivalence_classes: list[list[str]]
    lomo_stability: dict[str, dict[str, int]]
    paired_bootstrap: PairedBootstrap | None = None
    loading_type_stats: pd.DataFrame = field(default_factory=pd.DataFrame)
    # life diagnostics of every cell, including those left out of the load ranking (#183)
    life_stats: pd.DataFrame = field(default_factory=pd.DataFrame)
    # optional measured-life cut applied to error statistics only (issue #14)
    min_life: float | None = None


def _get_model_family(method_name: str) -> str:
    """Return the family of a method: its approach in the issue #61 taxonomy."""
    from multifat.models.taxonomy import approach_label

    return approach_label(method_name)


def _life_view_stats(frame: pd.DataFrame) -> tuple[int, float]:
    """Count failures predicted infinite and share within a factor of 3 in life (issue #37)."""
    exp_col = next((c for c in ("Nf_exp", "N_exp") if c in frame.columns), None)
    pred_col = next((c for c in ("Nf_expected", "Nf_native") if c in frame.columns), None)
    if exp_col is None or pred_col is None or frame.empty:
        return 0, float("nan")
    nf_exp = pd.to_numeric(frame[exp_col], errors="coerce").to_numpy(dtype=float)
    nf_pred = pd.to_numeric(frame[pred_col], errors="coerce").to_numpy(dtype=float)
    valid = np.isfinite(nf_exp) & (nf_exp > 0.0) & (~np.isnan(nf_pred))
    if not np.any(valid):
        return 0, float("nan")
    nf_exp = nf_exp[valid]
    nf_pred = nf_pred[valid]
    n_inf = int(np.sum(np.isposinf(nf_pred)))
    finite = np.isfinite(nf_pred) & (nf_pred > 0.0)
    within_3 = np.zeros(nf_exp.shape, dtype=bool)
    if np.any(finite):
        life_ratio = nf_pred[finite] / nf_exp[finite]
        within_3[finite] = (life_ratio >= 1.0 / 3.0) & (life_ratio <= 3.0)
    return n_inf, float(np.mean(within_3))


def _assessed(df: pd.DataFrame, exclude_ext: bool) -> pd.DataFrame:
    """Assessed failures (Flag = 1), whatever their load error."""
    frame = df[pd.to_numeric(df["Flag"], errors="coerce") == 1]
    if exclude_ext:
        frame = frame[~frame["Method"].astype(str).str.endswith("_ext")]
    return frame


def compute_life_stats(
    df: pd.DataFrame,
    *,
    by: tuple[str, ...] = ("Method", "Material"),
    exclude_ext: bool = True,
) -> pd.DataFrame:
    """Life diagnostics on every assessed failure, whatever its load error (#183 follow-up).

    The load ranking scores a cell on all its assessed tests or not at all (d125), so a test with
    a non-finite ``Error_load`` removes the cell from it. The life view does not depend on the
    load error: a prediction of +inf (the damage parameter below the master curve's range) is a
    valid life diagnostic, counted in ``n_inf_pred`` and in the denominator of ``f3``. Reported
    for every cell: ``n_life`` failures with a life prediction (finite or +inf), ``n_inf_pred``,
    ``n_within3`` and ``f3 = n_within3 / n_life``.
    """
    if "Flag" not in df or any(c not in df for c in by):
        return pd.DataFrame()
    frame = _assessed(df, exclude_ext)
    rows = []
    for key, g in frame.groupby(list(by)):
        key = key if isinstance(key, tuple) else (key,)
        n_inf, f3 = _life_view_stats(g)
        n_life = _life_count(g)
        rows.append(
            {
                **{c: str(v) for c, v in zip(by, key)},
                "n_life": n_life,
                "n_inf_pred": n_inf,
                "n_within3": int(round(f3 * n_life)) if n_life else 0,
                "f3": f3,
            }
        )
    return pd.DataFrame(rows)


def _life_count(frame: pd.DataFrame) -> int:
    """Failures with a life prediction (finite or +inf): the denominator of ``f3``."""
    exp_col = next((c for c in ("Nf_exp", "N_exp") if c in frame.columns), None)
    pred_col = next((c for c in ("Nf_expected", "Nf_native") if c in frame.columns), None)
    if exp_col is None or pred_col is None:
        return 0
    nf_exp = pd.to_numeric(frame[exp_col], errors="coerce").to_numpy(dtype=float)
    nf_pred = pd.to_numeric(frame[pred_col], errors="coerce").to_numpy(dtype=float)
    return int(np.sum(np.isfinite(nf_exp) & (nf_exp > 0.0) & ~np.isnan(nf_pred)))


def compute_cell_stats(
    df: pd.DataFrame,
    *,
    min_tests: int = 3,
    exclude_ext: bool = True,
) -> pd.DataFrame:
    """Per-(Method, Material) load error statistics on assessment failures."""
    if "Error_load" not in df or "Flag" not in df:
        raise ValueError("DataFrame must contain 'Error_load' and 'Flag' columns")

    life_view = compute_life_stats(df, exclude_ext=exclude_ext)
    life_view = life_view.set_index(["Method", "Material"]) if not life_view.empty else life_view
    valid = df.copy()
    valid["Error_load_num"] = pd.to_numeric(valid["Error_load"], errors="coerce")
    valid["Flag_num"] = pd.to_numeric(valid["Flag"], errors="coerce")
    # A cell scores a method on all the assessed tests of the material or not at all: a test
    # whose load error is not finite (out of the criterion's scope at a trial load, failed
    # bracketing) would otherwise be dropped for that method only, and the method would be
    # compared with the others on an easier subset (scientific review, decision d125).
    nonfinite = (
        valid[(valid["Flag_num"] == 1) & ~np.isfinite(valid["Error_load_num"])]
        .groupby(["Method", "Material"])
        .size()
    )
    valid = valid[np.isfinite(valid["Error_load_num"])].copy()
    valid["e"] = valid["Error_load_num"].astype(float)

    if exclude_ext:
        valid = valid[~valid["Method"].astype(str).str.endswith("_ext")].copy()

    rows: list[dict[str, Any]] = []
    for (meth, material), g in valid.groupby(["Method", "Material"]):
        a_frame = g[g["Flag_num"] == 1]
        a = a_frame["e"].to_numpy(dtype=float)
        d = g[g["Flag_num"] == 0]["e"].to_numpy(dtype=float)

        if a.size < min_tests or nonfinite.get((meth, material), 0) > 0:
            continue

        bias = float(np.mean(a))
        sd = float(np.std(a, ddof=1)) if a.size > 1 else 0.0
        rms = float(math.sqrt(np.mean(a**2)))
        w10 = float(np.mean(np.abs(np.expm1(a)) <= 0.10))
        w20 = float(np.mean(np.abs(np.expm1(a)) <= 0.20))
        noncons = float(np.mean(a < -LN11))
        rms_design = float(math.sqrt(np.mean(d**2))) if d.size > 0 else np.nan
        # life view on every assessed failure of the cell (here all have a finite load error)
        key = (str(meth), str(material))
        n_inf_pred, f3 = _life_view_stats(a_frame)
        n_life = int(life_view.loc[key, "n_life"]) if key in getattr(life_view, "index", ()) else 0

        rows.append(
            {
                "Method": str(meth),
                "Material": str(material),
                "n": int(a.size),
                "bias": bias,
                "sd": sd,
                "rms": rms,
                "w10": w10,
                "w20": w20,
                "noncons": noncons,
                "n_inf_pred": n_inf_pred,
                "f3": f3,
                "rms_design": rms_design,
                "_errors": a,
                "_n_life": n_life,
            }
        )

    if not rows:
        return pd.DataFrame()

    res = pd.DataFrame(rows)
    # Relative log-RMS against material median
    med_by_mat = res.groupby("Material")["rms"].transform("median")
    res["z"] = np.log(res["rms"] / med_by_mat)
    # appended last: earlier columns keep their positions (regression snapshot)
    res["n_load"] = res["n"]
    res["n_life"] = res.pop("_n_life")
    return res


def compute_method_ranking(
    cell_df: pd.DataFrame,
    *,
    seed: int = 0,
    n_boot: int = 1000,
) -> pd.DataFrame:
    """Aggregate cell statistics across materials into the method ranking table."""
    if cell_df.empty:
        return pd.DataFrame()

    total_materials = int(cell_df["Material"].nunique())
    med_by_mat = cell_df.groupby("Material")["rms"].median().to_dict()

    # Bootstrap standard error SE(Z_m)
    rng = np.random.default_rng(seed)
    boot_se: dict[str, float] = {}

    for meth, g in cell_df.groupby("Method"):
        errors_list = list(g["_errors"])
        mats_list = list(g["Material"])
        k_m = len(errors_list)

        if k_m == 0:
            boot_se[str(meth)] = np.nan
            continue

        boot_z = []
        for _ in range(n_boot):
            draw_z = []
            for errs, material in zip(errors_list, mats_list):
                sampled = rng.choice(errs, size=errs.size, replace=True)
                rms_b = math.sqrt(np.mean(sampled**2))
                draw_z.append(math.log(rms_b / med_by_mat[material]))
            boot_z.append(float(np.mean(draw_z)))
        boot_se[str(meth)] = float(np.std(boot_z))

    records: list[dict[str, Any]] = []
    for meth, g in cell_df.groupby("Method"):
        meth_str = str(meth)
        k = int(g["Material"].nunique())
        z_mean = float(g["z"].mean())
        rms_med = float(g["rms"].median())
        bias_med = float(g["bias"].median())
        w10_med = float(g["w10"].median())
        w20_med = float(g["w20"].median())
        noncons_med = float(g["noncons"].median())

        valid_design = g["rms_design"].dropna()
        if not valid_design.empty:
            gap = float(np.median(np.log(g.loc[valid_design.index, "rms"] / valid_design)))
        else:
            gap = np.nan

        valid_f3 = g["f3"].dropna() if "f3" in g.columns else pd.Series(dtype=float)
        f3_med = float(valid_f3.median()) if not valid_f3.empty else np.nan
        n_inf_total = int(g["n_inf_pred"].sum()) if "n_inf_pred" in g.columns else 0

        se = boot_se.get(meth_str, np.nan)
        fam = _get_model_family(meth_str)
        comp = get_model_complexity(meth_str)

        records.append(
            {
                "Method": meth_str,
                "Family": fam,
                "Z": z_mean,
                "SE": se,
                "K": k,
                "Coverage": f"{k}/{total_materials}",
                "Coverage_frac": float(k / total_materials),
                "rms_med": rms_med,
                "bias_med": bias_med,
                "w10_med": w10_med,
                "w20_med": w20_med,
                "noncons_med": noncons_med,
                "n_inf_total": n_inf_total,
                "f3_med": f3_med,
                "gap": gap,
                "p_in": comp.p_in,
                "p_fit": comp.p_fit,
                "input_classes": ", ".join(comp.input_classes),
                "fitted_constants": ", ".join(comp.fitted_constants),
            }
        )

    out = pd.DataFrame(records)
    return out.sort_values(["Family", "Z"]).reset_index(drop=True)


def paired_dataset_bootstrap(
    cell_df: pd.DataFrame,
    *,
    min_coverage: int = 4,
    seed: int = 0,
    n_boot: int = 2000,
) -> PairedBootstrap:
    """Resample the datasets with replacement, jointly for all methods, and recompute Z.

    The cell scores ``z = ln(rms / median of the dataset)`` are those of the ranking (median over
    every method scored on the dataset), so Z on the full sample equals the ranking's Z. Each
    resample draws as many datasets as there are, with replacement; Z_m is the mean of the drawn
    cells of method m (a method absent from every drawn dataset is left out of that resample).
    Unlike the cell bootstrap of ``compute_method_ranking``, which resamples the tests within
    fixed datasets, this SE includes the choice of datasets. A pair is compared on the datasets
    both methods score, in the same resamples: the difference of the two Z over their own
    coverages would mix accuracy with the difficulty of the datasets each one covers. Only
    methods with ``K >= min_coverage`` enter.
    """
    empty = PairedBootstrap(pd.DataFrame(), pd.DataFrame(), n_boot, seed)
    if cell_df.empty:
        return empty
    coverage = cell_df.groupby("Method")["Material"].nunique()
    methods = sorted(str(m) for m in coverage[coverage >= min_coverage].index)
    if not methods:
        return empty
    materials = sorted(str(m) for m in cell_df["Material"].unique())
    z = (
        cell_df[cell_df["Method"].isin(methods)]
        .pivot(index="Method", columns="Material", values="z")
        .reindex(index=methods, columns=materials)
        .to_numpy(dtype=float)
    )
    present = np.isfinite(z)
    z0 = np.where(present, z, 0.0)
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, len(materials), size=(n_boot, len(materials)))
    counts = np.zeros((n_boot, len(materials)))
    np.add.at(counts, (np.arange(n_boot)[:, None], draws), 1.0)  # multiplicity of each dataset
    weight = counts @ present.T.astype(float)  # (B, M): drawn cells per method
    with np.errstate(invalid="ignore", divide="ignore"):
        zb = (counts @ z0.T) / weight
    zb[weight == 0] = np.nan
    with np.errstate(invalid="ignore"):
        z_full = np.nanmean(np.where(present, z, np.nan), axis=1)
    se = pd.DataFrame(
        {
            "Method": methods,
            "Z": z_full,
            "SE_dataset": np.nanstd(zb, axis=0),
            "K": present.sum(axis=1),
        }
    )
    rows = []
    for i, a in enumerate(methods):
        for j in range(i + 1, len(methods)):
            shared = present[i] & present[j]
            if not shared.any():
                continue
            diff = np.where(shared, z0[i] - z0[j], 0.0)
            n_shared = counts @ shared.astype(float)
            with np.errstate(invalid="ignore", divide="ignore"):
                d = (counts @ diff) / n_shared
            d = d[n_shared > 0]
            rows.append(
                {
                    "Method_A": a,
                    "Method_B": methods[j],
                    "dZ": float(np.mean(diff[shared])),
                    "SE_dZ": float(np.std(d)),
                    "P_A_better": float(np.mean(d < 0.0)),
                    "K_shared": int(shared.sum()),
                }
            )
    return PairedBootstrap(se, pd.DataFrame(rows), n_boot, seed)


def write_paired_bootstrap(paired: PairedBootstrap | None, out_dir) -> list:
    """Write ``ranking_paired_se.csv`` and ``ranking_paired_pairs.csv``; returns the paths."""
    from pathlib import Path

    if paired is None or paired.se.empty:
        return []
    out = Path(out_dir)
    paths = [out / "ranking_paired_se.csv", out / "ranking_paired_pairs.csv"]
    paired.se.to_csv(paths[0], index=False)
    paired.pairs.to_csv(paths[1], index=False)
    return paths


def find_equivalence_classes(
    cell_df: pd.DataFrame,
    *,
    tol: float = 1e-6,
) -> list[list[str]]:
    """Identify method equivalence classes where assessment errors match across shared materials."""
    if cell_df.empty:
        return []

    # Map each method to its error signature
    key_dict: dict[str, tuple[float, ...]] = {}
    for meth, g in cell_df.groupby("Method"):
        sorted_g = g.sort_values("Material")
        all_errs: list[float] = []
        for x in sorted_g["_errors"]:
            all_errs.extend(np.round(x / tol) * tol)
        key_dict[str(meth)] = tuple(all_errs)

    # Group by identical tuple
    groups: dict[tuple[float, ...], list[str]] = {}
    for meth, key in key_dict.items():
        groups.setdefault(key, []).append(meth)

    equiv = [sorted(g) for g in groups.values() if len(g) > 1]
    return sorted(equiv, key=lambda g: g[0])


def select_family_candidates(
    ranking_df: pd.DataFrame,
    *,
    min_coverage: int = 4,
    se_multiplier: float = 1.0,
) -> pd.DataFrame:
    """Apply the family-wise 1-SE selection rule to choose simplest top candidates."""
    if ranking_df.empty:
        return pd.DataFrame()

    eligible = ranking_df[ranking_df["K"] >= min_coverage].copy()
    if eligible.empty:
        return pd.DataFrame()

    rows: list[dict[str, Any]] = []
    for fam, g in eligible.groupby("Family"):
        best_idx = g["Z"].idxmin()
        best_row = g.loc[best_idx]
        best_z = float(best_row["Z"])
        best_se = float(best_row["SE"])
        threshold = best_z + se_multiplier * best_se

        candidates = g[g["Z"] <= threshold].sort_values(
            ["p_in", "p_fit", "Z"], ascending=[True, True, True]
        )
        picked_method = str(candidates.iloc[0]["Method"])

        for _, r in g.iterrows():
            m_name = str(r["Method"])
            in_candidates = bool(r["Z"] <= threshold)
            is_picked = bool(m_name == picked_method)
            rows.append(
                {
                    **r.to_dict(),
                    "Z_best_family": best_z,
                    "SE_best_family": best_se,
                    "Candidate_1SE": in_candidates,
                    "Selected": is_picked,
                }
            )

    return pd.DataFrame(rows).sort_values(["Family", "Z"]).reset_index(drop=True)


def leave_one_material_out_stability(
    cell_df: pd.DataFrame,
    *,
    min_coverage: int = 4,
    seed: int = 0,
    n_boot: int = 500,
) -> dict[str, dict[str, int]]:
    """Evaluate stability of the family-wise selection when leaving one material out."""
    if cell_df.empty:
        return {}

    all_materials = sorted(cell_df["Material"].unique())
    if len(all_materials) <= 2:
        return {}

    sub_coverage = max(1, min_coverage - 1)
    picks_per_family: dict[str, dict[str, int]] = {}

    for out_mat in all_materials:
        sub_cells = cell_df[cell_df["Material"] != out_mat].copy()
        if sub_cells.empty:
            continue

        # Re-compute z on subset
        sub_med = sub_cells.groupby("Material")["rms"].transform("median")
        sub_cells["z"] = np.log(sub_cells["rms"] / sub_med)

        sub_ranking = compute_method_ranking(sub_cells, seed=seed, n_boot=n_boot)
        sub_selection = select_family_candidates(sub_ranking, min_coverage=sub_coverage)

        if sub_selection.empty:
            continue

        for _, r in sub_selection[sub_selection["Selected"]].iterrows():
            fam = str(r["Family"])
            meth = str(r["Method"])
            family_dict = picks_per_family.setdefault(fam, {})
            family_dict[meth] = family_dict.get(meth, 0) + 1

    return picks_per_family


def compute_loading_type_stats(
    df: pd.DataFrame,
    *,
    min_tests: int = 1,
    exclude_ext: bool = True,
) -> pd.DataFrame:
    """Per-(Method, Material, Loading_type) load-error and life-view breakdown (issue #37)."""
    if "Error_load" not in df or "Flag" not in df or "Loading_type" not in df:
        return pd.DataFrame()

    valid = df.copy()
    valid["Error_load_num"] = pd.to_numeric(valid["Error_load"], errors="coerce")
    valid = valid[np.isfinite(valid["Error_load_num"])].copy()
    valid["e"] = valid["Error_load_num"].astype(float)
    valid["Flag_num"] = pd.to_numeric(valid["Flag"], errors="coerce")
    valid = valid[valid["Flag_num"] == 1].copy()

    if exclude_ext:
        valid = valid[~valid["Method"].astype(str).str.endswith("_ext")].copy()
    if valid.empty:
        return pd.DataFrame()

    total_sse = (
        valid.assign(_e2=valid["e"] ** 2).groupby(["Method", "Material"])["_e2"].sum().to_dict()
    )

    rows: list[dict[str, Any]] = []
    for (meth, material, ltype), g in valid.groupby(["Method", "Material", "Loading_type"]):
        a = g["e"].to_numpy(dtype=float)
        if a.size < min_tests:
            continue
        sse_group = float(np.sum(a**2))
        sse_cell = float(total_sse.get((meth, material), 0.0))
        n_inf_pred, f3 = _life_view_stats(g)
        rows.append(
            {
                "Method": str(meth),
                "Material": str(material),
                "Loading_type": str(ltype),
                "n": int(a.size),
                "bias": float(np.mean(a)),
                "sd": float(np.std(a, ddof=1)) if a.size > 1 else 0.0,
                "rms": float(math.sqrt(sse_group / a.size)),
                "w10": float(np.mean(np.abs(np.expm1(a)) <= 0.10)),
                "w20": float(np.mean(np.abs(np.expm1(a)) <= 0.20)),
                "noncons": float(np.mean(a < -LN11)),
                "sq_err_share": sse_group / sse_cell if sse_cell > 0.0 else float("nan"),
                "n_inf_pred": n_inf_pred,
                "f3": f3,
            }
        )

    life_view = compute_life_stats(
        df, by=("Method", "Material", "Loading_type"), exclude_ext=exclude_ext
    )
    out = pd.DataFrame(rows)
    keys = ["Method", "Material", "Loading_type"]
    if not life_view.empty:
        # the life view keeps every group, including those without usable load errors
        life_cols = life_view.rename(
            columns={"n_life": "n_life", "n_inf_pred": "_n_inf", "f3": "_f3"}
        )[keys + ["n_life", "_n_inf", "_f3"]]
        out = life_cols if out.empty else out.merge(life_cols, on=keys, how="outer")
        out["n_inf_pred"] = out["_n_inf"]
        out["f3"] = out["_f3"]
        out = out.drop(columns=["_n_inf", "_f3"])
    if out.empty:
        return pd.DataFrame()
    if "n" not in out:
        out["n"] = 0
    out["n_load"] = out["n"].fillna(0).astype(int)
    out["n"] = out["n_load"]
    cols = [c for c in out.columns if c not in ("n_load", "n_life")] + ["n_load", "n_life"]
    return out[cols].sort_values(keys).reset_index(drop=True)


def filter_measured_life(df: pd.DataFrame, min_life: float | None) -> pd.DataFrame:
    """Apply an optional lower cut on measured failure life for error statistics only (issue #14).

    Filters only assessed failure rows (``Flag == 1``) that carry a finite measured life
    (``Nf_exp`` or ``N_exp``) strictly below ``min_life``. Design rows, run-outs, fatigue-limit
    rows without a measured failure life, and predicted lives are never touched.
    """
    if min_life is None:
        return df
    cut = float(min_life)
    if not (math.isfinite(cut) and cut > 0.0):
        raise ValueError(f"min_life must be a positive finite cycle count, got {min_life!r}")
    exp_col = next((c for c in ("Nf_exp", "N_exp") if c in df.columns), None)
    if exp_col is None or "Flag" not in df.columns:
        return df
    flag = pd.to_numeric(df["Flag"], errors="coerce")
    nf_exp = pd.to_numeric(df[exp_col], errors="coerce")
    drop = (flag == 1) & np.isfinite(nf_exp) & (nf_exp < cut)
    return df.loc[~drop].copy()


def evaluate_ranking(
    df: pd.DataFrame,
    *,
    min_tests: int = 3,
    min_coverage: int = 4,
    seed: int = 0,
    n_boot: int = 1000,
    min_life: float | None = None,
) -> RankingResult:
    """Run full ranking pipeline on a results DataFrame.

    Polygonal-path tests that some method cannot evaluate are left out for every method, so
    that all methods are ranked on the same tests (decision d152, ``subsets.common_scope``).
    When ``min_life`` is set (e.g. ``1e4``), assessed failures with measured life below
    ``min_life`` are excluded from the statistics only (issue #14).
    """
    from multifat.models.references import ranking_hold
    from multifat.report.subsets import common_scope

    # held methods leave every input, not only the printed table (RANKING_HOLD)
    df = df[[ranking_hold(m) is None for m in df["Method"]]]
    df = common_scope(df)[0]
    df = filter_measured_life(df, min_life)
    cell_stats = compute_cell_stats(df, min_tests=min_tests)
    method_ranking = compute_method_ranking(cell_stats, seed=seed, n_boot=n_boot)
    family_selection = select_family_candidates(method_ranking, min_coverage=min_coverage)
    equivalence = find_equivalence_classes(cell_stats)
    stability = leave_one_material_out_stability(
        cell_stats, min_coverage=min_coverage, seed=seed, n_boot=min(n_boot, 500)
    )
    paired = paired_dataset_bootstrap(cell_stats, min_coverage=min_coverage, seed=seed)
    loading_type_stats = compute_loading_type_stats(df)
    life_stats = compute_life_stats(df)
    if not life_stats.empty:
        ranked = set(zip(cell_stats.get("Method", []), cell_stats.get("Material", [])))
        life_stats["in_load_ranking"] = [
            (method, material) in ranked
            for method, material in zip(life_stats["Method"], life_stats["Material"])
        ]

    return RankingResult(
        cell_stats=cell_stats,
        method_ranking=method_ranking,
        family_selection=family_selection,
        equivalence_classes=equivalence,
        lomo_stability=stability,
        paired_bootstrap=paired,
        loading_type_stats=loading_type_stats,
        life_stats=life_stats,
        min_life=None if min_life is None else float(min_life),
    )

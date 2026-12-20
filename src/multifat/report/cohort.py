"""Frozen comparison cohort specification, shared-ID scoring and audit ledger.

Pins the exact Git commit, workbooks, overlays, calibration settings and shared
assessment specimen/observation IDs for a reproducible article comparison snapshot
(backlog item 3, v15 comparison cohort). Within-batch life datasets, within-batch
fatigue-limit datasets and cross-batch transfers are kept strictly separate.
"""

from __future__ import annotations

import datetime
import json
import math
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Sequence

import numpy as np
import pandas as pd

from multifat.eval.endurance import (
    is_axial_reference,
    is_reference,
    is_torsion_reference,
)
from multifat.imp.overlays import overlay_path, sha256_file
from multifat.models.references import (
    DISABLED_METHODS,
    IMPLEMENTATION_REVISION,
    RANKING_HOLD,
)
from multifat.models.registry import param_table
from multifat.report.ranking import (
    LN11,
    PairedBootstrap,
    _life_count,
    _life_view_stats,
    compute_method_ranking,
    paired_dataset_bootstrap,
    select_family_candidates,
)
from multifat.report.subsets import dataset_fingerprint, observation_index

COHORT_SCHEMA_VERSION = "1.0"
REPO_ROOT = Path(__file__).resolve().parents[3]


@dataclass(frozen=True)
class ObservationRecord:
    """Single workbook observation with its deterministic identity and cohort role."""

    specimen_id: str
    observation_id: str
    case_id: str
    test_status: str
    loading_role: str


@dataclass(frozen=True)
class MaterialCohort:
    """Pinned workbook, overlay and shared assessment IDs for one material."""

    material: str
    assessment: str
    validation_level: str
    workbook: str
    workbook_sha256: str
    overlay: str | None
    overlay_sha256: str | None
    dataset_fingerprint: str
    n_total: int
    n_reference_axial: int
    n_reference_torsion: int
    n_out_of_scope_polygon: int
    n_runouts: int
    n_assessed: int
    cohort_status: str
    exclusion_reason: str | None
    assessed_observations: tuple[ObservationRecord, ...]
    excluded_observations: tuple[ObservationRecord, ...]


@dataclass(frozen=True)
class FrozenCohort:
    """Complete frozen comparison cohort manifest."""

    schema_version: str
    cohort_id: str
    created_utc: str
    git_commit: str | None
    implementation_revision: str
    calibration_mode: str
    j2_amplitude: str
    shear_amplitude: str
    exclude_ext: bool
    min_tests: int
    min_coverage: int
    min_ranked_methods: int
    held_methods: dict[str, str]
    under_review_materials: dict[str, str]
    registered_models: tuple[str, ...]
    materials: tuple[MaterialCohort, ...]

    def to_dict(self) -> dict[str, Any]:
        """Serialize the frozen cohort to a JSON-compatible dictionary."""
        return asdict(self)

    def write_json(self, path: Path) -> Path:
        """Write the frozen cohort manifest to ``path`` with stable LF formatting."""
        path.parent.mkdir(parents=True, exist_ok=True)
        text = json.dumps(self.to_dict(), indent=2, sort_keys=False) + "\n"
        path.write_text(text, encoding="utf-8")
        return path

    @classmethod
    def from_json(cls, path: Path) -> FrozenCohort:
        """Load a frozen cohort manifest from ``path``."""
        raw = json.loads(path.read_text(encoding="utf-8"))
        materials = tuple(
            MaterialCohort(
                **{
                    k: v
                    for k, v in m.items()
                    if k not in ("assessed_observations", "excluded_observations")
                },
                assessed_observations=tuple(
                    ObservationRecord(**r) for r in m["assessed_observations"]
                ),
                excluded_observations=tuple(
                    ObservationRecord(**r) for r in m["excluded_observations"]
                ),
            )
            for m in raw["materials"]
        )
        return cls(
            schema_version=raw["schema_version"],
            cohort_id=raw["cohort_id"],
            created_utc=raw["created_utc"],
            git_commit=raw["git_commit"],
            implementation_revision=raw["implementation_revision"],
            calibration_mode=raw["calibration_mode"],
            j2_amplitude=raw["j2_amplitude"],
            shear_amplitude=raw["shear_amplitude"],
            exclude_ext=bool(raw["exclude_ext"]),
            min_tests=int(raw["min_tests"]),
            min_coverage=int(raw["min_coverage"]),
            min_ranked_methods=int(raw["min_ranked_methods"]),
            held_methods=dict(raw["held_methods"]),
            under_review_materials=dict(raw["under_review_materials"]),
            registered_models=tuple(raw["registered_models"]),
            materials=materials,
        )


@dataclass(frozen=True)
class CohortEvaluation:
    """All tables computed strictly from a frozen pipeline snapshot."""

    cohort: FrozenCohort
    cell_stats_life: pd.DataFrame
    cell_stats_limit: pd.DataFrame
    cell_stats_all: pd.DataFrame
    ranking_life: pd.DataFrame
    ranking_limit: pd.DataFrame
    ranking_all: pd.DataFrame
    family_selection_life: pd.DataFrame
    family_selection_limit: pd.DataFrame
    family_selection_all: pd.DataFrame
    paired_life: PairedBootstrap
    paired_limit: PairedBootstrap
    paired_all: PairedBootstrap
    life_diagnostics: pd.DataFrame
    exclusions: pd.DataFrame
    coverage: pd.DataFrame


def _rel_posix(path: Path | None, root: Path = REPO_ROOT) -> str | None:
    if path is None:
        return None
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def _git_head(root: Path = REPO_ROOT) -> str | None:
    proc = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, check=False
    )
    return proc.stdout.strip() or None


def _registered_models() -> tuple[str, ...]:
    return tuple(sorted(name for name, _, _ in param_table() if name not in DISABLED_METHODS))


def _classify_material(
    material: str,
    *,
    min_tests: int = 3,
    under_review: dict[str, str] | None = None,
) -> MaterialCohort:
    """Build the pinned observation roster for one workbook."""
    from multifat.cli import run as runmod

    wb_path = runmod.workbook_path(material)
    ov_path = overlay_path(wb_path)
    data, resolved = runmod.load_material(material)
    block = data[resolved]
    obs_idx = observation_index(block)
    is_life = bool(block["cases"])
    assessment = "fatigue_life" if is_life else "fatigue_limit"
    fp = dataset_fingerprint(block, runouts=not is_life)

    assessed: list[ObservationRecord] = []
    excluded: list[ObservationRecord] = []
    n_ref_ax = n_ref_tor = n_poly = n_runout = 0

    primary_kind = "case" if is_life else "runout"
    primary_cases = block["cases"] if is_life else (block.get("runouts") or {})
    for cid, case in primary_cases.items():
        ident = obs_idx[(primary_kind, int(cid))]
        if "path" in case:
            role = "out_of_scope_polygon"
            n_poly += 1
        elif is_axial_reference(case):
            role = "reference_axial"
            n_ref_ax += 1
        elif is_torsion_reference(case):
            role = "reference_torsion"
            n_ref_tor += 1
        elif is_reference(case):
            role = "reference_axial"
            n_ref_ax += 1
        else:
            role = "assessed"
        rec = ObservationRecord(
            specimen_id=ident["Specimen_id"],
            observation_id=ident["Observation_id"],
            case_id=ident["Case_id"],
            test_status=ident["Test_status"],
            loading_role=role,
        )
        if role == "assessed":
            assessed.append(rec)
        else:
            excluded.append(rec)

    if is_life:
        for cid in block.get("runouts") or {}:
            ident = obs_idx[("runout", int(cid))]
            n_runout += 1
            excluded.append(
                ObservationRecord(
                    specimen_id=ident["Specimen_id"],
                    observation_id=ident["Observation_id"],
                    case_id=ident["Case_id"],
                    test_status=ident["Test_status"],
                    loading_role="runout",
                )
            )

    reason: str | None = None
    if under_review and material in under_review:
        reason = f"under_review: {under_review[material]}"
    elif len(assessed) < min_tests:
        reason = f"insufficient_shared_tests: {len(assessed)} < {min_tests}"
    status = "included" if reason is None else "excluded"

    return MaterialCohort(
        material=material,
        assessment=assessment,
        validation_level="within_batch",
        workbook=_rel_posix(wb_path) or str(wb_path),
        workbook_sha256=sha256_file(wb_path),
        overlay=_rel_posix(ov_path),
        overlay_sha256=sha256_file(ov_path) if ov_path is not None else None,
        dataset_fingerprint=fp,
        n_total=len(primary_cases),
        n_reference_axial=n_ref_ax,
        n_reference_torsion=n_ref_tor,
        n_out_of_scope_polygon=n_poly,
        n_runouts=n_runout,
        n_assessed=len(assessed),
        cohort_status=status,
        exclusion_reason=reason,
        assessed_observations=tuple(assessed),
        excluded_observations=tuple(excluded),
    )


def freeze_cohort(
    materials: Sequence[str],
    *,
    cohort_id: str = "v15",
    calibration_mode: str = "scatter",
    j2_amplitude: str = "mcc",
    shear_amplitude: str = "default",
    exclude_ext: bool = True,
    min_tests: int = 3,
    min_coverage: int = 4,
    min_ranked_methods: int = 2,
    under_review_materials: dict[str, str] | None = None,
    git_commit: str | None = None,
) -> FrozenCohort:
    """Create a deterministic frozen cohort manifest from the current workbooks."""
    under_review = dict(under_review_materials or {})
    mat_cohorts = tuple(
        _classify_material(material, min_tests=min_tests, under_review=under_review)
        for material in materials
    )
    return FrozenCohort(
        schema_version=COHORT_SCHEMA_VERSION,
        cohort_id=cohort_id,
        created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        git_commit=git_commit if git_commit is not None else _git_head(),
        implementation_revision=IMPLEMENTATION_REVISION,
        calibration_mode=calibration_mode,
        j2_amplitude=j2_amplitude,
        shear_amplitude=shear_amplitude,
        exclude_ext=exclude_ext,
        min_tests=min_tests,
        min_coverage=min_coverage,
        min_ranked_methods=min_ranked_methods,
        held_methods=dict(RANKING_HOLD),
        under_review_materials=under_review,
        registered_models=_registered_models(),
        materials=mat_cohorts,
    )


def _cell_row(
    method: str,
    material: str,
    assessment: str,
    errors: np.ndarray,
    *,
    n_inf_pred: int = 0,
    f3: float = float("nan"),
    n_life: int = 0,
    rms_design: float = float("nan"),
) -> dict[str, Any]:
    return {
        "Method": method,
        "Material": material,
        "Assessment": assessment,
        "n": int(errors.size),
        "bias": float(np.mean(errors)),
        "sd": float(np.std(errors, ddof=1)) if errors.size > 1 else 0.0,
        "rms": float(math.sqrt(float(np.mean(errors**2)))),
        "w10": float(np.mean(np.abs(np.expm1(errors)) <= 0.10)),
        "w20": float(np.mean(np.abs(np.expm1(errors)) <= 0.20)),
        "noncons": float(np.mean(errors < -LN11)),
        "n_inf_pred": int(n_inf_pred),
        "f3": float(f3),
        "rms_design": float(rms_design),
        "_errors": errors,
        "n_load": int(errors.size),
        "n_life": int(n_life),
    }


def _add_relative_z(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df.copy()
    out = df.copy()
    med = out.groupby("Material")["rms"].transform("median")
    out["z"] = np.log(out["rms"] / med)
    return out


def _score_life_file(
    path: Path,
    mat_map: dict[str, MaterialCohort],
    cohort: FrozenCohort,
) -> tuple[dict[str, Any] | None, dict[str, Any] | None, dict[str, Any] | None]:
    """Score one fatigue-life result CSV on its pinned shared assessment IDs.

    Returns ``(cell_row, life_diag_row, exclusion_row)``.
    """
    frame = pd.read_csv(path)
    if frame.empty or "Error_load" not in frame or "Flag" not in frame:
        return None, None, None
    method = str(frame["Method"].iloc[0])
    material = str(frame["Material"].iloc[0])
    if cohort.exclude_ext and method.endswith("_ext"):
        return None, None, None
    if method in cohort.held_methods:
        return (
            None,
            None,
            {
                "Material": material,
                "Method": method,
                "Assessment": "fatigue_life",
                "Reason": "ranking_hold",
                "Detail": cohort.held_methods[method],
            },
        )
    if material not in mat_map:
        return None, None, None
    mc = mat_map[material]
    if mc.cohort_status != "included":
        return (
            None,
            None,
            {
                "Material": material,
                "Method": method,
                "Assessment": "fatigue_life",
                "Reason": "material_excluded",
                "Detail": mc.exclusion_reason or "",
            },
        )
    if "Validation_level" in frame:
        levels = {
            str(v)
            for v in frame.loc[
                pd.to_numeric(frame["Flag"], errors="coerce") == 1, "Validation_level"
            ].dropna()
        }
        if "cross_batch" in levels:
            return (
                None,
                None,
                {
                    "Material": material,
                    "Method": method,
                    "Assessment": "fatigue_life",
                    "Reason": "cross_batch_excluded",
                    "Detail": "cross-batch rows kept separate from within-batch ranking",
                },
            )

    pinned_ids = {rec.observation_id for rec in mc.assessed_observations}
    if "Observation_id" not in frame:
        return (
            None,
            None,
            {
                "Material": material,
                "Method": method,
                "Assessment": "fatigue_life",
                "Reason": "missing_observation_id",
                "Detail": "result CSV lacks Observation_id column",
            },
        )

    sub = frame[frame["Observation_id"].isin(pinned_ids)].copy()
    flags = pd.to_numeric(sub["Flag"], errors="coerce")
    assessed_sub = sub[flags == 1]

    # Life diagnostics on every shared assessed failure, regardless of Error_load finiteness
    n_inf, f3 = _life_view_stats(assessed_sub)
    n_life = _life_count(assessed_sub)
    life_diag = {
        "Method": method,
        "Material": material,
        "Assessment": "fatigue_life",
        "n_shared": len(pinned_ids),
        "n_life": n_life,
        "n_inf_pred": n_inf,
        "n_within3": int(round(f3 * n_life)) if n_life and math.isfinite(f3) else 0,
        "f3": f3,
    }

    if len(assessed_sub) < len(pinned_ids):
        missing = len(pinned_ids) - len(assessed_sub)
        return (
            None,
            life_diag,
            {
                "Material": material,
                "Method": method,
                "Assessment": "fatigue_life",
                "Reason": "missing_shared_assessed_ids",
                "Detail": f"scored {len(assessed_sub)}/{len(pinned_ids)} shared IDs ({missing} missing or used as design)",
            },
        )

    err_num = pd.to_numeric(assessed_sub["Error_load"], errors="coerce").to_numpy(dtype=float)
    if not np.isfinite(err_num).all():
        n_bad = int(np.sum(~np.isfinite(err_num)))
        return (
            None,
            life_diag,
            {
                "Material": material,
                "Method": method,
                "Assessment": "fatigue_life",
                "Reason": "nonfinite_error_load",
                "Detail": f"{n_bad}/{len(pinned_ids)} shared IDs have non-finite Error_load",
            },
        )

    design_errs = pd.to_numeric(
        frame.loc[pd.to_numeric(frame["Flag"], errors="coerce") == 0, "Error_load"],
        errors="coerce",
    ).to_numpy(dtype=float)
    design_errs = design_errs[np.isfinite(design_errs)]
    rms_design = float(math.sqrt(float(np.mean(design_errs**2)))) if design_errs.size else np.nan

    cell = _cell_row(
        method,
        material,
        "fatigue_life",
        err_num,
        n_inf_pred=n_inf,
        f3=f3,
        n_life=n_life,
        rms_design=rms_design,
    )
    return cell, life_diag, None


def _score_limit_file(
    path: Path,
    mat_map: dict[str, MaterialCohort],
    cohort: FrozenCohort,
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    """Score one fatigue-limit FI CSV on its pinned shared assessment limit states."""
    frame = pd.read_csv(path)
    if frame.empty or "FI_load" not in frame:
        return None, None
    method = str(frame["Method"].iloc[0])
    material = str(frame["Material"].iloc[0])
    if cohort.exclude_ext and method.endswith("_ext"):
        return None, None
    if method in cohort.held_methods:
        return (
            None,
            {
                "Material": material,
                "Method": method,
                "Assessment": "fatigue_limit",
                "Reason": "ranking_hold",
                "Detail": cohort.held_methods[method],
            },
        )
    if material not in mat_map:
        return None, None
    mc = mat_map[material]
    if mc.cohort_status != "included":
        return (
            None,
            {
                "Material": material,
                "Method": method,
                "Assessment": "fatigue_limit",
                "Reason": "material_excluded",
                "Detail": mc.exclusion_reason or "",
            },
        )

    # Match rows strictly against Observation_id if present, otherwise by pinned specimen roster
    pinned_ids = {rec.observation_id for rec in mc.assessed_observations}
    if "Observation_id" in frame:
        sub = frame[frame["Observation_id"].isin(pinned_ids)]
    else:
        all_specs = [r.specimen_id for r in mc.assessed_observations] + [
            r.specimen_id for r in mc.excluded_observations
        ]
        # Reconstruct exact workbook row order from assessed + excluded counts via Validation_level
        if "Validation_level" in frame:
            sub = frame[frame["Validation_level"] == "within_batch"]
        else:
            if len(frame) != len(all_specs):
                return (
                    None,
                    {
                        "Material": material,
                        "Method": method,
                        "Assessment": "fatigue_limit",
                        "Reason": "row_count_mismatch",
                        "Detail": f"FI rows {len(frame)} != workbook rows {len(all_specs)}",
                    },
                )
            assessed_specs = {r.specimen_id for r in mc.assessed_observations}
            sub = frame[frame["Specimen_id"].fillna("").astype(str).isin(assessed_specs)]

    if len(sub) < mc.n_assessed:
        return (
            None,
            {
                "Material": material,
                "Method": method,
                "Assessment": "fatigue_limit",
                "Reason": "missing_shared_assessed_ids",
                "Detail": f"scored {len(sub)}/{mc.n_assessed} limit states",
            },
        )

    fi = pd.to_numeric(sub["FI_load"], errors="coerce").to_numpy(dtype=float)
    with np.errstate(invalid="ignore"):
        errs = np.log1p(fi)
    if not np.isfinite(errs).all():
        n_bad = int(np.sum(~np.isfinite(errs)))
        return (
            None,
            {
                "Material": material,
                "Method": method,
                "Assessment": "fatigue_limit",
                "Reason": "nonfinite_error_load",
                "Detail": f"{n_bad}/{mc.n_assessed} limit states have non-finite Error_load",
            },
        )
    return _cell_row(method, material, "fatigue_limit", errs), None


def _drop_single_method_materials(
    cell_df: pd.DataFrame,
    min_ranked_methods: int,
    exclusions: list[dict[str, Any]],
) -> pd.DataFrame:
    if cell_df.empty:
        return cell_df
    counts = cell_df.groupby("Material")["Method"].nunique()
    dropped = sorted(counts[counts < min_ranked_methods].index)
    for material in dropped:
        sub = cell_df[cell_df["Material"] == material]
        for _, r in sub.iterrows():
            exclusions.append(
                {
                    "Material": str(material),
                    "Method": str(r["Method"]),
                    "Assessment": str(r["Assessment"]),
                    "Reason": "insufficient_methods_on_material",
                    "Detail": f"only {int(counts[material])} method(s) scored (< {min_ranked_methods})",
                }
            )
    return cell_df[~cell_df["Material"].isin(dropped)].copy()


def score_frozen_cohort(
    results_dir: Path,
    cohort: FrozenCohort,
    *,
    seed: int = 0,
    n_boot: int = 1000,
    paired_n_boot: int = 2000,
) -> CohortEvaluation:
    """Evaluate ranking, paired bootstrap and coverage strictly on a frozen snapshot."""
    mat_map = {mc.material: mc for mc in cohort.materials}
    life_rows: list[dict[str, Any]] = []
    limit_rows: list[dict[str, Any]] = []
    life_diags: list[dict[str, Any]] = []
    exclusions: list[dict[str, Any]] = []

    for path in sorted(results_dir.glob("*.csv")):
        cell, diag, excl = _score_life_file(path, mat_map, cohort)
        if diag is not None:
            life_diags.append(diag)
        if excl is not None:
            exclusions.append(excl)
        if cell is not None:
            life_rows.append(cell)

    fl_dir = results_dir / "FatigueLimit"
    if fl_dir.is_dir():
        for path in sorted(fl_dir.glob("*_FI.csv")):
            cell, excl = _score_limit_file(path, mat_map, cohort)
            if excl is not None:
                exclusions.append(excl)
            if cell is not None:
                limit_rows.append(cell)

    cell_life = _drop_single_method_materials(
        pd.DataFrame(life_rows), cohort.min_ranked_methods, exclusions
    )
    cell_limit = _drop_single_method_materials(
        pd.DataFrame(limit_rows), cohort.min_ranked_methods, exclusions
    )
    cell_life = _add_relative_z(cell_life)
    cell_limit = _add_relative_z(cell_limit)
    frames = [f for f in (cell_life, cell_limit) if not f.empty]
    cell_all = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()

    rank_life = compute_method_ranking(cell_life, seed=seed, n_boot=n_boot)
    rank_limit = compute_method_ranking(cell_limit, seed=seed, n_boot=n_boot)
    rank_all = compute_method_ranking(cell_all, seed=seed, n_boot=n_boot)

    sel_life = select_family_candidates(rank_life, min_coverage=cohort.min_coverage)
    sel_limit = select_family_candidates(rank_limit, min_coverage=cohort.min_coverage)
    sel_all = select_family_candidates(rank_all, min_coverage=cohort.min_coverage)

    paired_life = paired_dataset_bootstrap(
        cell_life, min_coverage=cohort.min_coverage, seed=seed, n_boot=paired_n_boot
    )
    paired_limit = paired_dataset_bootstrap(
        cell_limit, min_coverage=cohort.min_coverage, seed=seed, n_boot=paired_n_boot
    )
    paired_all = paired_dataset_bootstrap(
        cell_all, min_coverage=cohort.min_coverage, seed=seed, n_boot=paired_n_boot
    )

    # Mark in_load_ranking on life diagnostics
    life_diag_df = pd.DataFrame(life_diags)
    if not life_diag_df.empty:
        ranked_pairs = (
            set(zip(cell_life["Method"], cell_life["Material"])) if not cell_life.empty else set()
        )
        life_diag_df["in_load_ranking"] = [
            (method, material) in ranked_pairs
            for method, material in zip(life_diag_df["Method"], life_diag_df["Material"])
        ]
        life_diag_df = life_diag_df.sort_values(["Material", "Method"]).reset_index(drop=True)

    # Per-material coverage summary
    cov_rows: list[dict[str, Any]] = []
    scored_counts: dict[str, int] = {}
    if not cell_all.empty:
        scored_counts = {
            str(m): int(c) for m, c in cell_all.groupby("Material")["Method"].nunique().items()
        }
    for mc in cohort.materials:
        n_scored = scored_counts.get(mc.material, 0)
        in_ranking = mc.cohort_status == "included" and n_scored >= cohort.min_ranked_methods
        cov_rows.append(
            {
                "Material": mc.material,
                "Assessment": mc.assessment,
                "Cohort_status": "ranked" if in_ranking else "excluded",
                "Exclusion_reason": (
                    ""
                    if in_ranking
                    else (
                        mc.exclusion_reason
                        or f"fewer_than_{cohort.min_ranked_methods}_methods_scored ({n_scored})"
                    )
                ),
                "n_total": mc.n_total,
                "n_ref_axial": mc.n_reference_axial,
                "n_ref_torsion": mc.n_reference_torsion,
                "n_out_of_scope_polygon": mc.n_out_of_scope_polygon,
                "n_runouts": mc.n_runouts,
                "n_shared_assessed": mc.n_assessed,
                "n_methods_scored": n_scored,
                "Dataset_fingerprint": mc.dataset_fingerprint,
            }
        )

    excl_df = (
        pd.DataFrame(exclusions)
        .sort_values(["Material", "Method", "Reason"])
        .reset_index(drop=True)
        if exclusions
        else pd.DataFrame(columns=["Material", "Method", "Assessment", "Reason", "Detail"])
    )

    return CohortEvaluation(
        cohort=cohort,
        cell_stats_life=cell_life,
        cell_stats_limit=cell_limit,
        cell_stats_all=cell_all,
        ranking_life=rank_life,
        ranking_limit=rank_limit,
        ranking_all=rank_all,
        family_selection_life=sel_life,
        family_selection_limit=sel_limit,
        family_selection_all=sel_all,
        paired_life=paired_life,
        paired_limit=paired_limit,
        paired_all=paired_all,
        life_diagnostics=life_diag_df,
        exclusions=excl_df,
        coverage=pd.DataFrame(cov_rows),
    )

"""Freeze the v15 comparison cohort and recompute article tables from a pipeline snapshot.

Usage:
    # 1. Run the full pipeline on all ranking materials (on a workstation):
    uv run multifat-pipeline <materials...> --models all --jobs 16 --results-dir <snap_dir>

    # 2. Freeze the v15 cohort, paired bootstrap and article tables from that snapshot:
    uv run python examples/freeze_v15_cohort.py <snap_dir>

    # 3. Verify internal integrity of the committed frozen snapshot:
    uv run python examples/freeze_v15_cohort.py --check
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from examples.build_load_error_ranking import UNDER_REVIEW  # noqa: E402
from examples.homepage_data import RANKING_MATERIALS  # noqa: E402
from examples.style import DATA_DIR  # noqa: E402
from multifat.report.cohort import (  # noqa: E402
    CohortEvaluation,
    FrozenCohort,
    freeze_cohort,
    score_frozen_cohort,
)

DEFAULT_OUT_DIR = DATA_DIR / "v15_cohort"
BATCH_DIR = DATA_DIR / "batch_comparison"


def _canonical_sha256(path: Path) -> str:
    """Canonical LF SHA-256 so Windows and Linux checkouts agree."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _tex_escape(text: str) -> str:
    return (
        str(text)
        .replace("\\", r"\textbackslash{}")
        .replace("_", r"\_")
        .replace("%", r"\%")
        .replace("&", r"\&")
    )


def _fmt_float(val: float, fmt: str = "{:.3f}") -> str:
    return "--" if (val is None or not np.isfinite(val)) else fmt.format(val)


def _render_cohort_datasets_tex(coverage: pd.DataFrame) -> str:
    lines = [
        "% Auto-generated from frozen v15 comparison cohort snapshot.",
        r"\begin{tabular}{llrrrrrrr}",
        r"\toprule",
        r"Material & Kind & Total & Ref.\ ax. & Ref.\ tor. & Poly. & Run-outs & Shared & Methods \\",
        r"\midrule",
    ]
    for _, r in coverage.iterrows():
        kind = "Life" if r["Assessment"] == "fatigue_life" else "Limit"
        status_mark = "" if r["Cohort_status"] == "ranked" else r"$^\dagger$"
        lines.append(
            f"{_tex_escape(r['Material'])}{status_mark} & {kind} & "
            f"{int(r['n_total'])} & {int(r['n_ref_axial'])} & {int(r['n_ref_torsion'])} & "
            f"{int(r['n_out_of_scope_polygon'])} & {int(r['n_runouts'])} & "
            f"{int(r['n_shared_assessed'])} & {int(r['n_methods_scored'])} \\\\"
        )
    lines.extend([r"\bottomrule", r"\end{tabular}", ""])
    return "\n".join(lines)


def _render_ranking_tex(
    ranking: pd.DataFrame,
    paired_se: pd.DataFrame,
    *,
    min_coverage: int = 4,
) -> str:
    if ranking.empty:
        return "% Empty ranking table.\n"
    df = ranking[ranking["K"] >= min_coverage].copy()
    if not paired_se.empty:
        df = df.merge(paired_se[["Method", "SE_dataset"]], on="Method", how="left")
    else:
        df["SE_dataset"] = np.nan
    df = df.sort_values(["Family", "Z"]).reset_index(drop=True)
    lines = [
        "% Auto-generated from frozen v15 comparison cohort snapshot (shared assessment IDs).",
        r"\begin{tabular}{llrrrrrrr}",
        r"\toprule",
        r"Method & Approach & $Z$ & $\mathrm{SE}_{\mathrm{cell}}$ & $\mathrm{SE}_{\mathrm{ds}}$ & $K$ & $\mathrm{RMS}_{\mathrm{med}}$ & $w_{20}$ (\%) & $(p_{\mathrm{in}}, p_{\mathrm{fit}})$ \\",
        r"\midrule",
    ]
    for _, r in df.iterrows():
        w20 = r["w20_med"] * 100.0 if np.isfinite(r["w20_med"]) else np.nan
        lines.append(
            f"{_tex_escape(r['Method'])} & {_tex_escape(r['Family'])} & "
            f"{_fmt_float(r['Z'], '{:+.3f}')} & {_fmt_float(r['SE'])} & "
            f"{_fmt_float(r['SE_dataset'])} & {int(r['K'])} & "
            f"{_fmt_float(r['rms_med'])} & {_fmt_float(w20, '{:.1f}')} & "
            f"({int(r['p_in'])}, {int(r['p_fit'])}) \\\\"
        )
    lines.extend([r"\bottomrule", r"\end{tabular}", ""])
    return "\n".join(lines)


def _render_paired_top_tex(
    ranking: pd.DataFrame,
    paired_pairs: pd.DataFrame,
    *,
    top_n: int = 8,
    min_coverage: int = 4,
) -> str:
    if ranking.empty or paired_pairs.empty:
        return "% Empty paired bootstrap table.\n"
    top_methods = (
        ranking[ranking["K"] >= min_coverage].sort_values("Z").head(top_n)["Method"].tolist()
    )
    sub = paired_pairs[
        paired_pairs["Method_A"].isin(top_methods) & paired_pairs["Method_B"].isin(top_methods)
    ].copy()
    sub = sub.sort_values(["Method_A", "Method_B"]).reset_index(drop=True)
    lines = [
        "% Auto-generated paired dataset bootstrap on top methods (frozen v15 cohort).",
        r"\begin{tabular}{llrrrr}",
        r"\toprule",
        r"Method A & Method B & $\Delta Z$ & $\mathrm{SE}_{\Delta Z}$ & $P(A < B)$ & $K_{\mathrm{shared}}$ \\",
        r"\midrule",
    ]
    for _, r in sub.iterrows():
        lines.append(
            f"{_tex_escape(r['Method_A'])} & {_tex_escape(r['Method_B'])} & "
            f"{_fmt_float(r['dZ'], '{:+.3f}')} & {_fmt_float(r['SE_dZ'])} & "
            f"{_fmt_float(r['P_A_better'], '{:.2f}')} & {int(r['K_shared'])} \\\\"
        )
    lines.extend([r"\bottomrule", r"\end{tabular}", ""])
    return "\n".join(lines)


def _collect_cross_batch(batch_dir: Path = BATCH_DIR) -> pd.DataFrame:
    """Collect separate cross-batch transfer summaries (never pooled with within_batch)."""
    frames: list[pd.DataFrame] = []
    if not batch_dir.is_dir():
        return pd.DataFrame()
    for family_dir in sorted(p for p in batch_dir.iterdir() if p.is_dir()):
        summary = family_dir / "transfer_summary.csv"
        if not summary.is_file():
            continue
        df = pd.read_csv(summary)
        if df.empty:
            continue
        df.insert(0, "Material_family", family_dir.name)
        df.insert(1, "Validation_level", "cross_batch")
        frames.append(df)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def _render_cross_batch_tex(cross_df: pd.DataFrame) -> str:
    if cross_df.empty:
        return "% No cross-batch transfer summary available.\n"
    cols = [c for c in cross_df.columns if c != "Validation_level"]
    align = "l" * min(2, len(cols)) + "r" * max(0, len(cols) - 2)
    header = " & ".join(_tex_escape(c) for c in cols)
    lines = [
        "% Separate cross-batch transfer summary (never pooled into within_batch ranking).",
        rf"\begin{{tabular}}{{{align}}}",
        r"\toprule",
        f"{header} \\\\",
        r"\midrule",
    ]
    for _, r in cross_df.iterrows():
        cells = []
        for c in cols:
            v = r[c]
            if isinstance(v, (float, np.floating)):
                cells.append(_fmt_float(float(v)))
            else:
                cells.append(_tex_escape(str(v)))
        lines.append(" & ".join(cells) + r" \\")
    lines.extend([r"\bottomrule", r"\end{tabular}", ""])
    return "\n".join(lines)


def write_frozen_cohort_outputs(
    ev: CohortEvaluation,
    out_dir: Path,
    *,
    batch_dir: Path = BATCH_DIR,
) -> Path:
    """Write manifest, CSVs, paired bootstrap, LaTeX tables and artifact hashes."""
    out_dir.mkdir(parents=True, exist_ok=True)
    tables_dir = out_dir / "tables"
    tables_dir.mkdir(parents=True, exist_ok=True)

    written: list[Path] = []
    manifest_path = ev.cohort.write_json(out_dir / "cohort_manifest.json")
    written.append(manifest_path)

    def _save_csv(df: pd.DataFrame, name: str) -> None:
        target = out_dir / name
        clean = df.drop(columns=["_errors"]) if "_errors" in df.columns else df
        clean.to_csv(target, index=False, float_format="%.6g", lineterminator="\n")
        written.append(target)

    _save_csv(ev.coverage, "cohort_coverage.csv")
    _save_csv(ev.exclusions, "cohort_exclusions.csv")
    _save_csv(ev.cell_stats_all, "cell_stats_all.csv")
    _save_csv(ev.ranking_life, "ranking_life.csv")
    _save_csv(ev.ranking_limit, "ranking_limit.csv")
    _save_csv(ev.ranking_all, "ranking_all.csv")
    _save_csv(ev.family_selection_life, "family_selection_life.csv")
    _save_csv(ev.family_selection_limit, "family_selection_limit.csv")
    _save_csv(ev.family_selection_all, "family_selection_all.csv")
    _save_csv(ev.paired_life.se, "paired_se_life.csv")
    _save_csv(ev.paired_life.pairs, "paired_pairs_life.csv")
    _save_csv(ev.paired_limit.se, "paired_se_limit.csv")
    _save_csv(ev.paired_limit.pairs, "paired_pairs_limit.csv")
    _save_csv(ev.paired_all.se, "paired_se_all.csv")
    _save_csv(ev.paired_all.pairs, "paired_pairs_all.csv")
    _save_csv(ev.life_diagnostics, "life_diagnostics.csv")

    cross_df = _collect_cross_batch(batch_dir)
    _save_csv(cross_df, "cross_batch_summary.csv")

    tex_files = {
        "table_cohort_datasets.tex": _render_cohort_datasets_tex(ev.coverage),
        "table_ranking_life.tex": _render_ranking_tex(
            ev.ranking_life, ev.paired_life.se, min_coverage=ev.cohort.min_coverage
        ),
        "table_ranking_limit.tex": _render_ranking_tex(
            ev.ranking_limit, ev.paired_limit.se, min_coverage=ev.cohort.min_coverage
        ),
        "table_ranking_all.tex": _render_ranking_tex(
            ev.ranking_all, ev.paired_all.se, min_coverage=ev.cohort.min_coverage
        ),
        "table_paired_top_life.tex": _render_paired_top_tex(
            ev.ranking_life, ev.paired_life.pairs, min_coverage=ev.cohort.min_coverage
        ),
        "table_paired_top_all.tex": _render_paired_top_tex(
            ev.ranking_all, ev.paired_all.pairs, min_coverage=ev.cohort.min_coverage
        ),
        "table_cross_batch.tex": _render_cross_batch_tex(cross_df),
    }
    for fname, content in tex_files.items():
        tpath = tables_dir / fname
        tpath.write_text(content, encoding="utf-8", newline="\n")
        written.append(tpath)

    hashes = {
        "cohort_id": ev.cohort.cohort_id,
        "git_commit": ev.cohort.git_commit,
        "implementation_revision": ev.cohort.implementation_revision,
        "files": {
            p.relative_to(out_dir).as_posix(): _canonical_sha256(p)
            for p in sorted(written, key=lambda x: x.relative_to(out_dir).as_posix())
        },
    }
    hash_path = out_dir / "artifact_hashes.json"
    hash_path.write_text(json.dumps(hashes, indent=2) + "\n", encoding="utf-8", newline="\n")
    return hash_path


def check_frozen_cohort(out_dir: Path = DEFAULT_OUT_DIR) -> list[str]:
    """Verify internal integrity of a frozen cohort directory."""
    problems: list[str] = []
    manifest_path = out_dir / "cohort_manifest.json"
    hash_path = out_dir / "artifact_hashes.json"
    if not manifest_path.is_file():
        return [f"missing {manifest_path}"]
    if not hash_path.is_file():
        return [f"missing {hash_path}"]

    cohort = FrozenCohort.from_json(manifest_path)
    hashes = json.loads(hash_path.read_text(encoding="utf-8"))
    if hashes.get("cohort_id") != cohort.cohort_id:
        problems.append("cohort_id mismatch between manifest and artifact_hashes.json")
    for rel, expected_sha in sorted((hashes.get("files") or {}).items()):
        target = out_dir / rel
        if not target.is_file():
            problems.append(f"missing artifact: {rel}")
        elif _canonical_sha256(target) != expected_sha:
            problems.append(f"sha256 mismatch: {rel}")
    return problems


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("results_dir", type=Path, nargs="?", help="frozen pipeline output dir")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help=f"output directory (default: {DEFAULT_OUT_DIR})",
    )
    parser.add_argument("--cohort-id", default="v15", help="cohort identifier (default: v15)")
    parser.add_argument(
        "--calibration-mode",
        default="scatter",
        choices=("scatter", "author"),
        help="calibration mode pinned in the manifest (default: scatter)",
    )
    parser.add_argument("--seed", type=int, default=0, help="bootstrap seed (default: 0)")
    parser.add_argument("--n-boot", type=int, default=1000, help="cell bootstrap draws")
    parser.add_argument("--paired-n-boot", type=int, default=2000, help="paired bootstrap draws")
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify internal integrity of committed frozen cohort artifacts",
    )
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    if args.check:
        problems = check_frozen_cohort(args.out_dir)
        for problem in problems:
            print(problem)
        if problems:
            raise SystemExit(f"frozen cohort integrity check failed ({len(problems)} issue(s))")
        print(f"frozen cohort at {args.out_dir} is intact")
        return
    if args.results_dir is None:
        build_parser().error("results_dir is required unless --check is passed")

    cohort = freeze_cohort(
        RANKING_MATERIALS,
        cohort_id=args.cohort_id,
        calibration_mode=args.calibration_mode,
        under_review_materials=UNDER_REVIEW,
    )
    ev = score_frozen_cohort(
        args.results_dir,
        cohort,
        seed=args.seed,
        n_boot=args.n_boot,
        paired_n_boot=args.paired_n_boot,
    )
    hash_path = write_frozen_cohort_outputs(ev, args.out_dir)
    n_ranked_mats = int((ev.coverage["Cohort_status"] == "ranked").sum())
    print(
        f"Frozen cohort '{cohort.cohort_id}' written to {args.out_dir} "
        f"({n_ranked_mats}/{len(ev.coverage)} materials ranked, "
        f"{len(ev.cell_stats_all)} cells, {len(ev.exclusions)} exclusions; "
        f"hashes: {hash_path.name})"
    )


if __name__ == "__main__":
    main()

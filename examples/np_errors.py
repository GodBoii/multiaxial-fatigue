"""Load error of every criterion against the non-proportionality of the test (phase 4).

Each assessed test of a pipeline run is described by the path measures of its elastic strain
history (``multifat.history.np_factor``): the factor f_NP of Itoh et al. (1995) and the rotation
factor F of Kanazawa et al. (1979). The load-equivalent error e = Error_load = ln(1/s*) of every
base method (no ``_ext`` variants) is joined to the test through its Observation_id (failures,
Flag 1) or, for a fatigue-limit dataset, through the order of the limit states (as
``build_load_error_ranking.py``; the pure R = -1 axial and torsion references left out). The
errors are summarised per approach class and per method in classes of f_NP:

- ``proportional``: f_NP < 0.01 (uniaxial, torsion and in-phase combined tests);
- ``moderate``: 0.01 <= f_NP < 0.5;
- ``strong``: f_NP >= 0.5 (e.g. 90 deg out-of-phase axial-torsion near lambda = 0.6).

A criterion that handles non-proportionality as well as proportionality keeps its bias and RMS
across the classes. The strains are the elastic strains of the workbook E and nu, so f_NP and F
describe the path of the elastic strain, not of a plastic one (high-cycle tests).

    uv run multifat-pipeline Experimental_Data/*.xlsx --models all --jobs 4 --results-dir <tmp>
    uv run python examples/np_errors.py <tmp>      # writes the CSV, manifest and figure
    uv run python examples/np_errors.py --check    # committed CSV current for models and data?

Outputs: ``examples/data/np_sensitivity/np_errors.csv`` (with a manifest) and
``docs/images/np_errors.png``.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from examples.build_load_error_ranking import UNDER_REVIEW, is_reference  # noqa: E402
from examples.homepage_data import check_manifest, write_manifest  # noqa: E402
from examples.style import DOCS_IMG_DIR, apply_academic_style  # noqa: E402
from multifat.history.np_factor import itoh_np_factor, kanazawa_rotation_factor  # noqa: E402
from multifat.history.proportionality import proportionality  # noqa: E402
from multifat.models.taxonomy import approach_label  # noqa: E402
from multifat.report.subsets import observation_index  # noqa: E402

OUT = REPO_ROOT / "examples" / "data" / "np_sensitivity" / "np_errors.csv"
FIGURE = DOCS_IMG_DIR / "np_errors.png"
N_TIME = 360  # samples of one period for the path measures
CLASSES = (("proportional", 0.0, 0.01), ("moderate", 0.01, 0.5), ("strong", 0.5, np.inf))
MIN_TESTS = 3  # a cell with fewer assessed tests is not reported


def _history(harmonics: dict, prefix: str) -> np.ndarray:
    """Tensor history X_mean + X_sin sin wt + X_cos cos wt over one period, (N_TIME, 3, 3)."""
    wt = np.linspace(0.0, 2.0 * np.pi, N_TIME, endpoint=False)
    return (
        np.asarray(harmonics[f"{prefix}_mean"])[None]
        + np.sin(wt)[:, None, None] * np.asarray(harmonics[f"{prefix}_sin"])[None]
        + np.cos(wt)[:, None, None] * np.asarray(harmonics[f"{prefix}_cos"])[None]
    )


def _polygon_history(path: dict) -> np.ndarray | None:
    """Strain history of a closed polygonal path sampled uniformly in time, or None.

    The factors are time integrals: without vertex times the timing of a polygon is not defined,
    so such a test is left out (d153).
    """
    if path.get("time") is None or path.get("period") is None:
        return None
    t = np.append(np.asarray(path["time"], float), float(path["period"]))
    E = np.asarray(path["E"], float)
    E = np.concatenate([E, E[:1]])
    ts = np.linspace(0.0, float(path["period"]), N_TIME, endpoint=False)
    flat = np.stack([np.interp(ts, t, E[:, i, j]) for i in range(3) for j in range(3)], axis=1)
    return flat.reshape(N_TIME, 3, 3)


def case_measures(case: dict) -> tuple[float, float]:
    """(f_NP, F) of an imported case: harmonic, or polygonal path with vertex times (d153)."""
    if "path" not in case:
        return path_measures(case["harmonics"])
    E = _polygon_history(case["path"])
    if E is None or not np.all(np.isfinite(E)):
        return np.nan, np.nan
    return itoh_np_factor(E).f_np, kanazawa_rotation_factor(E)


def path_measures(harmonics: dict) -> tuple[float, float]:
    """(f_NP, F) of the elastic strain history E_mean + E_sin sin wt + E_cos cos wt.

    Without E and nu (strains not finite) a proportional stress path gives (0, 0), exactly for
    any elastic constants; a non-proportional one gives NaN and the test is left out.
    """
    E = _history(harmonics, "E")
    if not np.all(np.isfinite(E)):
        S = _history(harmonics, "S")
        return (0.0, 0.0) if proportionality(S).proportional else (np.nan, np.nan)
    return itoh_np_factor(E).f_np, kanazawa_rotation_factor(E)


def np_class(f_np: float) -> str:
    """Class of the non-proportionality factor."""
    return next(name for name, lo, hi in CLASSES if lo <= f_np < hi)


def _block(material: str) -> dict:
    from multifat.cli import run as runmod

    data, resolved = runmod.load_material(material)
    return data[resolved]


def tests(results_dir: Path) -> pd.DataFrame:
    """One row per (method, assessed test): Error_load, f_NP, F and the path class."""
    rows, blocks, measures = [], {}, {}

    def described(material: str):
        if material not in blocks:
            block = _block(material)
            index = observation_index(block)
            by_obs = {}
            for (kind, cid), ident in index.items():
                entries = block["cases"] if kind == "case" else block["runouts"]
                by_obs[ident["Observation_id"]] = case_measures(entries[cid])
            limits = [
                (is_reference(c), case_measures(c)) for c in (block.get("runouts") or {}).values()
            ]
            blocks[material], measures[material] = by_obs, limits
        return blocks[material], measures[material]

    from multifat.models.references import ranking_hold
    from multifat.report.subsets import out_of_scope_observations

    life_csvs = [
        p
        for p in sorted(results_dir.rglob("*.csv"))
        if p.parent.name != "FatigueLimit"
        and "Comparison" not in p.parts
        and not p.name.startswith(("_", "comparison"))
    ]
    skipped = out_of_scope_observations(life_csvs)
    for path in life_csvs:
        frame = pd.read_csv(path)
        if not {"Error_load", "Flag", "Observation_id", "Method", "Material"} <= set(frame):
            continue
        method = str(frame["Method"].iloc[0])
        if method.endswith("_ext") or ranking_hold(method) is not None:
            continue  # held methods stay out of the comparisons (RANKING_HOLD)
        material = str(frame["Material"].iloc[0])
        if "_from_" in material:  # cross-batch transfer runs (issue #71) are not assessed here
            continue
        by_obs, _ = described(material)
        assessed = frame[frame["Flag"] == 1]
        # polygonal-path tests some method cannot evaluate leave every method (d152)
        assessed = assessed[~assessed["Observation_id"].isin(skipped.get(material, ()))]
        for obs, err in zip(assessed["Observation_id"], assessed["Error_load"]):
            if np.isfinite(err) and obs in by_obs:
                f_np, F = by_obs[obs]
                rows.append(("fatigue_life", material, method, float(err), f_np, F))
    for path in sorted(results_dir.rglob("FatigueLimit/*_FI.csv")):
        frame = pd.read_csv(path)
        if frame.empty:
            continue
        material, method = str(frame["Material"].iloc[0]), str(frame["Method"].iloc[0])
        if method.endswith("_ext") or material in UNDER_REVIEW or ranking_hold(method):
            continue
        _, limits = described(material)
        if len(limits) != len(frame):
            raise ValueError(f"{path.name}: rows do not match the limit states of the workbook")
        errors = np.log1p(pd.to_numeric(frame["FI_load"], errors="coerce").to_numpy(float))
        for (reference, (f_np, F)), err in zip(limits, errors):
            if not reference and np.isfinite(err):
                rows.append(("fatigue_limit", material, method, float(err), f_np, F))
    df = pd.DataFrame(rows, columns=["assessment", "material", "method", "error", "f_np", "F"])
    df = df[np.isfinite(df["f_np"])]  # non-proportional tests of a workbook without E and nu
    df["np_class"] = df["f_np"].map(np_class)
    df["approach"] = df["method"].map(approach_label)
    return df


def summary(df: pd.DataFrame) -> pd.DataFrame:
    """n, bias, SD and RMS of the load error per approach (and per method) and f_NP class."""

    def stats(g):
        e = g["error"].to_numpy(float)
        return pd.Series(
            {
                "n": e.size,
                "n_materials": g["material"].nunique() if "material" in g else 1,
                "bias": e.mean(),
                "sd": e.std(ddof=1) if e.size > 1 else np.nan,
                "rms": np.sqrt(np.mean(e**2)),
                "f_np_median": g["f_np"].median(),
                "F_median": g["F"].median(),
            }
        )

    keys = ["assessment", "np_class"]
    parts = []
    levels = (
        ("approach", ["approach"]),
        ("approach_material", ["approach", "material"]),
        ("method", ["approach", "method"]),
    )
    for level, extra in levels:
        cell = df.groupby(keys[:1] + extra + keys[1:]).apply(stats, include_groups=False)
        cell = cell.reset_index()
        cell.insert(0, "level", level)
        parts.append(cell)
    out = pd.concat(parts, ignore_index=True)
    out = out[out["n"] >= MIN_TESTS]
    order = {name: i for i, (name, _, _) in enumerate(CLASSES)}
    out["_k"] = out["np_class"].map(order)
    cols = ["level", "assessment", "approach", "material", "method", "np_class"]
    out = out.sort_values(cols[:5] + ["_k"], na_position="first").drop(columns="_k")
    out = out.reindex(
        columns=cols + ["n", "n_materials", "bias", "sd", "rms", "f_np_median", "F_median"]
    )
    return pd.concat([out, contrast(out)], ignore_index=True)


def contrast(cells: pd.DataFrame) -> pd.DataFrame:
    """Within-material contrast strong - proportional, averaged over the materials with both.

    The classes hold different materials, so a difference between pooled classes would mix the
    path with the material. Per approach: the median over materials of bias(strong) -
    bias(proportional) (column bias) and of RMS(strong) / RMS(proportional) (column rms); sd is
    the standard deviation of the bias shift over the materials.
    """
    m = cells[cells["level"] == "approach_material"]
    rows = []
    for (assessment, approach), g in m.groupby(["assessment", "approach"]):
        wide = g.pivot(index="material", columns="np_class", values=["bias", "rms", "n"])
        if not {"strong", "proportional"} <= set(wide["bias"].columns):
            continue
        wide = wide.dropna(subset=[("bias", "strong"), ("bias", "proportional")])
        if wide.empty:
            continue
        d_bias = wide[("bias", "strong")] - wide[("bias", "proportional")]
        r_rms = wide[("rms", "strong")] / wide[("rms", "proportional")]
        rows.append(
            {
                "level": "contrast",
                "assessment": assessment,
                "approach": approach,
                "material": ";".join(wide.index),
                "np_class": "strong-proportional",
                "n": float(wide[("n", "strong")].sum() + wide[("n", "proportional")].sum()),
                "n_materials": len(wide),
                "bias": float(d_bias.median()),
                "sd": float(d_bias.std(ddof=1)) if len(wide) > 1 else np.nan,
                "rms": float(r_rms.median()),
            }
        )
    return pd.DataFrame(rows)


def plot(table: pd.DataFrame, out: Path = FIGURE) -> Path:
    """Within-material contrast strong - proportional per approach: RMS ratio and bias shift."""
    apply_academic_style()
    cells = table[table["level"] == "approach_material"]
    fig, axes = plt.subplots(2, 2, figsize=(7.6, 5.2), sharex=True)
    approaches = sorted(cells["approach"].dropna().unique())
    for col, assessment in enumerate(("fatigue_life", "fatigue_limit")):
        part = cells[cells["assessment"] == assessment]
        for k, approach in enumerate(approaches):
            g = part[part["approach"] == approach].pivot(
                index="material", columns="np_class", values=["bias", "rms"]
            )
            if not {"strong", "proportional"} <= set(g["bias"].columns):
                continue
            g = g.dropna(subset=[("bias", "strong"), ("bias", "proportional")])
            ratio = (g[("rms", "strong")] / g[("rms", "proportional")]).to_numpy()
            shift = (g[("bias", "strong")] - g[("bias", "proportional")]).to_numpy()
            x = np.full(ratio.size, k) + np.linspace(-0.12, 0.12, ratio.size)
            for row, values in ((0, ratio), (1, shift)):
                ax = axes[row, col]
                ax.plot(x, values, "o", mfc="white", color="0.45", ms=4)
                ax.plot([k - 0.25, k + 0.25], [np.median(values)] * 2, color="#1B365D", lw=2.0)
        axes[0, col].axhline(1.0, color="0.4", lw=0.8)
        axes[0, col].set_yscale("log")
        axes[0, col].set_yticks([0.5, 1.0, 2.0, 4.0], ["0.5", "1", "2", "4"])
        axes[0, col].minorticks_off()
        axes[1, col].axhline(0.0, color="0.4", lw=0.8)
        axes[0, col].set_title("assessed failures" if col == 0 else "limit states", fontsize=9)
        axes[1, col].set_xticks(range(len(approaches)), approaches, fontsize=8)
    axes[0, 0].set_ylabel("RMS ratio")
    axes[1, 0].set_ylabel("bias shift")
    fig.text(
        0.5,
        0.005,
        "strong vs proportional tests of the same dataset: RMS ratio and bias shift of "
        "e = ln(1/s*); one dot per dataset, bar: median",
        ha="center",
        fontsize=8,
    )
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(out, dpi=220)
    plt.close(fig)
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("results_dir", nargs="?", type=Path)
    parser.add_argument("--check", action="store_true", help="check committed CSV and manifest")
    args = parser.parse_args(argv)
    if args.check:
        committed = pd.read_csv(OUT)
        materials = str(committed["materials"].dropna().iloc[0]).split(";")
        problems = check_manifest(OUT, materials)
        print("\n".join(problems) or f"{OUT.relative_to(REPO_ROOT)} is current")
        return 1 if problems else 0
    if args.results_dir is None:
        parser.error("results_dir is required unless --check")
    df = tests(args.results_dir)
    table = summary(df)
    materials = sorted(df["material"].unique())
    table["materials"] = pd.Series(
        [";".join(materials)] + [np.nan] * (len(table) - 1), index=table.index
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUT, index=False, float_format="%.6g")
    write_manifest(OUT, materials, sorted(df["method"].unique()))
    print(f"{OUT.relative_to(REPO_ROOT)}: {len(df)} assessed tests, {len(table)} cells")
    print(plot(table).relative_to(REPO_ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""MCC against MCE sqrt(J2,a) for CROSSLAND and SINES on every benchmark dataset (F1).

The two rules of ``multifat.eval.j2_amplitude_option`` coincide on proportional paths, so they can
only differ on non-proportional tests. Each assessed test of two pipeline runs, one with the
default rule (MCC, the hypersphere of Papadopoulos et al. 1997) and one with
``--j2-amplitude mce`` (the minimum circumscribed ellipsoid of Papuga, Cízová & Karolczuk 2021,
Eq. 57), is described as in ``examples/np_errors.py``:
- the load-equivalent error e = ln(1/s*) (failures, Flag 1) or ln(1 + FI_load) (limit states,
  the pure R = -1 references left out);
- the factor f_NP of Itoh et al. (1995) and its class (proportional f_NP < 0.01, moderate,
  strong f_NP >= 0.5).
Per method, assessment and class the table gives n, bias, SD and RMS of e under each rule, pooled
and per dataset.

    uv run multifat-pipeline Experimental_Data/*.xlsx --models CROSSLAND,SINES --results-dir <mcc>
    uv run multifat-pipeline Experimental_Data/*.xlsx --models CROSSLAND,SINES \\
        --j2-amplitude mce --results-dir <mce>
    uv run python examples/j2_amplitude_comparison.py <mcc> <mce>
    uv run python examples/j2_amplitude_comparison.py --check

Outputs: ``examples/data/j2_amplitude/j2_amplitude.csv`` (with a manifest) and
``docs/images/j2_amplitude.png``.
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

from examples.homepage_data import check_manifest, write_manifest  # noqa: E402
from examples.np_errors import CLASSES, tests  # noqa: E402
from examples.style import DOCS_IMG_DIR, apply_academic_style  # noqa: E402

OUT = REPO_ROOT / "examples" / "data" / "j2_amplitude" / "j2_amplitude.csv"
FIGURE = DOCS_IMG_DIR / "j2_amplitude.png"
METHODS = ("CROSSLAND", "SINES")
RULES = ("mcc", "mce")
MIN_TESTS = 3


def load(mcc_dir: Path, mce_dir: Path) -> pd.DataFrame:
    """Assessed tests of the two runs, with the rule and the base method name."""
    parts = []
    for rule, folder in zip(RULES, (mcc_dir, mce_dir)):
        df = tests(folder)
        df["method"] = df["method"].str.replace(r"\.j2_\w+$", "", regex=True)
        df = df[df["method"].isin(METHODS)].assign(rule=rule)
        parts.append(df)
    out = pd.concat(parts, ignore_index=True)
    # the same tests under both rules, nothing else
    keys = ["assessment", "material", "method"]
    n = out.groupby(keys + ["rule"]).size().unstack("rule")
    if not (n["mcc"] == n["mce"]).all():
        raise ValueError(f"the two runs assess different tests:\n{n[n['mcc'] != n['mce']]}")
    return out


def summary(df: pd.DataFrame) -> pd.DataFrame:
    """n, bias, SD, RMS per method, assessment, f_NP class and rule; pooled and per dataset."""

    def stats(g):
        e = g["error"].to_numpy(float)
        return pd.Series(
            {
                "n": e.size,
                "n_materials": g["material"].nunique() if "material" in g else 1,
                "bias": e.mean(),
                "sd": e.std(ddof=1) if e.size > 1 else np.nan,
                "rms": np.sqrt(np.mean(e**2)),
            }
        )

    parts = []
    for level, extra in (("pooled", []), ("material", ["material"])):
        keys = ["method", "assessment"] + extra + ["np_class", "rule"]
        cell = df.groupby(keys).apply(stats, include_groups=False).reset_index()
        cell.insert(0, "level", level)
        parts.append(cell)
    out = pd.concat(parts, ignore_index=True)
    out = out[out["n"] >= MIN_TESTS]
    order = {name: i for i, (name, _, _) in enumerate(CLASSES)}
    out["_k"] = out["np_class"].map(order)
    cols = ["level", "method", "assessment", "material", "np_class", "rule"]
    out = out.reindex(columns=cols + ["n", "n_materials", "bias", "sd", "rms", "_k"])
    out = out.sort_values(["level", "method", "assessment", "material", "_k", "rule"])
    return out.drop(columns="_k").reset_index(drop=True)


def plot(table: pd.DataFrame, out: Path = FIGURE) -> Path:
    """Bias and RMS of the strongly non-proportional tests per dataset, MCC against MCE."""
    apply_academic_style()
    cells = table[(table["level"] == "material") & (table["np_class"] == "strong")]
    fig, axes = plt.subplots(2, 2, figsize=(7.4, 5.0), sharey="row")
    colours = {"fatigue_life": "#1B365D", "fatigue_limit": "#C8343B"}
    for col, method in enumerate(METHODS):
        part = cells[cells["method"] == method]
        for assessment, colour in colours.items():
            wide = part[part["assessment"] == assessment].pivot(
                index="material", columns="rule", values=["bias", "rms"]
            )
            if wide.empty:
                continue
            for row, stat in enumerate(("bias", "rms")):
                ax = axes[row, col]
                for material, (a, b) in wide[stat][list(RULES)].iterrows():
                    ax.plot([0, 1], [a, b], color=colour, alpha=0.55, lw=1.0)
                    ax.plot([0, 1], [a, b], "o", color=colour, ms=3.5, mfc="white")
                ax.plot([-0.12, 0.12], [wide[stat]["mcc"].median()] * 2, color=colour, lw=2.4)
                ax.plot([0.88, 1.12], [wide[stat]["mce"].median()] * 2, color=colour, lw=2.4)
        axes[0, col].set_title(method, fontsize=9)
        axes[0, col].axhline(0.0, color="0.4", lw=0.8)
        for ax in axes[:, col]:
            ax.set_xticks([0, 1], ["MCC", "MCE"])
            ax.set_xlim(-0.4, 1.4)
    axes[0, 0].set_ylabel("bias of e (< 0: non-cons.)")
    axes[1, 0].set_ylabel("RMS of e")
    for assessment, colour in colours.items():
        axes[0, 1].plot(
            [], [], color=colour, label=assessment.replace("_", " ").replace("fatigue ", "")
        )
    axes[0, 1].legend(fontsize=7, frameon=False, title="per dataset", title_fontsize=7)
    fig.text(
        0.5,
        0.005,
        "strongly non-proportional tests (f_NP >= 0.5); bars: median over the datasets",
        ha="center",
        fontsize=8,
    )
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=220)
    plt.close(fig)
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("mcc_dir", nargs="?", type=Path)
    parser.add_argument("mce_dir", nargs="?", type=Path)
    parser.add_argument("--check", action="store_true", help="check committed CSV and manifest")
    args = parser.parse_args(argv)
    if args.check:
        committed = pd.read_csv(OUT)
        materials = str(committed["materials"].dropna().iloc[0]).split(";")
        problems = check_manifest(OUT, materials)
        print("\n".join(problems) or f"{OUT.relative_to(REPO_ROOT)} is current")
        return 1 if problems else 0
    if args.mcc_dir is None or args.mce_dir is None:
        parser.error("mcc_dir and mce_dir are required unless --check")
    df = load(args.mcc_dir, args.mce_dir)
    table = summary(df)
    materials = sorted(df["material"].unique())
    table["materials"] = pd.Series(
        [";".join(materials)] + [np.nan] * (len(table) - 1), index=table.index
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUT, index=False, float_format="%.6g")
    write_manifest(OUT, materials, list(METHODS))
    print(f"{OUT.relative_to(REPO_ROOT)}: {len(df)} assessed tests x rules, {len(table)} cells")
    print(plot(table).relative_to(REPO_ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

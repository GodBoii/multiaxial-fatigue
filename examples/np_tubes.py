"""Out-of-phase sensitivity eta_NP on thin-walled tubes only, with small solid specimens apart.

Idea of J. Papuga (personal communication, December 2026): the effect of non-proportional loading
on crack nucleation is best read on specimens without a stress gradient, i.e. thin-walled tubes,
where the whole wall is near the peak stress; very small solid specimens may also be dominated by
nucleation and are reported as a separate group (in torsion they keep the gradient chi = 2/d).
The specimen geometry and the evidence for it are in
``examples/data/np_sensitivity/specimens.json``.

For every dataset of that file, eta_NP = sigma_vM,a(delta) / sigma_vM,a(0) at equal life
(``multifat.eval.np_sensitivity``) is computed:

- finite life: with parallel Basquin lines (``method="common_slope"``, the main value, valid at
  every life) and, where its rules allow it, with separate lines at N_ref = 1e6
  (``method="n_ref"``);
- fatigue limits: the ratio of the mean limits;
- each twice: shear stress at the outer surface (as supplied) and at the mean radius
  (tau x r_m / r_o), to measure the effect of the unstated reference radius.

Outputs: ``examples/data/np_sensitivity/np_tubes.csv`` and ``docs/images/np_tubes.png``. ``check``
(run by ``tests/test_np_tubes.py``) fails when the committed CSV no longer matches:

    uv run python examples/np_tubes.py run
    uv run python examples/np_tubes.py check
"""

from __future__ import annotations

import argparse
import json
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

from examples.style import DOCS_IMG_DIR, apply_academic_style  # noqa: E402
from multifat.eval.np_sensitivity import np_sensitivity  # noqa: E402
from multifat.imp.experimental_data import load_material_workbook  # noqa: E402

WORKBOOKS = REPO_ROOT / "Experimental_Data"
OUT_DIR = REPO_ROOT / "examples" / "data" / "np_sensitivity"
SPECIMENS = OUT_DIR / "specimens.json"
CSV = OUT_DIR / "np_tubes.csv"
FIGURE = DOCS_IMG_DIR / "np_tubes.png"
GROUP_LABEL = {"thin_tube": "thin-walled tube", "small_solid": "small solid (nucleation?)"}
COLUMNS = [
    "material", "group", "D_o_mm", "D_i_mm", "t_over_rm", "shear_radius", "tau_scale", "method",
    "kind", "mean_ax", "mean_tor", "N_lim", "N_ref", "lam", "lam_IP", "delta", "n_IP", "n_OP",
    "sigma_vM_a_IP", "sigma_vM_a_OP", "eta_NP", "eta_low", "eta_high", "n_boot_valid", "b_common",
    "p_slope", "eta_overlap", "N_overlap", "status", "reason",
]  # fmt: skip


def specimens() -> dict:
    return json.loads(SPECIMENS.read_text(encoding="utf-8"))["datasets"]


def geometry(spec: dict) -> dict:
    """Wall ratio t / r_m and the factor r_m / r_o that moves tau to the mean radius."""
    D_o, D_i = spec["D_o_mm"], spec["D_i_mm"]
    if D_i <= 0.0:
        return {"t_over_rm": np.nan, "mean_radius_scale": None}
    t, r_m = (D_o - D_i) / 2.0, (D_o + D_i) / 4.0
    return {"t_over_rm": t / r_m, "mean_radius_scale": (D_o + D_i) / (2.0 * D_o)}


def blocks() -> dict:
    """Imported material blocks of the datasets in specimens.json, by material name."""
    wanted = set(specimens())
    out = {}
    for path in sorted(WORKBOOKS.glob("*.xlsx")):
        for name, block in load_material_workbook(path).items():
            if name in wanted:
                out[name] = block
    missing = wanted - set(out)
    if missing:
        raise FileNotFoundError(f"no workbook for {sorted(missing)}")
    return out


def table() -> pd.DataFrame:
    rows = []
    data = blocks()
    for name, spec in specimens().items():
        geo = geometry(spec)
        radii = [("outer", 1.0)]
        if geo["mean_radius_scale"] is not None:
            radii.append(("mean", geo["mean_radius_scale"]))
        for radius, scale in radii:
            for method in ("common_slope", "n_ref"):
                for row in np_sensitivity(data[name], method=method, tau_scale=scale):
                    if row["kind"] == "fatigue_limit" and method == "n_ref":
                        continue  # limits do not depend on the finite-life method
                    rows.append(
                        {
                            "material": name,
                            "group": spec["group"],
                            "D_o_mm": spec["D_o_mm"],
                            "D_i_mm": spec["D_i_mm"],
                            "t_over_rm": geo["t_over_rm"],
                            "shear_radius": radius,
                            "tau_scale": scale,
                            "method": method if row["kind"] == "finite_life" else "limits",
                        }
                        | row
                    )
    df = pd.DataFrame(rows).reindex(columns=COLUMNS)
    return df.sort_values(
        ["group", "material", "shear_radius", "method", "kind", "mean_ax", "lam", "delta"],
        kind="stable",
    )


def main_rows(df: pd.DataFrame) -> pd.DataFrame:
    """The main value of each pair: outer-surface shear, common slope for S-N series."""
    sel = (df["shear_radius"] == "outer") & df["method"].isin(["common_slope", "limits"])
    return df[sel]


def plot(df: pd.DataFrame, out: Path = FIGURE) -> Path:
    """eta_NP against the phase: thin tubes filled, small solid open; grey ticks at mean radius."""
    apply_academic_style()
    colours = plt.get_cmap("tab10").colors
    markers = {"thin_tube": "o", "small_solid": "D"}
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    ax.axhline(1.0, color="0.4", lw=0.8, zorder=0)
    main = main_rows(df)
    materials = list(dict.fromkeys(main["material"]))
    for k, mat in enumerate(materials):
        s = main[(main["material"] == mat) & (main["status"] == "ok")]
        if s.empty:
            # slopes differ: separate Basquin lines at the middle of the common lives, no interval
            s = main[(main["material"] == mat) & np.isfinite(main["eta_overlap"])]
            if s.empty:
                continue
            s = s.assign(eta_NP=s["eta_overlap"], eta_low=np.nan, eta_high=np.nan)
            s = s.assign(kind="overlap")
        group = s["group"].iloc[0]
        offset = (k - (len(materials) - 1) / 2) * 1.6
        x = s["delta"].to_numpy(float) + offset
        y = s["eta_NP"].to_numpy(float)
        style = dict(marker=markers[group], color=colours[k % 10], ls="none", ms=6)
        if group != "thin_tube":
            style |= dict(mfc="white", mew=1.3)
        kind = {
            "finite_life": "S-N, 95 % CI",
            "fatigue_limit": "limits",
            "overlap": f"separate slopes at N = {s['N_overlap'].iloc[0]:.1e}",
        }[s["kind"].iloc[0]]
        label = f"{mat} ({GROUP_LABEL[group]}, {kind})"
        if s["kind"].iloc[0] == "finite_life":
            yerr = np.vstack([y - s["eta_low"], s["eta_high"] - y])
            ax.errorbar(x, y, yerr=yerr, capsize=3, label=label, **style)
        else:
            ax.plot(x, y, label=label, **style)
        mean_r = df[
            (df["material"] == mat)
            & (df["shear_radius"] == "mean")
            & df["method"].isin(["common_slope", "limits"])
            & (df["status"] == "ok")
        ]
        if not mean_r.empty:
            ax.plot(
                mean_r["delta"].to_numpy(float) + offset + 0.8,
                mean_r["eta_NP"],
                ls="none",
                marker="_",
                ms=9,
                mew=1.4,
                color="0.45",
            )
    ax.plot(
        [], [], ls="none", marker="_", ms=9, mew=1.4, color="0.45", label="shear at mean radius"
    )
    ax.set_xlabel(r"phase shift $\delta$ between axial and torsional stress (deg)")
    ax.set_ylabel(r"$\eta_{NP}=\sigma_{vM,a}(\delta)\,/\,\sigma_{vM,a}(0)$ at equal life")
    ax.set_xticks([30, 45, 60, 90, 120])
    ax.set_xlim(20, 100)
    ax.text(22, 1.005, "out-of-phase less damaging", fontsize=8, color="0.35", va="bottom")
    ax.text(22, 0.995, "out-of-phase more damaging", fontsize=8, color="0.35", va="top")
    ax.legend(fontsize=7, ncol=1, loc="lower left", bbox_to_anchor=(0.0, 1.0), frameon=False)
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=220)
    plt.close(fig)
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["run", "check"])
    args = parser.parse_args(argv)
    df = table()
    text = df.to_csv(index=False, float_format="%.6g")
    if args.action == "run":
        CSV.write_text(text, encoding="utf-8")
        ok = main_rows(df)
        print(
            f"{CSV.relative_to(REPO_ROOT)}: {len(df)} rows, {int((ok.status == 'ok').sum())} main ok"
        )
        print(plot(df).relative_to(REPO_ROOT))
        return 0
    committed = pd.read_csv(CSV)
    fresh = pd.read_csv(pd.io.common.StringIO(text))
    try:
        pd.testing.assert_frame_equal(committed, fresh, check_dtype=False)
    except AssertionError as exc:
        print(f"{CSV.relative_to(REPO_ROOT)} is out of date; rerun 'run':\n{exc}")
        return 1
    print(f"{CSV.relative_to(REPO_ROOT)} is current")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

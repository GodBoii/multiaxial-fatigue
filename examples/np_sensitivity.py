"""Material sensitivity to non-proportional loading on every workbook (eta_NP, phases 2 and 3).

For each workbook the paired in-phase and out-of-phase axial-torsion paths give
eta_NP = sigma_vM,a(delta) / sigma_vM,a(0) at equal life (``multifat.eval.np_sensitivity``:
Basquin fits at N_ref = 1e6 cycles for S-N series, the limits themselves for fatigue-limit
datasets). Every pair is listed, with the reason when it is skipped. The Summary properties
(Rm, Rp0.2, sigma_-1, tau_-1) and the material descriptors are appended: the static hardening
beta = Rm / Rp0.2 - 1 and the low-cycle additional hardening |alpha| of Borodii & Shukaev (2007,
Eqs. 4-5), tau_-1 / sigma_-1 and the material class.

Outputs: ``examples/data/np_sensitivity/np_sensitivity.csv``, ``docs/images/np_sensitivity.png``
(eta_NP against the phase) and ``docs/images/np_sensitivity_materials.png`` (eta_NP at 90 deg
against beta). ``check`` (run by ``tests/test_np_sensitivity.py``) fails when
the committed CSV no longer matches the workbooks or the code:

    uv run python examples/np_sensitivity.py run
    uv run python examples/np_sensitivity.py check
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

from examples.style import DOCS_IMG_DIR, apply_academic_style  # noqa: E402
from multifat.eval.np_sensitivity import (  # noqa: E402
    np_hardening_borodii_shukaev,
    np_sensitivity,
    static_hardening,
)
from multifat.imp.experimental_data import load_material_workbook  # noqa: E402

WORKBOOKS = REPO_ROOT / "Experimental_Data"
OUT_DIR = REPO_ROOT / "examples" / "data" / "np_sensitivity"
CSV = OUT_DIR / "np_sensitivity.csv"
FIGURE = DOCS_IMG_DIR / "np_sensitivity.png"
FIGURE_MATERIALS = DOCS_IMG_DIR / "np_sensitivity_materials.png"
# Material class from the sources of each workbook (docs/np-sensitivity.md lists them)
MATERIAL_CLASS = {
    "30NCD16": "low-alloy steel",
    "34Cr4": "low-alloy steel",
    "34Cr4_Zenner1983": "low-alloy steel",
    "34Cr4_FKM105": "low-alloy steel",
    "42CrMo4_FABEST": "low-alloy steel",
    "42CrMo4_Reis": "low-alloy steel",
    "CX18": "carbon steel",
    "982FA": "steel",
    "S65A": "hard steel",
    "Al7075_T6": "Al alloy",
    "Al7075_T651_Wang": "Al alloy",
    "Ti6Al4V_Delahay": "Ti alloy",
    "AISI316L": "austenitic steel",
}
COLUMNS = [
    "material", "kind", "mean_ax", "mean_tor", "N_lim", "N_ref", "lam", "lam_IP", "delta", "n_IP",
    "n_OP", "sigma_vM_a_IP", "sigma_vM_a_OP", "eta_NP", "eta_low", "eta_high", "n_boot_valid",
    "status", "reason", "Rm_MPa", "Rp02_MPa", "sigma_m1_MPa", "tau_m1_MPa", "beta_s",
    "alpha_BS", "tau_sigma_ratio", "material_class",
]  # fmt: skip


def table() -> pd.DataFrame:
    """eta_NP rows of every workbook, with the Summary properties of its material."""
    rows = []
    for path in sorted(WORKBOOKS.glob("*.xlsx")):
        for name, block in load_material_workbook(path).items():
            mat = block["material"]
            props = {
                "Rm_MPa": mat.get("Tensile_strength_MPa"),
                "Rp02_MPa": mat.get("Yield_strength_MPa"),
                "sigma_m1_MPa": mat.get("Tensile_fatigue_limit_MPa"),
                "tau_m1_MPa": mat.get("Torsional_fatigue_limit_MPa"),
                "material_class": MATERIAL_CLASS.get(name, ""),
            }
            if props["Rm_MPa"] and props["Rp02_MPa"]:
                props["beta_s"] = static_hardening(props["Rm_MPa"], props["Rp02_MPa"])
                props["alpha_BS"] = np_hardening_borodii_shukaev(props["beta_s"])
            if props["sigma_m1_MPa"] and props["tau_m1_MPa"]:
                props["tau_sigma_ratio"] = props["tau_m1_MPa"] / props["sigma_m1_MPa"]
            rows += [{"material": name} | row | props for row in np_sensitivity(block)]
    df = pd.DataFrame(rows).reindex(columns=COLUMNS)
    return df.sort_values(
        ["material", "kind", "mean_ax", "mean_tor", "lam", "delta"], kind="stable"
    )


def plot(df: pd.DataFrame, out: Path = FIGURE) -> Path:
    """eta_NP against the phase shift, one marker per material; S-N pairs with their interval."""
    apply_academic_style()
    ok = df[df["status"] == "ok"]
    materials = sorted(ok["material"].unique())
    colours = plt.get_cmap("tab10").colors
    markers = ["o", "s", "^", "D", "v", "P", "X", "<", ">"]
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    ax.axhline(1.0, color="0.4", lw=0.8, zorder=0)
    for k, mat in enumerate(materials):
        sub = ok[ok["material"] == mat]
        offset = (k - (len(materials) - 1) / 2) * 1.2  # deg, keeps coincident points apart
        for kind, filled in (("finite_life", True), ("fatigue_limit", False)):
            s = sub[sub["kind"] == kind]
            if s.empty:
                continue
            x = s["delta"].to_numpy(float) + offset
            y = s["eta_NP"].to_numpy(float)
            style = dict(marker=markers[k % len(markers)], color=colours[k % 10], ls="none", ms=6)
            style |= {} if filled else dict(mfc="white", mew=1.2)
            if kind == "finite_life":
                yerr = np.vstack([y - s["eta_low"], s["eta_high"] - y])
                ax.errorbar(x, y, yerr=yerr, capsize=3, label=f"{mat} (S-N, 95 % CI)", **style)
            else:
                ax.plot(x, y, label=f"{mat} (limits)", **style)
    ax.set_xlabel(r"phase shift $\delta$ between axial and torsional stress (deg)")
    ax.set_ylabel(r"$\eta_{NP}=\sigma_{vM,a}(\delta)\,/\,\sigma_{vM,a}(0)$ at equal life")
    ax.set_xticks([0, 30, 45, 60, 90])
    ax.set_xlim(20, 98)
    ax.text(64, 1.005, "out-of-phase less damaging", fontsize=8, color="0.35", va="bottom")
    ax.text(64, 0.995, "out-of-phase more damaging", fontsize=8, color="0.35", va="top")
    ax.legend(fontsize=7, ncol=2, loc="lower left", bbox_to_anchor=(0.0, 1.0), frameon=False)
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=220)
    plt.close(fig)
    return out


def plot_materials(df: pd.DataFrame, out: Path = FIGURE_MATERIALS) -> Path:
    """eta_NP of the 90 deg pairs against the static hardening beta of the material."""
    apply_academic_style()
    ok = df[(df["status"] == "ok") & (df["delta"] == 90)]
    materials = sorted(df[df["status"] == "ok"]["material"].unique())
    colours = plt.get_cmap("tab10").colors
    markers = ["o", "s", "^", "D", "v", "P", "X", "<", ">"]
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    for lo, hi, label in ((0.0, 0.2, "insensitive"), (0.2, 1.0, "medium"), (1.0, 1.3, "high")):
        ax.axvspan(lo, hi, color="0.5", alpha=0.06 if label == "medium" else 0.0, lw=0)
        ax.text((lo + hi) / 2, 1.33, label, ha="center", fontsize=8, color="0.35")
    ax.axhline(1.0, color="0.4", lw=0.8, zorder=0)
    for k, mat in enumerate(materials):
        s = ok[ok["material"] == mat]
        if s.empty:
            continue
        filled = s["kind"].iloc[0] == "finite_life"
        style = dict(marker=markers[k % len(markers)], color=colours[k % 10], ls="none", ms=6)
        style |= {} if filled else dict(mfc="white", mew=1.2)
        ax.plot(s["beta_s"], s["eta_NP"], label=f"{mat} ({s['material_class'].iloc[0]})", **style)
    ax.set_xlabel(r"static hardening $\beta = R_m/R_{p0.2}-1$ (Borodii & Shukaev 2007, Eq. 4)")
    ax.set_ylabel(r"$\eta_{NP}$ at $\delta = 90^\circ$")
    ax.set_xlim(0.0, 1.3)
    ax.set_ylim(0.78, 1.38)
    ax.legend(fontsize=7, ncol=2, loc="lower left", bbox_to_anchor=(0.0, 1.06), frameon=False)
    fig.tight_layout()
    fig.savefig(out, dpi=220)
    plt.close(fig)
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["run", "check"])
    args = parser.parse_args(argv)
    df = table()
    if args.action == "run":
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        df.to_csv(CSV, index=False, float_format="%.6g")
        print(f"{CSV.relative_to(REPO_ROOT)}: {len(df)} pairs, {int((df.status == 'ok').sum())} ok")
        print(plot(df).relative_to(REPO_ROOT))
        print(plot_materials(df).relative_to(REPO_ROOT))
        return 0
    committed = pd.read_csv(CSV)
    fresh = pd.read_csv(pd.io.common.StringIO(df.to_csv(index=False, float_format="%.6g")))
    try:
        pd.testing.assert_frame_equal(committed, fresh, check_dtype=False)
    except AssertionError as exc:
        print(f"{CSV.relative_to(REPO_ROOT)} is out of date; rerun 'run':\n{exc}")
        return 1
    print(f"{CSV.relative_to(REPO_ROOT)} is current")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

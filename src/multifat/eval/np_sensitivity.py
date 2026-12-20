"""Material sensitivity to non-proportional loading from paired in-phase and out-of-phase tests.

For combined axial (or bending) and torsional loading at the same amplitude ratio
lambda = tau_a / sigma_a and the same mean stresses, the sensitivity of a material to the phase
shift delta between the two channels is the ratio of the equivalent stress amplitudes that give
the same life::

    eta_NP(delta) = sigma_vM,a(delta) / sigma_vM,a(0)          at N = N_ref (finite life)
    eta_NP(delta) = sigma_vM,a,lim(delta) / sigma_vM,a,lim(0)   (fatigue limits)

with sigma_vM,a = sqrt(sigma_a^2 + 3 tau_a^2) computed from the component amplitudes. At equal
lambda this is the ratio of the axial amplitudes, so any equivalent stress built from the
amplitudes (von Mises, Tresca, Gough) gives the same eta_NP: the measure does not depend on a
multiaxial criterion. eta_NP < 1 means that the out-of-phase path is more damaging than the
in-phase path at the same equivalent amplitude; eta_NP > 1 that it is less damaging. It is a
property of the data, and it compares like with like only within one dataset (one batch, one
specimen type and one laboratory).

Repository choices (maintainer decisions of 30 November 2026: von Mises amplitude at equal life,
N_ref = 1e6):
  - finite life: one Basquin curve sigma_vM,a = A N^b per path, fitted on the failures with the
    identifiability rule of the master curves (``fitting.fit_power_law_with_survival_std``:
    >= 5 tests, >= 1 decade, slope distinct from 0); eta_NP at N_ref, only when N_ref lies within
    the lives of both paths (no extrapolation). The 95 % interval is a percentile bootstrap that
    resamples the tests of each path independently; a resample with a single life or a single
    amplitude (tests run at few load levels) defines no curve and is left out;
  - fatigue limits: the mean of the limits of each path, no interval. A path whose limits differ by
    more than ``LIMIT_SPREAD`` (10 %) is not compared: within one dataset and one load path such a
    spread points to mixed series (e.g. two materials in one workbook, issue #24);
  - pairing: the same mean state and lambda within ``LAM_TOL`` (3 %). The mean state is
    sigma_m / sigma_a and |tau_m| / tau_a (two decimals) for an S-N series, which is usually run at
    a fixed load ratio, and sigma_m, |tau_m| in MPa (rounded to 1 MPa) for fatigue limits, which are
    determined at a prescribed mean stress and also share their reference life (two significant
    digits: a limit at 1.5e6 cycles is not paired with one at 2e6);
  - scope: combined axial-torsion paths without radial stress; pure tension, pure torsion and
    biaxial (radial) paths are not paired. The phase is folded to 0-90 deg (delta and 180 - delta
    are mirror images, tau -> -tau, for an isotropic material);
  - a path with delta > 0 and no in-phase partner is reported as skipped, with the reason.

Common-slope comparison (``method="common_slope"``, maintainer decision of 3 December 2026, for
series whose lives span less than the decade the default rule needs)::

    ln sigma_vM,a = a + d [OP] + b ln N_f,      eta_NP = exp(d)

one Basquin slope b shared by the two paths (parallel lines in log-log axes), so eta_NP is the
same at every life and needs no N_ref and no extrapolation. Repository choices: each path needs
``MIN_TESTS_CS`` (3) failures at two or more amplitudes (also in every bootstrap resample); the
assumption of equal slopes is tested with the F test of the interaction term (separate slopes),
and a pair whose slopes differ at the
``ALPHA_SLOPE`` (5 %) level is reported as skipped with the p value; the 95 % interval is a
percentile bootstrap resampling the tests of each path. With separate slopes, ``eta_overlap`` is
the ratio of the two Basquin lines at the geometric mean of the overlap of the two life ranges,
``N_overlap``, reported alongside as a check.

``tau_scale`` multiplies the shear amplitude and mean of every test before the pairing. It
measures the effect of the radius the shear stress of a tube refers to: tau at the mean radius
is the outer-surface value times r_m / r_o = (D_o + D_i) / (2 D_o).

Material descriptors of the susceptibility to additional cyclic hardening, M.V. Borodii,
S.M. Shukaev, Int. J. Fatigue 29 (2007) 1184-1191, doi:10.1016/j.ijfatigue.2006.06.014::

    beta = sigma_u / sigma_y - 1                 (4)  static hardening
    lg |alpha| = 0.705 beta - 1.22               (5)  additional cyclic hardening, 90 deg OP

Eq. (5) is a fit to strain-controlled low-cycle tests (plastic strain amplitude above about
0.02 %, strain amplitude below 1 %); the paper notes that at elastic, high-cycle amplitudes the
additional hardening "hardly reveals itself" (p. 1187). Here beta and alpha only rank the
materials; they are not applied to the tests.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

import numpy as np

from .fitting import fit_power_law_with_survival_std

N_REF = 1e6  # reference life of the finite-life comparison (maintainer, 30 Nov 2026)
N_BOOT = 2000  # bootstrap resamples of the finite-life interval
AMP_TOL = 1e-6  # MPa, an amplitude below this is zero
LAM_TOL = 0.03  # relative tolerance on lambda when pairing paths
LIMIT_SPREAD = 0.10  # largest relative spread of the limits of one path
MIN_TESTS_CS = 3  # failures per path of the common-slope comparison
ALPHA_SLOPE = 0.05  # level of the test of equal IP and OP slopes
LOG_SPREAD_TOL = 1e-9  # ln-spread below which lives or amplitudes count as one level
AXIAL, TORSION = (1, 1), (0, 1)  # stress slots of the importer (radial is (0, 0))
KINDS = (("finite_life", "cases", "failure"), ("fatigue_limit", "runouts", "fatigue limit"))


@dataclass(frozen=True)
class AxialTorsionPath:
    """Amplitudes, means and phase of a combined axial-torsion harmonic path (MPa, degrees)."""

    sigma_a: float
    tau_a: float
    sigma_m: float
    tau_m: float
    delta: float  # folded to [0, 90]

    @property
    def lam(self) -> float:
        """Amplitude ratio tau_a / sigma_a."""
        return self.tau_a / self.sigma_a

    @property
    def sigma_vM_a(self) -> float:
        """Von Mises equivalent of the component amplitudes, sqrt(sigma_a^2 + 3 tau_a^2)."""
        return float(np.hypot(self.sigma_a, np.sqrt(3.0) * self.tau_a))


def axial_torsion_path(harmonics: Mapping[str, np.ndarray]) -> AxialTorsionPath | None:
    """Describe a single-harmonic stress as an axial-torsion path, or None if it is not one.

    ``harmonics`` holds ``S_mean``, ``S_sin`` and ``S_cos`` (MPa) with the importer's slots
    (axial ``sigma_yy``, torsion ``tau_xy``). Pure tension, pure torsion and paths with any other
    stress component return None.
    """
    S_mean = np.asarray(harmonics["S_mean"], dtype=float)
    S_sin = np.asarray(harmonics["S_sin"], dtype=float)
    S_cos = np.asarray(harmonics["S_cos"], dtype=float)
    other = np.ones((3, 3), dtype=bool)
    for i, j in (AXIAL, TORSION):
        other[i, j] = other[j, i] = False
    if max(np.abs(M[other]).max() for M in (S_mean, S_sin, S_cos)) > AMP_TOL:
        return None
    p_ax = np.array([S_sin[AXIAL], S_cos[AXIAL]])
    p_tor = np.array([S_sin[TORSION], S_cos[TORSION]])
    sigma_a, tau_a = float(np.hypot(*p_ax)), float(np.hypot(*p_tor))
    if sigma_a <= AMP_TOL or tau_a <= AMP_TOL:
        return None
    cos_delta = float(np.clip(p_ax @ p_tor / (sigma_a * tau_a), -1.0, 1.0))
    delta = float(np.degrees(np.arccos(cos_delta)))
    return AxialTorsionPath(
        sigma_a=sigma_a,
        tau_a=tau_a,
        sigma_m=float(S_mean[AXIAL]),
        tau_m=float(S_mean[TORSION]),
        delta=min(delta, 180.0 - delta),
    )


def _mean_key(path: AxialTorsionPath, kind: str, Nf: float) -> tuple[float, ...]:
    """Mean state of a path: ratios for an S-N series; MPa and reference life for a limit."""
    if kind == "finite_life":
        return (round(path.sigma_m / path.sigma_a, 2), round(abs(path.tau_m) / path.tau_a, 2))
    N_lim = float(f"{Nf:.2g}") if np.isfinite(Nf) else np.nan
    return (float(round(path.sigma_m)), float(round(abs(path.tau_m))), N_lim)


def _records(
    entries: Mapping[Any, dict], kind: str, observation: str, tau_scale: float = 1.0
) -> dict:
    """{mean key: [(lambda, delta, Nf, sigma_vM_a), ...]} for one observation type."""
    out: dict = {}
    for entry in entries.values():
        meta = entry.get("meta", {})
        if meta.get("observation_type") != observation:
            continue
        if "path" in entry:  # a polygonal path has no (lambda, delta) description (d153)
            continue
        path = axial_torsion_path(entry["harmonics"])
        if path is None:
            continue
        if tau_scale != 1.0:
            path = AxialTorsionPath(
                sigma_a=path.sigma_a,
                tau_a=tau_scale * path.tau_a,
                sigma_m=path.sigma_m,
                tau_m=tau_scale * path.tau_m,
                delta=path.delta,
            )
        Nf = float(meta.get("Nf_cycles", np.nan))
        out.setdefault(_mean_key(path, kind, Nf), []).append(
            (path.lam, round(path.delta), Nf, path.sigma_vM_a)
        )
    return out


def _clusters(lams: np.ndarray) -> list[np.ndarray]:
    """Index groups of lambda values within LAM_TOL of the first member (sorted, greedy)."""
    order = np.argsort(lams)
    groups: list[list[int]] = []
    for i in order:
        if groups and lams[i] <= lams[groups[-1][0]] * (1.0 + LAM_TOL):
            groups[-1].append(int(i))
        else:
            groups.append([int(i)])
    return [np.array(g) for g in groups]


def _basquin_at(Nf: np.ndarray, amp: np.ndarray, N_ref: float) -> float:
    """Amplitude at N_ref of the least-squares line in log-log axes (NaN for a rising line)."""
    b, ln_A = np.polyfit(np.log(Nf), np.log(amp), 1)
    return float(np.exp(ln_A + b * np.log(N_ref))) if b < 0 else np.nan


def _finite_life(ip: np.ndarray, op: np.ndarray, N_ref: float, n_boot: int, seed: int) -> dict:
    """eta_NP of two finite-life paths (columns Nf, sigma_vM_a), or the reason of a skip."""
    fits = [fit_power_law_with_survival_std(p[:, 0], p[:, 1]) for p in (ip, op)]
    reasons = [
        f"{name}: {fit['reason']}"
        for name, fit in zip(("IP", "OP"), fits)
        if not fit["identifiable"]
    ]
    for name, p in (("IP", ip), ("OP", op)):
        if not p[:, 0].min() <= N_ref <= p[:, 0].max():
            reasons.append(
                f"{name}: N_ref outside the lives {p[:, 0].min():.3g}-{p[:, 0].max():.3g}"
            )
    if reasons:
        return {"status": "skipped", "reason": "; ".join(reasons)}
    s_ip, s_op = (fit["A"] * N_ref ** fit["b"] for fit in fits)
    rng = np.random.default_rng(seed)
    boot = []
    for _ in range(n_boot):
        r_ip = ip[rng.integers(0, len(ip), len(ip))]
        r_op = op[rng.integers(0, len(op), len(op))]
        # a resample with a single life or a single amplitude defines no Basquin curve; the
        # equal-amplitude case is tested on the data, since its fitted slope is +-1e-15 noise
        if any(np.ptp(np.log(r[:, k])) == 0.0 for r in (r_ip, r_op) for k in (0, 1)):
            continue
        eta = _basquin_at(*r_op.T, N_ref) / _basquin_at(*r_ip.T, N_ref)
        if np.isfinite(eta):
            boot.append(eta)
    lo, hi = np.percentile(boot, [2.5, 97.5]) if boot else (np.nan, np.nan)
    return {
        "sigma_vM_a_IP": float(s_ip),
        "sigma_vM_a_OP": float(s_op),
        "eta_NP": float(s_op / s_ip),
        "eta_low": float(lo),
        "eta_high": float(hi),
        "n_boot_valid": len(boot),
        "status": "ok",
        "reason": "",
    }


def _common_slope_fit(ip: np.ndarray, op: np.ndarray) -> tuple[float, float, float]:
    """(d, b, p) of ln S = a + d [OP] + b ln N: offset, common slope, p of equal slopes."""
    from scipy import stats

    x = np.log(np.r_[ip[:, 0], op[:, 0]])
    y = np.log(np.r_[ip[:, 1], op[:, 1]])
    g = np.r_[np.zeros(len(ip)), np.ones(len(op))]
    X = np.column_stack([np.ones_like(x), g, x])
    coef = np.linalg.lstsq(X, y, rcond=None)[0]
    X_sep = np.column_stack([X, g * x])
    coef_sep = np.linalg.lstsq(X_sep, y, rcond=None)[0]
    rss, rss_sep = (float(np.sum((y - M @ c) ** 2)) for M, c in ((X, coef), (X_sep, coef_sep)))
    dof = len(y) - X_sep.shape[1]
    if dof <= 0 or rss_sep <= 0.0:
        return float(coef[1]), float(coef[2]), np.nan
    F = (rss - rss_sep) / (rss_sep / dof)
    return float(coef[1]), float(coef[2]), float(stats.f.sf(F, 1, dof))


def _overlap(ip: np.ndarray, op: np.ndarray) -> dict:
    """Separate Basquin lines compared at the geometric mean of the overlap of the lives."""
    lo = max(ip[:, 0].min(), op[:, 0].min())
    hi = min(ip[:, 0].max(), op[:, 0].max())
    if lo >= hi:
        return {"eta_overlap": np.nan, "N_overlap": np.nan}
    N_mid = float(np.sqrt(lo * hi))
    eta = _basquin_at(*op.T, N_mid) / _basquin_at(*ip.T, N_mid)
    return {"eta_overlap": float(eta), "N_overlap": N_mid}


def _finite_life_common_slope(ip: np.ndarray, op: np.ndarray, n_boot: int, seed: int) -> dict:
    """eta_NP of two finite-life paths with a common Basquin slope, or the reason of a skip."""
    reasons = []
    for name, p in (("IP", ip), ("OP", op)):
        if len(p) < MIN_TESTS_CS:
            reasons.append(f"{name}: {len(p)} < {MIN_TESTS_CS} failures")
        elif np.ptp(np.log(p[:, 1])) <= LOG_SPREAD_TOL:
            reasons.append(f"{name}: one amplitude level")
    if reasons:
        return {"status": "skipped", "reason": "; ".join(reasons)}
    overlap = _overlap(ip, op)
    d, b, p_slope = _common_slope_fit(ip, op)
    out = {"b_common": b, "p_slope": p_slope} | overlap
    if not b < 0:
        return out | {"status": "skipped", "reason": f"common slope {b:.3g} not negative"}
    if np.isfinite(p_slope) and p_slope < ALPHA_SLOPE:
        return out | {
            "status": "skipped",
            "reason": f"IP and OP slopes differ (p = {p_slope:.3f} < {ALPHA_SLOPE})",
        }
    rng = np.random.default_rng(seed)
    boot = []
    for _ in range(n_boot):
        r_ip = ip[rng.integers(0, len(ip), len(ip))]
        r_op = op[rng.integers(0, len(op), len(op))]
        # the common slope is estimated within the paths: a resampled path with one life or one
        # amplitude level adds no slope information, and when both lack it the slope is 0 up to
        # rounding, whose sign differed across platforms. Each path must keep two levels of both
        # (the rule applied to the data); the spread is compared with a tolerance because the
        # same nominal amplitude computed from different harmonics can differ in the last bit
        if any(np.ptp(np.log(r[:, k])) <= LOG_SPREAD_TOL for r in (r_ip, r_op) for k in (0, 1)):
            continue
        d_r, b_r, _ = _common_slope_fit(r_ip, r_op)
        if b_r < 0:
            boot.append(np.exp(d_r))
    lo, hi = np.percentile(boot, [2.5, 97.5]) if boot else (np.nan, np.nan)
    return out | {
        "eta_NP": float(np.exp(d)),
        "eta_low": float(lo),
        "eta_high": float(hi),
        "n_boot_valid": len(boot),
        "status": "ok",
        "reason": "",
    }


def _fatigue_limit(ip: np.ndarray, op: np.ndarray) -> dict:
    """eta_NP of two fatigue-limit paths (columns Nf, sigma_vM_a), or the reason of a skip."""
    reasons = []
    for name, p in (("IP", ip), ("OP", op)):
        spread = p[:, 1].max() / p[:, 1].min() - 1.0
        if spread > LIMIT_SPREAD:
            reasons.append(f"{name}: limits differ by {100 * spread:.0f} % (mixed series?)")
    if reasons:
        return {"status": "skipped", "reason": "; ".join(reasons)}
    s_ip, s_op = float(ip[:, 1].mean()), float(op[:, 1].mean())
    return {
        "sigma_vM_a_IP": s_ip,
        "sigma_vM_a_OP": s_op,
        "eta_NP": s_op / s_ip,
        "status": "ok",
        "reason": "",
    }


def np_sensitivity(
    block: Mapping[str, Any],
    N_ref: float = N_REF,
    n_boot: int = N_BOOT,
    seed: int = 0,
    *,
    method: str = "n_ref",
    tau_scale: float = 1.0,
) -> list[dict]:
    """eta_NP of every out-of-phase axial-torsion path of one imported dataset.

    Parameters
    ----------
    block : mapping
        One material block of ``load_material_workbook`` (``cases`` and ``runouts``).
    N_ref : float
        Reference Nf of the finite-life comparison, cycles.
    n_boot : int
        Bootstrap resamples of the finite-life interval.
    seed : int
        Seed of the bootstrap.
    method : {"n_ref", "common_slope"}
        Finite-life comparison: Basquin lines at ``N_ref`` (default) or parallel lines.
    tau_scale : float
        Factor on the shear amplitude and mean of every test (tube radius sensitivity).

    Returns
    -------
    list of dict
        One row per mean state, lambda and phase delta > 0: ``kind`` (``finite_life`` or
        ``fatigue_limit``), the mean state ``mean_ax`` and ``mean_tor`` (ratios for finite life,
        MPa for limits), ``N_lim`` (reference life of the limits), ``lam``, ``lam_IP``, ``delta``, the counts, ``eta_NP`` with its interval
        when defined, ``status`` (``ok`` or ``skipped``) and ``reason``.
    """
    if method not in ("n_ref", "common_slope"):
        raise ValueError(f"unknown method {method!r}")
    rows = []
    for kind, field, observation in KINDS:
        records = _records(block.get(field) or {}, kind, observation, tau_scale)
        for mean_key, recs in sorted(records.items()):
            data = np.array(recs, dtype=float)  # lambda, delta, Nf, sigma_vM_a
            in_phase = data[data[:, 1] == 0]
            for delta in sorted(set(data[:, 1]) - {0.0}):
                shifted = data[data[:, 1] == delta]
                for idx in _clusters(shifted[:, 0]):
                    op = shifted[idx]
                    lam = float(np.median(op[:, 0]))
                    ip = in_phase[np.abs(in_phase[:, 0] / lam - 1.0) <= LAM_TOL]
                    row = {
                        "kind": kind,
                        "mean_ax": mean_key[0],
                        "mean_tor": mean_key[1],
                        "N_lim": mean_key[2] if len(mean_key) > 2 else np.nan,
                        "lam": round(lam, 3),
                        "lam_IP": round(float(np.median(ip[:, 0])), 3) if len(ip) else np.nan,
                        "delta": int(delta),
                        "n_IP": len(ip),
                        "n_OP": len(op),
                    }
                    if not len(ip):
                        row |= {
                            "status": "skipped",
                            "reason": "no in-phase path at the same " "lambda and mean state",
                        }
                    elif kind == "finite_life" and method == "common_slope":
                        row |= _finite_life_common_slope(ip[:, 2:], op[:, 2:], n_boot, seed)
                    elif kind == "finite_life":
                        row |= {"N_ref": N_ref} | _finite_life(
                            ip[:, 2:], op[:, 2:], N_ref, n_boot, seed
                        )
                    else:
                        row |= _fatigue_limit(ip[:, 2:], op[:, 2:])
                    rows.append(row)
    return rows


BS_SLOPE, BS_INTERCEPT = 0.705, -1.22  # Borodii & Shukaev (2007) Eq. (5)


def static_hardening(su: float, sy: float) -> float:
    """Static hardening beta = sigma_u / sigma_y - 1, Borodii & Shukaev (2007) Eq. (4)."""
    return float(su) / float(sy) - 1.0


def np_hardening_borodii_shukaev(beta_s: float) -> float:
    """|alpha| = 10^(0.705 beta - 1.22), Borodii & Shukaev (2007) Eq. (5) (low-cycle fit)."""
    return float(10.0 ** (BS_SLOPE * float(beta_s) + BS_INTERCEPT))

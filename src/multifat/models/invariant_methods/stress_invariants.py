"""Amplitudes of stress invariants that the invariant-based criteria rely on (Papadopoulos et al. 1997).

The quantity sqrt(J2,a) gives the radius of the smallest hypersphere that encloses the deviatoric
load path when measured with the J2 norm ||s|| = sqrt(s:s / 2) (Eqs. 38-39). For a single-harmonic
history S(t) = M + A sin t + B cos t the path is a centred ellipse, hence the enclosing hypersphere
shares the centre dev(M) and its radius equals the semi-major axis, i.e. the largest eigenvalue of
the Gram matrix built from dev(A) and dev(B). In the bending-torsion case this reduces to Eq. (44).

The minimum circumscribed ellipsoid (MCE) alternative of Papuga, Cízová & Karolczuk (2021),
Materials 14:206, doi:10.3390/ma14010206, Eq. (57), takes the quadratic combination of the
semi-axes, sqrt(a^2 + b^2) = sqrt(||dev A||^2/2 + ||dev B||^2/2): the trace of the same Gram matrix.
Both rules coincide for proportional loading (a line, b = 0).
"""

from __future__ import annotations

import numpy as np

from ..errors import MaterialScopeError


def _deviatoric(T: np.ndarray) -> np.ndarray:
    T = np.asarray(T, dtype=float)
    return T - np.trace(T) / 3.0 * np.eye(3)


J2_RULES = ("mcc", "mce")


def sqrt_j2_amplitude(S_sin: np.ndarray, S_cos: np.ndarray, rule: str = "mcc") -> float:
    """sqrt(J2,a) of a single-harmonic history: hypersphere radius (``"mcc"``) or MCE (``"mce"``)."""
    if rule not in J2_RULES:
        raise ValueError(f"unknown sqrt(J2,a) rule {rule!r}; choose {J2_RULES}")
    S_sin_dev, S_cos_dev = _deviatoric(S_sin), _deviatoric(S_cos)
    g_ss, g_cc, g_sc = (
        0.5 * np.sum(x * y)
        for x, y in ((S_sin_dev, S_sin_dev), (S_cos_dev, S_cos_dev), (S_sin_dev, S_cos_dev))
    )
    if rule == "mce":
        return float(np.sqrt(max(0.0, g_ss + g_cc)))  # sqrt(a^2 + b^2), Papuga et al. Eq. (57)
    return float(np.sqrt(max(0.0, 0.5 * (g_ss + g_cc + np.hypot(g_ss - g_cc, 2.0 * g_sc)))))


def hydrostatic_amplitude_mean(S_mean, S_sin, S_cos) -> tuple[float, float]:
    """Return sigma_H,a and sigma_H,m for the single-harmonic history (Eq. 45: max = a + m)."""
    trace_mean = np.trace(np.asarray(S_mean, float))
    sigma_H_a = (
        np.hypot(
            np.trace(np.asarray(S_sin, float)),
            np.trace(np.asarray(S_cos, float)),
        )
        / 3.0
    )
    return float(sigma_H_a), float(trace_mean / 3.0)


PEAK_SAMPLES = 720  # time samples bracketing the peak before the golden-section refinement


def peak_principal_stress(S_mean, S_sin, S_cos) -> float:
    """max over eta of the largest principal stress of S_mean + S_sin sin(eta) + S_cos cos(eta)."""

    def largest_eig(phase):
        phase = np.atleast_1d(phase)
        tensor = (
            S_mean + np.sin(phase)[:, None, None] * S_sin + np.cos(phase)[:, None, None] * S_cos
        )
        return np.linalg.eigvalsh(tensor)[:, -1]

    samples = np.linspace(0.0, 2.0 * np.pi, PEAK_SAMPLES, endpoint=False)
    largest = largest_eig(samples)
    # coincident maxima give the same value, which is all this needs
    top = int(np.argmax(largest))
    spacing = samples[1] - samples[0]
    lo, hi = samples[top] - spacing, samples[top] + spacing
    for _ in range(60):  # golden-section search inside the bracket
        left = hi - 0.618034 * (hi - lo)
        right = lo + 0.618034 * (hi - lo)
        if largest_eig(left)[0] >= largest_eig(right)[0]:
            hi = right
        else:
            lo = left
    return max(float(largest[top]), float(largest_eig(0.5 * (lo + hi))[0]))


def harmonic_parts(S0, S1, harmonics):
    if harmonics is None:
        start, end = np.asarray(S0, dtype=float), np.asarray(S1, dtype=float)
        return 0.5 * (start + end), 0.5 * (start - end), np.zeros((3, 3))
    return tuple(np.asarray(harmonics[key], dtype=float) for key in ("S_mean", "S_sin", "S_cos"))


HYDROSTATIC_RATIO_MIN = 1.0 / np.sqrt(3.0)  # t_-1/f_-1 below which the I1 weight turns negative


def require_positive_hydrostatic_weight(model: str, f_m1: float, t_m1: float) -> None:
    """Raise MaterialScopeError when t_-1/f_-1 < 1/sqrt(3).

    Criteria calibrated on the fully reversed tension and torsion limits as
    sqrt(J2,a) + kappa * sigma_H <= t_-1 (Crossland and its relatives) get
    kappa = 3 t_-1/f_-1 - sqrt(3) < 0 below this ratio: a tensile hydrostatic stress, mean or
    amplitude, would then lower the damage, which is physically inverted. The model is skipped
    on such a material (eligibility out_of_scope), not run on an inverted formula.
    """
    t_over_f = float(t_m1) / float(f_m1)
    if t_over_f < HYDROSTATIC_RATIO_MIN:
        raise MaterialScopeError(
            f"{model}: t_-1/f_-1 = {t_over_f:.4f} < 1/sqrt(3) = {HYDROSTATIC_RATIO_MIN:.4f}; the "
            "hydrostatic weight of the criterion would be negative (tensile stress lowering "
            "the damage)"
        )

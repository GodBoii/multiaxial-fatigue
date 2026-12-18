"""User selection of the sqrt(J2,a) amplitude for every model that exposes one.

A model exposes its deviatoric amplitude rule through ``np_j2_rule`` (CROSSLAND, SINES). The
selection replaces the model's rule for one run:

- ``method_default``: the rule of the model (``"mcc"``, the hypersphere of Papadopoulos et al.
  1997, for both CROSSLAND and SINES);
- ``mcc``: the radius of the minimum circumscribed hypersphere, the semi-major axis of the
  single-harmonic deviatoric ellipse;
- ``mce``: the minimum circumscribed ellipsoid, sqrt(a^2 + b^2), of Papuga, Cízová & Karolczuk
  (2021), Materials 14:206, doi:10.3390/ma14010206, Eq. (57).

The two rules coincide for proportional paths, so the fully reversed tension and torsion
calibration of these criteria is the same for both, and a run with either rule uses the same
constants. Models whose deviatoric amplitude is fixed by their definition, or that use none, do not
expose ``np_j2_rule`` and are left unchanged.
"""

from __future__ import annotations

SELECTIONS = ("method_default", "mcc", "mce")


def j2_rule(selection: str) -> str | None:
    """The ``np_j2_rule`` a selection imposes, or None for ``method_default``."""
    if selection not in SELECTIONS:
        raise ValueError(f"Unknown sqrt(J2,a) selection {selection!r}; choose {SELECTIONS}")
    return None if selection == "method_default" else selection


def apply_j2_amplitude(model, selection: str) -> bool:
    """Impose a selection on a freshly built model; False when the model exposes no rule."""
    rule = j2_rule(selection)
    if not hasattr(model, "np_j2_rule"):
        return False
    if rule is not None:
        model.np_j2_rule = rule  # instance attribute: the class default is untouched
    return True


def resolved_j2_rule(model) -> str | None:
    """The sqrt(J2,a) rule a built model evaluates (``"mcc"`` or ``"mce"``), or None."""
    return getattr(model, "np_j2_rule", None)

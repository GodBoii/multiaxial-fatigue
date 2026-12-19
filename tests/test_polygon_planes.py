"""Plane quantities of closed polygonal paths (decision d151, step 2b of the design note).

Closed forms on triangles, invariance to the vertex order, convergence of the inscribed polygon
of a single harmonic to the harmonic result, and the refusal of rules without a polygon
definition.
"""

from __future__ import annotations

import numpy as np
import pytest

from multifat.eval.evaluator import prepare_planes
from multifat.eval.polygon_planes import longest_chord, minimum_circle, polygon_plane_steps
from multifat.models.errors import LoadingScopeError


def _tensor(radial, axial, shear):
    return np.array([[radial, shear, 0.0], [shear, axial, 0.0], [0.0, 0.0, 0.0]])


def test_triangle_closed_forms():
    s = 2.0
    equilateral = np.array([[0.0, 0.0], [s, 0.0], [s / 2, s * np.sqrt(3) / 2]])[None]
    half, _, _ = longest_chord(equilateral)
    radius, centre = minimum_circle(equilateral)
    assert half[0] == pytest.approx(s / 2)
    assert radius[0] == pytest.approx(s / np.sqrt(3))  # 2/sqrt(3) times the chord rule
    np.testing.assert_allclose(centre[0], [s / 2, s / (2 * np.sqrt(3))])
    obtuse = np.array([[0.0, 0.0], [4.0, 0.0], [2.0, 0.5]])[None]
    radius, centre = minimum_circle(obtuse)  # circle on the longest side as diameter
    assert radius[0] == pytest.approx(2.0)
    np.testing.assert_allclose(centre[0], [2.0, 0.0], atol=1e-12)
    collinear = np.array([[0.0, -1.0], [0.0, 0.0], [0.0, 1.0]])[None]
    assert minimum_circle(collinear)[0][0] == pytest.approx(1.0)


def test_circle_and_chord_do_not_depend_on_vertex_order():
    rng = np.random.default_rng(151)
    pts = rng.normal(size=(1, 6, 2))
    perm = pts[:, rng.permutation(6)]
    assert minimum_circle(pts)[0] == pytest.approx(minimum_circle(perm)[0])
    assert longest_chord(pts)[0] == pytest.approx(longest_chord(perm)[0])


@pytest.mark.parametrize("rule", ["longest_chord", "mcc"])
def test_inscribed_polygon_converges_to_the_harmonic(rule):
    """Sinusoidal tension-torsion at 90 deg: the polygon of K samples tends to the ellipse."""
    mean, s_sin, s_cos = _tensor(0, 50.0, 10.0), _tensor(0, 200.0, 0.0), _tensor(0, 0.0, 120.0)
    rng = np.random.default_rng(7)
    R_list = np.linalg.qr(rng.normal(size=(60, 3, 3)))[0]
    harmonic = prepare_planes(
        S0=mean + s_sin, S1=mean - s_sin, E0=mean, E1=mean, R_list=R_list,
        S_sin=s_sin, S_cos=s_cos, shear_rule=rule,
    )  # fmt: skip
    ref_span = np.hypot(*(harmonic.S0r[:, i, 2] - harmonic.S1r[:, i, 2] for i in (0, 1)))
    errors = []
    for k in (12, 48, 192):
        t = 2 * np.pi * np.arange(k) / k
        path = mean + np.sin(t)[:, None, None] * s_sin + np.cos(t)[:, None, None] * s_cos
        poly = prepare_planes(
            S0=mean, S1=mean, E0=mean, E1=mean, R_list=R_list, S_path=path, shear_rule=rule
        )
        span = np.hypot(*(poly.S0r[:, i, 2] - poly.S1r[:, i, 2] for i in (0, 1)))
        # inscribed polygon: never larger than the ellipse, normal extrema likewise
        assert np.all(span <= ref_span * (1 + 1e-12))
        assert np.all(poly.S0r[:, 2, 2] <= harmonic.S0r[:, 2, 2] + 1e-9)
        errors.append(np.max(np.abs(span - ref_span) / ref_span))
        assert np.all(np.isnan(poly.S0r[:, 0, 0]))  # in-plane components are not defined
    assert errors[0] > errors[1] > errors[2] and errors[2] < 1e-3  # O(1/K^2)


def test_rss_and_path_data_are_refused_on_polygons():
    path = np.stack([_tensor(0, -1, 0), _tensor(0, 1, 1), _tensor(0, 1, -1)])
    with pytest.raises(LoadingScopeError):
        polygon_plane_steps(path[None], "rss")
    z = np.zeros((3, 3))
    with pytest.raises(LoadingScopeError):
        prepare_planes(
            S0=z, S1=z, E0=z, E1=z, R_list=np.eye(3)[None], S_path=path, shear_rule="mcc",
            tau_max=True,
        )  # fmt: skip


def test_gates_triangle_on_the_axial_plane():
    """Plane with normal along the axis: sigma_n in {-sa, sa, sa}, shear in {0, ta, -ta}."""
    sa, ta = 200.0, 100.0
    path = np.stack([_tensor(0, -sa, 0), _tensor(0, sa, ta), _tensor(0, sa, -ta)])
    # local z = global y (the axis); x and the third axis span the plane
    frame = np.array([[0.0, 0.0, 1.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
    frame = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, -1.0, 0.0]])
    assert np.allclose(frame[:, 2], [0, 1, 0])
    for rule in ("longest_chord", "mcc"):
        planes = prepare_planes(
            S0=path[0], S1=path[0], E0=path[0], E1=path[0], R_list=frame[None], S_path=path,
            shear_rule=rule,
        )  # fmt: skip
        assert planes.S0r[0, 2, 2] == pytest.approx(sa) and planes.S1r[0, 2, 2] == pytest.approx(
            -sa
        )
        span = np.hypot(*(planes.S0r[0, i, 2] - planes.S1r[0, i, 2] for i in (0, 1)))
        assert span == pytest.approx(2 * ta)  # collinear shear points: chord = diameter


def test_brute_force_and_incremental_circles_agree():
    from multifat.eval.polygon_planes import _minimum_circle_incremental

    rng = np.random.default_rng(3)
    pts = rng.normal(size=(200, 11, 2))
    radius, centre = minimum_circle(pts)
    for i in range(len(pts)):
        r, c = _minimum_circle_incremental(pts[i])
        assert r == pytest.approx(radius[i], rel=1e-10)
        np.testing.assert_allclose(c, centre[i], atol=1e-9)


@pytest.mark.parametrize("name", ["FS", "MWCM", "MATAKE", "MCD"])
def test_polygon_capable_methods_converge_to_their_harmonic_value(name):
    """Whole chain (adapter, plane search, refinement): a densely sampled harmonic path gives the
    harmonic damage of the method, from below, within the O(1/K^2) inscription error."""
    from multifat.imp.experimental_data import stress_to_strain_iso
    from multifat.models.registry import get_models
    from multifat.cli.run import build_R_list, DCMESH_N1, DCMESH_N2

    E, nu = 200000.0, 0.3
    mean, s_sin, s_cos = _tensor(0, 40.0, 0.0), _tensor(0, 250.0, 0.0), _tensor(0, 0.0, 130.0)
    strain = lambda t: stress_to_strain_iso(t, E, nu)  # noqa: E731
    params = dict(E=E, nu=nu, Sy=600.0, Su=900.0, Sigm1=300.0, Taum1=190.0, k_FS=0.6, k_FI=0.3)
    model = get_models([name])[0]
    assert getattr(model, "path_support", None) == "polygon"
    R_list = build_R_list(n1=DCMESH_N1, n2=DCMESH_N2)
    harmonics = dict(
        S_mean=mean, S_sin=s_sin, S_cos=s_cos,
        E_mean=strain(mean), E_sin=strain(s_sin), E_cos=strain(s_cos),
    )  # fmt: skip
    ref = model.evaluate_case(
        S0=mean + s_sin, E0=strain(mean + s_sin), S1=mean - s_sin, E1=strain(mean - s_sin),
        params=params, R_list=R_list, harmonics=harmonics,
    ).values[""]  # fmt: skip
    z = np.zeros((3, 3))
    errors = []
    for k in (6, 12):
        # samples shifted off the ellipse's extreme points, so the polygon is strictly inside
        t = 2 * np.pi * (np.arange(k) + 0.37) / k
        verts = mean + np.sin(t)[:, None, None] * s_sin + np.cos(t)[:, None, None] * s_cos
        path = {"S": verts, "E": np.stack([strain(v) for v in verts])}
        value = model.evaluate_case(
            S0=z, E0=z, S1=z, E1=z, params=params, R_list=R_list, path=path
        ).values[""]
        assert value <= ref * (1 + 1e-9)  # inscribed polygon: never above the harmonic value
        errors.append(1 - value / ref)
    assert 0 < errors[1] < errors[0] / 3  # O(1/K^2): about 1/4 per doubling
    assert errors[1] < 1 - np.cos(np.pi / 12)  # within the inscription bound, 3.4 %

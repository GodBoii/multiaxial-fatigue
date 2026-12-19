"""Closed polygonal load paths read from the optional ``Paths`` sheet (decision d151).

One period of a piecewise-linear test is given by its ordered vertices in the stress components
of the workbook slots (radial ``sigma_xx``, axial ``sigma_yy``, torsion ``tau_xy``)::

    S(t) = (1 - s) S_k + s S_(k+1),   s in [0, 1],   k = 0, ..., K-1,   S_K = S_0

A Dataset row names its path in the optional ``Path`` column. The importer accepts two shapes:

- a *proportional* path (all vertices on one line, one maximum and one minimum along it): the
  load moves back and forth along one segment. Its extrema, mean and every rate-independent
  reduction equal those of the sinusoid between the same end points, so it is stored in the
  single-harmonic form (``S_mean``, ``S_sin``, ``S_cos = 0``) and every model can evaluate it;
- a *convex planar single loop* (vertices in one plane of the component space, in convex
  position, traversed once): stored as a polygon. Only methods with a polygon reduction can
  evaluate it; the others skip the case (``LoadingScopeError``).

Any other path (non-planar, non-convex, self-intersecting, several loops or reversals per
period) needs multiaxial cycle counting and is excluded at import, like loads at different
frequencies.

Repository choices:
  - proportional paths are converted to the equivalent sinusoid (maintainer decision, 18 December
    2026); the waveform is kept in the case metadata;
  - geometric tests use a relative tolerance of 1e-9 of the path size;
  - vertex times are optional; when given they must increase within the period and the last row
    must repeat the first vertex to close it (its time is the period).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np

from multifat.models.errors import LoadingScopeError

#: Header tokens of the ``Paths`` sheet (all tokens of a key must appear in the header).
PATH_COLUMNS = {
    "path": ["path"],
    "vertex": ["vertex"],
    "radial": ["radial"],
    "axial": ["axial"],
    "shear": ["shear"],
}
PATH_OPTIONAL_COLUMNS = {"time": ["time"]}

PATH_TOLERANCE = 1e-9

POLYGON_SCOPE = (
    "polygonal periodic path (Paths sheet): this criterion has no polygon reduction (d151)"
)


class HarmonicsUnavailable(Mapping):
    """Stands for the single-harmonic tensors of a polygon case: any access is out of scope.

    A polygon case has no ``S_mean``/``S_sin``/``S_cos`` and no meaningful pair of load steps.
    Code that does not know about polygons reads them through this object and receives a
    ``LoadingScopeError`` instead of a silent proportional fallback.
    """

    def __init__(self, what: str = "single-harmonic tensors"):
        self._what = what

    def _refuse(self):
        raise LoadingScopeError(f"{POLYGON_SCOPE}; {self._what} are undefined")

    def __getitem__(self, key):
        self._refuse()

    def __iter__(self):
        self._refuse()

    def __len__(self):
        self._refuse()

    def __repr__(self) -> str:
        return f"HarmonicsUnavailable({self._what!r})"


def path_support_of(model) -> str:
    """``"polygon"`` when a model declares a polygon reduction, else ``"harmonic"`` (default)."""
    return getattr(model, "path_support", "harmonic")


def is_polygon_case(case: Mapping) -> bool:
    """True for a case stored as a closed polygonal path (not convertible to one harmonic)."""
    return isinstance(case, Mapping) and "path" in case


@dataclass(frozen=True)
class PathShape:
    """Result of the geometric check of one closed path."""

    kind: str  # "proportional", "polygon" or "excluded"
    reason: str = ""
    upper: np.ndarray | None = None  # proportional: end point with the larger dominant component
    lower: np.ndarray | None = None  # proportional: the other end point


def _cyclic_unique(points: np.ndarray, tol: float) -> np.ndarray:
    """Drop consecutive repeated points (cyclically, so a closing copy of the first goes)."""
    keep = [p for i, p in enumerate(points) if np.linalg.norm(p - points[i - 1]) > tol]
    if not keep:
        return points[:1]
    return np.asarray(keep)


def classify_path(components: np.ndarray) -> PathShape:
    """Classify a closed path given by its vertices as (K, 3) component vectors.

    The vertices are the radial, axial and shear stresses in their workbook order; the segment
    from the last vertex back to the first closes the period.
    """
    pts = np.asarray(components, dtype=float)
    if pts.ndim != 2 or pts.shape[1] != 3 or len(pts) < 2:
        return PathShape("excluded", "a path needs at least two vertices of three components")
    if not np.all(np.isfinite(pts)):
        return PathShape("excluded", "non-finite vertex value")
    centre = pts.mean(axis=0)
    size = float(np.max(np.linalg.norm(pts - centre, axis=1)))
    if size == 0.0:
        return PathShape("excluded", "constant load (no cycle)")
    tol = PATH_TOLERANCE * size
    pts = _cyclic_unique(pts, tol)
    if len(pts) < 2:
        return PathShape("excluded", "constant load (no cycle)")
    _, sing, basis = np.linalg.svd(pts - pts.mean(axis=0))
    rank = int(np.sum(sing > tol * np.sqrt(len(pts))))
    if rank == 1:
        direction = basis[0]
        if direction[np.argmax(np.abs(direction))] < 0:  # dominant component positive
            direction = -direction
        u = (pts - pts.mean(axis=0)) @ direction
        # Turning points of the cyclic sequence (a point continuing in the same direction is
        # not one); a single loop along a line has exactly one maximum and one minimum.
        du = np.diff(np.append(u, u[0]))
        signs = np.sign(du[np.abs(du) > tol])
        turns = int(np.sum(signs != np.roll(signs, 1)))
        if turns != 2:
            return PathShape(
                "excluded", "proportional path with several reversals per period (needs counting)"
            )
        return PathShape("proportional", upper=pts[np.argmax(u)], lower=pts[np.argmin(u)])
    if rank == 3:
        return PathShape("excluded", "non-planar path in the component space (needs counting)")
    plane = (pts - pts.mean(axis=0)) @ basis[:2].T
    # remove vertices in the middle of a straight run
    keep = []
    n = len(plane)
    for k in range(n):
        a, b, c = plane[k - 1], plane[k], plane[(k + 1) % n]
        e1, e2 = b - a, c - b
        cross = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(cross) <= tol * (np.linalg.norm(e1) + np.linalg.norm(e2)):
            if np.dot(e1, e2) < 0:
                return PathShape(
                    "excluded", "path reverses along a straight line (non-convex; needs counting)"
                )
            continue
        keep.append(k)
    poly = plane[keep]
    m = len(poly)
    if m < 3:
        return PathShape("excluded", "degenerate planar path")
    edges = np.roll(poly, -1, axis=0) - poly
    nxt = np.roll(edges, -1, axis=0)
    cross = edges[:, 0] * nxt[:, 1] - edges[:, 1] * nxt[:, 0]
    if not (np.all(cross > 0) or np.all(cross < 0)):
        return PathShape("excluded", "non-convex path (needs counting)")
    turning = np.arctan2(cross, np.sum(edges * nxt, axis=1))
    if abs(abs(float(np.sum(turning))) - 2.0 * np.pi) > 1e-6:
        return PathShape("excluded", "path winds more than once per period (needs counting)")
    return PathShape("polygon")


def read_paths_sheet(ws) -> tuple[dict[str, dict], list[str]]:
    """Read the ``Paths`` worksheet into {path id: {"vertices": (K, 3), "time": (K,) or None}}.

    Returns the paths and a list of contract problems (empty when the sheet is valid). Rows are
    ordered by their ``Vertex`` number within each path.
    """
    rows = list(ws.iter_rows(values_only=True))
    problems: list[str] = []
    header_idx = None
    for i, row in enumerate(rows[:20]):
        cells = [str(c).strip().lower() if c is not None else "" for c in row]
        if any(c.startswith("path") for c in cells) and any("vertex" in c for c in cells):
            header_idx = i
            break
    if header_idx is None:
        return {}, ["Paths sheet: no header row with 'Path' and 'Vertex' columns"]
    header = [str(c).strip().lower() if c is not None else "" for c in rows[header_idx]]

    def column(tokens):
        hits = [j for j, h in enumerate(header) if all(t in h for t in tokens)]
        return hits[0] if hits else None

    cols = {k: column(t) for k, t in PATH_COLUMNS.items()}
    missing = [k for k, c in cols.items() if c is None]
    if missing:
        return {}, [f"Paths sheet: missing column(s) {missing}"]
    t_col = column(PATH_OPTIONAL_COLUMNS["time"])
    raw: dict[str, list] = {}
    for r, row in enumerate(rows[header_idx + 1 :], start=header_idx + 2):
        if all(c is None or str(c).strip() == "" for c in row):
            continue
        pid = row[cols["path"]]
        if pid is None or str(pid).strip() == "":
            problems.append(f"Paths row {r}: empty Path")
            continue
        try:
            vertex = int(row[cols["vertex"]])
            values = [float(row[cols[k]] or 0.0) for k in ("radial", "axial", "shear")]
            time = None if t_col is None or row[t_col] is None else float(row[t_col])
        except (TypeError, ValueError):
            problems.append(f"Paths row {r}: non-numeric Vertex, stress or Time")
            continue
        raw.setdefault(str(pid).strip(), []).append((vertex, values, time, r))
    paths: dict[str, dict] = {}
    for pid, items in raw.items():
        items.sort(key=lambda x: x[0])
        numbers = [x[0] for x in items]
        if len(set(numbers)) != len(numbers):
            problems.append(f"Paths: path {pid!r} repeats a Vertex number")
            continue
        verts = np.asarray([x[1] for x in items], dtype=float)
        times = [x[2] for x in items]
        if all(t is None for t in times):
            time = None
        elif any(t is None for t in times):
            problems.append(f"Paths: path {pid!r} gives Time for some vertices only")
            continue
        else:
            time = np.asarray(times, dtype=float)
            closed = len(verts) > 1 and np.allclose(verts[-1], verts[0], rtol=0, atol=1e-9)
            if not closed:
                problems.append(
                    f"Paths: path {pid!r} with Time must repeat its first vertex as the last row "
                    "(its time is the period)"
                )
                continue
            if not np.all(np.diff(time) > 0):
                problems.append(f"Paths: path {pid!r} Time does not increase")
                continue
            time = time - time[0]
            paths[pid] = {"vertices": verts[:-1], "time": time[:-1], "period": float(time[-1])}
            continue
        if len(verts) > 2 and np.allclose(verts[-1], verts[0], rtol=0, atol=1e-9):
            verts = verts[:-1]  # an explicit closing row without times
        paths[pid] = {"vertices": verts, "time": None, "period": None}
    return paths, problems


def channel_extrema(vertices: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Per-channel (radial, axial, shear) mean and amplitude of a path: mid-range, half range."""
    hi, lo = vertices.max(axis=0), vertices.min(axis=0)
    return 0.5 * (hi + lo), 0.5 * (hi - lo)

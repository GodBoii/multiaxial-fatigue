from __future__ import annotations

from pathlib import Path
import io
from typing import Any, Dict, List, Optional, Tuple, Set
import numpy as np
import math
import re
import pandas as pd
from openpyxl import load_workbook

from multifat.imp.overlays import apply_overlay_to_workbook
from multifat.imp.paths import (
    HarmonicsUnavailable,
    channel_extrema,
    is_polygon_case,
    classify_path,
    read_paths_sheet,
)

#: Default for the ``overlay`` switch of the importers; the command-line tools set it from
#: ``--no-overlay`` so that every workbook load in one run sees the same data.
OVERLAYS_ENABLED = True

from multifat.imp.schema import (
    DATASET_OPTIONAL,
    DATASET_REQUIRED,
    SUMMARY_CONSTANTS,
    SUMMARY_FIELDS,
    ValidationReport,
    WorkbookError,
    find_col,
    is_no_value,
    is_nullish,
    is_yes_value,
    match_constant_columns,
    material_id,
    workbook_files,
    norm_text,
    parse_observation_type,
    to_float_or_none,
    to_float_or_zero,
)


def build_stress_tensor(sig_rad: float, sig_ax: float, tau: float) -> np.ndarray:
    return np.array([[sig_rad, tau, 0.0], [tau, sig_ax, 0.0], [0.0, 0.0, 0.0]], dtype=float)


def stress_to_strain_iso(stress: np.ndarray, E: float | None, nu: float | None) -> np.ndarray:
    if E is None or nu is None:  # strains undefined; stress-only models can still run
        return np.full((3, 3), np.nan)
    sig_xx, sig_yy, sig_zz = stress[0, 0], stress[1, 1], stress[2, 2]
    tau_xy, tau_yz, tau_zx = stress[0, 1], stress[1, 2], stress[2, 0]

    G = E / (2.0 * (1.0 + nu))

    eps_xx = (sig_xx - nu * (sig_yy + sig_zz)) / E
    eps_yy = (sig_yy - nu * (sig_xx + sig_zz)) / E
    eps_zz = (sig_zz - nu * (sig_xx + sig_yy)) / E

    eps_xy = tau_xy / (2.0 * G)
    eps_yz = tau_yz / (2.0 * G)
    eps_zx = tau_zx / (2.0 * G)

    return np.array(
        [[eps_xx, eps_xy, eps_zx], [eps_xy, eps_yy, eps_yz], [eps_zx, eps_yz, eps_zz]],
        dtype=float,
    )


# ---- Summary helpers for the "Average" named cell rule ----
def _get_named_cell_location(wb, defined_name: str) -> Optional[Tuple[str, str]]:
    if defined_name not in wb.defined_names:
        return None
    dn = wb.defined_names[defined_name]
    dests = list(dn.destinations)
    if not dests:
        return None
    return dests[0][0], dests[0][1]


def _find_row_with_text(ws, text: str, search_rows: int = 300) -> Optional[int]:
    tnorm = norm_text(text)
    for r in range(1, search_rows + 1):
        for cell in ws[r]:
            if norm_text(cell.value) == tnorm:
                return r
    return None


def _find_header_row_and_col_indices(
    ws, header_contains: str, search_rows: int = 80
) -> Optional[Tuple[int, int]]:
    """Header row and column of the first cell containing `header_contains`, else None."""
    target = header_contains.lower()
    for r in range(1, search_rows + 1):
        for c_idx, cell in enumerate(ws[r], start=1):
            if target in norm_text(cell.value):
                return r, c_idx
    return None


def _declared_param_names() -> set[str]:
    """Constants declared by registered models (required or optional)."""
    from multifat.models.registry import declared_param_names

    return declared_param_names()


def _check_material(fname: str, m: Dict[str, Any], rep: ValidationReport) -> None:
    """Plausibility warnings on Summary values (never raises)."""
    if m["E_MPa"] is None or m["nu"] is None:
        rep.warnings.append(
            "Summary: E or nu missing; strains are undefined and models that need them are skipped"
        )
    elif not 1e4 <= m["E_MPa"] <= 5e5:
        rep.warnings.append(f"Summary: E = {m['E_MPa']} MPa outside 1e4-5e5 (units?)")
    sy, su = m["Yield_strength_MPa"], m["Tensile_strength_MPa"]
    if sy is not None and su is not None and sy > su:
        rep.warnings.append(f"Summary: yield strength {sy} > tensile strength {su}")
    s1, t1 = m["Tensile_fatigue_limit_MPa"], m["Torsional_fatigue_limit_MPa"]
    if s1 is not None and t1 is not None and not t1 < s1:
        rep.warnings.append(f"Summary: torsional fatigue limit {t1} >= tensile limit {s1}")
    names = {
        "Yield_strength_MPa": "Sy",
        "Tensile_strength_MPa": "Su",
        "Tensile_fatigue_limit_MPa": "Sigm1",
        "Torsional_fatigue_limit_MPa": "Taum1",
        "k_FS": "k_FS",
        "k_FI": "k_FI",
    }
    missing = [v for k, v in names.items() if m.get(k) is None]
    if missing:
        rep.info.append(
            "Summary values missing (models needing them are skipped): " + ", ".join(missing)
        )


#### Extract experimental data from Excel files
def import_experimental_data_grouped_by_material(
    folder: str | Path = "Experimental_Data", verbose: bool = False, overlay: bool | None = None
) -> Dict[str, Any]:
    """
    Import experimental datasets grouped by material (= Excel filename stem).

    Output format (UNCHANGED structure):
      data[material_name] = {
        "material": {...},   # now includes additional material properties
        "cases": {
          case_id: {
            "meta": {"Nf_cycles": float, "row_index": int, "source_file": str},
            node: {
              loadstep: {"stress": 3x3 np.ndarray, "strain": 3x3 np.ndarray}
            }
          },
          ...
        }
      }

    Conventions:
      - node = 1 for plain specimens
      - loadstep 1 = max, loadstep 2 = min
      - Filter Dataset: Notched == No; Run out == No gives the failures (cases),
        Run out == Yes the run-outs (kept apart, never used in fits)
      - Dataset numeric Nulls -> 0.0
      - Most material properties come from the named "Average" row; revised R = -1 fatigue
        limits come from compatible Summary source rows.
    """
    folder = Path(folder)
    files = workbook_files(folder)
    if not files:
        raise FileNotFoundError(f"No .xlsx files found in folder: {folder.resolve()}")
    data: Dict[str, Any] = {}
    for fp in files:
        block = load_material_workbook(fp, verbose=verbose, overlay=overlay)
        for m in block:
            if m in data:
                raise WorkbookError(
                    fp.name, "", "", f"material ID '{m}' already used by another file"
                )
        data.update(block)
    return data


def _alloy_token(name: Any) -> str:
    return re.sub(r"[^a-z0-9]", "", str(name).split("(")[0].lower())


# Declared aliases of a material name, as pairs (name used in a Summary, name it stands for),
# each justified by a decision (d158). A pair matches in both directions, on the alloy token.
#   XC18 <-> CX18: `2_CX18` is the file name of the XC18 of Lasserre & Froustey 1992 (d121).
#   Ti64Al4V <-> Ti6Al4V: the Delahay 2006 row of `1_Ti6Al4V_Meneghetti` names Ti-6Al-4V
#     Ti64Al4V; it is the same nominal alloy, another batch (d108, d112: `Ti6Al4V_Delahay`).
#   42CrMo4_QT <-> 42CrMo4_Santus: the batch was renamed from 42CrMo4_QT (d112).
# S65A and SAE 52100 are not aliases: d124 keeps the file name S65A for Bomas' SAE 52100,
# a different steel from Gough's S65A, so that identity warning stays a review cue.
MATERIAL_NAME_ALIASES: tuple[tuple[str, str], ...] = (
    ("XC18", "CX18"),
    ("Ti64Al4V", "Ti6Al4V"),
    ("42CrMo4_QT", "42CrMo4_Santus"),
)


def _with_aliases(tokens: set[str]) -> set[str]:
    """Alloy tokens extended by the declared aliases (MATERIAL_NAME_ALIASES)."""
    out = set(tokens)
    for alias, target in MATERIAL_NAME_ALIASES:
        pair = {_alloy_token(alias), _alloy_token(target)}
        if out & pair:
            out |= pair
    return out


def _names_agree(declared: Any, material: str) -> bool:
    """True when a Summary material name names the workbook's material or its batch base.

    A batch ID is the nominal material followed by ``_<first author or project>`` (d112), so the
    workbook ID is also compared without its last ``_`` segment; the Summary name is compared
    whole, so two different batch names of one material still disagree (d158).
    """
    own = {_alloy_token(material)}
    if "_" in material:
        own.add(_alloy_token(material.rsplit("_", 1)[0]))
    return bool(_with_aliases({_alloy_token(declared)}) & _with_aliases(own))


# Author groups declared compatible for averaging R = -1 Summary fatigue limits, per material
# ID: each entry is a set of normalised author cells (see `_author_group`) that form one batch
# (d158). Tests by different author groups are different batches (d101); its one exception,
# Santus 2018 and Benedetti 2022 (`42CrMo4_Santus`, d101, d105), needs no entry: only the
# Benedetti row of that Summary carries R = -1 limits, so nothing is averaged across them.
COMPATIBLE_LIMIT_AUTHORS: dict[str, tuple[frozenset[str], ...]] = {}


def _author_group(raw: Any) -> str:
    """Normalised Authors cell: case-folded, without "et al." and punctuation."""
    if is_nullish(raw):
        return ""
    text = str(raw).strip().casefold()
    text = re.sub(r"\bet\s+al\b\.?", " ", text)
    text = re.sub(r"[^\w\s]", " ", text)
    return " ".join(text.split())


def _cross_author_issue(material: str, key: str, compatible: list[dict]) -> str | None:
    """Diagnostic when the averaged R = -1 rows of one limit come from different authors (d158)."""
    declared = COMPATIBLE_LIMIT_AUTHORS.get(material, ())
    groups: dict[Any, list[dict]] = {}
    for item in compatible:
        group = _author_group(item.get("authors"))
        batch = next((g for g in declared if group in g), group)
        groups.setdefault(batch, []).append(item)
    if len(groups) < 2:
        return None
    parts = "; ".join(
        f"{item['value_MPa']:g} MPa (row {item['excel_row']}, "
        f"{item.get('authors') if not is_nullish(item.get('authors')) else 'no authors'})"
        for items in groups.values()
        for item in items
    )
    return (
        f"{key} is averaged across {len(groups)} author groups: {parts}; tests by different "
        "authors are different batches (d101), so the sources need review or a declaration "
        "in COMPATIBLE_LIMIT_AUTHORS (d158)"
    )


def _summary_sources(ws, header_row: int, avg_row: int) -> list[dict]:
    """Source rows of the Summary (between the header and the Average row), by header."""
    heads = [str(c.value).strip() if c.value is not None else "" for c in ws[header_row]]
    rows = []
    for row_number, values in enumerate(
        ws.iter_rows(min_row=header_row + 1, max_row=avg_row - 1, values_only=True),
        start=header_row + 1,
    ):
        if any(not is_nullish(value) for value in values):
            rows.append({"_row": row_number, **{h: v for h, v in zip(heads, values) if h}})
    return rows


# Optional Summary column "Material class" (issue #176): the material family, which decides
# whether family-specific empirical estimates (the uniform material law, steel form) may be
# applied. Recorded only when declared, so undeclared workbooks keep their dataset fingerprint.
MATERIAL_CLASS_HEADERS = ("material class",)
MATERIAL_CLASSES = {
    "steel": "steel",
    "cast iron": "cast iron",
    "aluminium alloy": "aluminium alloy",
    "aluminum alloy": "aluminium alloy",
    "titanium alloy": "titanium alloy",
    "other": "other",
}


def summary_material_class(ws, header_row: int, avg_row: int) -> tuple[str | None, str | None]:
    """Declared material class of a Summary (value, issue); (None, None) when not declared.

    Read from the source rows and the Average row; one recognised value is required.
    """
    heads = {norm_text(c.value): i for i, c in enumerate(ws[header_row], start=1) if c.value}
    column = next((heads[h] for h in MATERIAL_CLASS_HEADERS if h in heads), None)
    if column is None:
        return None, None
    raw = [
        ws.cell(row=r, column=column).value
        for r in range(header_row + 1, avg_row + 1)
        if not is_nullish(ws.cell(row=r, column=column).value)
    ]
    if not raw:
        return None, None
    found = {MATERIAL_CLASSES.get(norm_text(v)) for v in raw}
    if None in found:
        bad = sorted({str(v) for v in raw if MATERIAL_CLASSES.get(norm_text(v)) is None})
        return None, (
            f"material class {bad} not recognised (use one of "
            f"{sorted(set(MATERIAL_CLASSES.values()))})"
        )
    if len(found) > 1:
        return None, f"material class differs between Summary rows: {sorted(found)}"
    return found.pop(), None


# Optional Summary column: how the axial R = -1 fatigue limit of a source row was obtained.
# FatPy's nomenclature separates push-pull (fat_lim_ten_m1) from bending (fat_lim_ben_m1); a
# bending limit is usually higher than the push-pull one (stress gradient), so the distinction is
# recorded with every source. Matched on the normalised header (it must not contain "tensile
# fatigue limit", the substring that locates the limit values).
AXIAL_LIMIT_LOADING_HEADERS = ("axial fatigue limit loading",)
AXIAL_LIMIT_LOADINGS = {
    "push-pull": "push-pull",
    "push pull": "push-pull",
    "tension-compression": "push-pull",
    "tension": "push-pull",
    "axial": "push-pull",
    "rotating bending": "rotating bending",
    "plane bending": "plane bending",
    "bending": "bending",
}


def axial_limit_loading_value(raw) -> str | None:
    """Normalised loading of an axial fatigue limit; None when not recorded or not recognised."""
    if is_nullish(raw):
        return None
    return AXIAL_LIMIT_LOADINGS.get(norm_text(raw))


def axial_limit_loading(block: dict) -> str | None:
    """Loading behind the selected Sigm1: one value, "mixed" for several, None if unrecorded."""
    sources = (block.get("fatigue_limit_sources") or {}).get("Sigm1") or []
    found = {s.get("loading") for s in sources}
    if None in found or not found:
        return None
    return found.pop() if len(found) == 1 else "mixed"


def _summary_fatigue_limits(
    material: str, ws, header_row: int, avg_row: int
) -> tuple[list[str], dict[str, str], dict[str, float], dict[str, list[dict]]]:
    """Select R = -1 amplitudes from revised Summary rows, retaining every contributing source."""
    headers = {norm_text(c.value): str(c.value).strip() for c in ws[header_row] if c.value}
    if "stress ratio r" not in headers:
        return [], {}, {}, {}
    ratio_column = headers["stress ratio r"]
    material_column = headers.get("material name", "Material name")
    cycles_column = next(
        (name for key, name in headers.items() if key.startswith("number of cycles")), None
    )
    sources = _summary_sources(ws, header_row, avg_row)
    declared = [str(r.get(material_column, "")).strip() for r in sources]
    declared = [name for name in declared if name and norm_text(name) != "null"]
    identity: list[str] = []
    if any(not _names_agree(n, material) for n in declared):
        identity.append(
            f"file material {material} conflicts with Summary names {declared}; "
            "fatigue limits are read from this workbook, but source identity needs review"
        )
    loading_column = next((headers[h] for h in AXIAL_LIMIT_LOADING_HEADERS if h in headers), None)
    issues: dict[str, str] = {}
    selected: dict[str, float] = {}
    provenance: dict[str, list[dict]] = {}
    for key, label in (
        ("Sigm1", "tensile fatigue limit"),
        ("Taum1", "torsional fatigue limit"),
    ):
        column = next((name for head, name in headers.items() if label in head), None)
        if column is None:
            continue
        present = []
        compatible = []
        for row in sources:
            raw_value = row.get(column)
            value = to_float_or_none(raw_value)
            if value is None:
                continue
            present.append(row)
            stress_ratio = to_float_or_none(row.get(ratio_column))
            if (
                math.isfinite(value)
                and value > 0
                and not (
                    isinstance(raw_value, str)
                    and raw_value.lstrip().startswith((">", "<", "\u2265", "\u2264"))
                )
                and stress_ratio is not None
                and math.isfinite(stress_ratio)
                and math.isclose(stress_ratio, -1.0, rel_tol=0.0, abs_tol=1e-6)
            ):
                compatible.append(
                    {
                        "excel_row": row["_row"],
                        "value_MPa": value,
                        "stress_ratio": stress_ratio,
                        "reference_cycles": to_float_or_none(row.get(cycles_column)),
                        "material_name": row.get(material_column),
                        "reference": row.get("Article DOI / Reference"),
                        "authors": row.get("Authors"),
                    }
                )
                if key == "Sigm1":
                    raw_loading = row.get(loading_column) if loading_column else None
                    loading = axial_limit_loading_value(raw_loading)
                    if loading is None and not is_nullish(raw_loading):
                        identity.append(
                            f"row {row['_row']}: axial fatigue limit loading {raw_loading!r} not "
                            f"recognised (use one of {sorted(set(AXIAL_LIMIT_LOADINGS.values()))})"
                        )
                    compatible[-1]["loading"] = loading
        if compatible:
            selected[key] = math.fsum(item["value_MPa"] for item in compatible) / len(compatible)
            provenance[key] = compatible
            # The average is kept; a cross-author mean is a batch-identity question (d101), so
            # it is reported with the identity issues, which never discard a property (d158).
            cross_author = _cross_author_issue(material, key, compatible)
            if cross_author is not None:
                identity.append(cross_author)
        elif present:
            issues[key] = "no usable R = -1 source fatigue limit; the Summary average is not used"
    return identity, issues, selected, provenance


def load_material_workbook(
    fp: str | Path,
    verbose: bool = False,
    report: ValidationReport | None = None,
    overlay: bool | None = None,
) -> Dict[str, Any]:
    """Import one workbook; returns {material_name: block} as the folder importer does.

    Contract violations raise WorkbookError (see docs/workbook-format.md); soft issues are
    recorded in `report` when given. With `overlay` the declared corrections of the file
    (imp/overlays.py) are applied in memory; `overlay=False` gives the workbook as supplied.
    """
    fp = Path(fp)
    material_name = material_id(fp.stem)  # file stem without an ordering prefix
    rep = report if report is not None else ValidationReport(file=fp.name)
    rep.material = material_name

    wb = load_workbook(fp, data_only=True)
    for sheet in ("Summary", "Dataset"):
        if sheet not in wb.sheetnames:
            raise WorkbookError(fp.name, sheet, "", f"missing sheet '{sheet}'")
    if overlay is None:
        overlay = OVERLAYS_ENABLED
    overlay_id = apply_overlay_to_workbook(wb, fp, report=rep) if overlay else None
    dataset_source: Any = fp
    if overlay_id is not None:
        rep.info.append(
            f"assumptions applied: {overlay_id['name']} ({overlay_id['operations']} operations)"
        )
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        dataset_source = buffer
    ws = wb["Summary"]

    # Summary columns by header substring; only E and nu are required at load time.
    col_map: Dict[str, Optional[int]] = {}
    header_row: Optional[int] = None
    for key, (header_substring, required) in SUMMARY_FIELDS.items():
        found = _find_header_row_and_col_indices(ws, header_substring, search_rows=80)
        if found is None:
            if required:
                raise WorkbookError(
                    fp.name,
                    "Summary",
                    "header",
                    f"no column header containing '{header_substring}'",
                )
            col_map[key] = None
            continue
        r, c = found
        col_map[key] = c
        header_row = r if header_row is None else max(header_row, r)

    avg_loc = _get_named_cell_location(wb, "Average")
    avg_row = None
    if avg_loc is not None:
        avg_sheet, avg_cell = avg_loc
        ws_avg = wb[avg_sheet]
        cell_obj = ws_avg[avg_cell]
        val_num = to_float_or_none(cell_obj.value)
        avg_row = (
            int(round(val_num)) if (val_num is not None and val_num > 0) else int(cell_obj.row)
        )
    else:
        avg_row = _find_row_with_text(ws, "Average", search_rows=300)

    if avg_row is None:
        raise WorkbookError(fp.name, "Summary", "", "no row labelled 'Average' (material values)")

    def _value(key: str) -> Optional[float]:
        c = col_map.get(key)
        return None if c is None else to_float_or_none(ws.cell(row=avg_row, column=c).value)

    # --- Extract material properties from Summary at avg_row ---
    E_file = _value("E_MPa")
    nu_file = _value("nu")

    # Missing E or nu leaves strains undefined (stress-only models still run); a supplied
    # implausible value is a contract violation.
    if E_file is not None and E_file <= 0:
        raise WorkbookError(
            fp.name, "Summary", f"row {avg_row}", f"Young's modulus is not positive (got {E_file})"
        )
    if nu_file is not None and not (0.0 < nu_file < 0.6):
        raise WorkbookError(
            fp.name,
            "Summary",
            f"row {avg_row}",
            f"Poisson's ratio is missing/invalid or not plausible (got {nu_file})",
        )

    # Optional constants: whole-header match (units suffix ignored), see schema.SUMMARY_CONSTANTS.
    headers = [cell.value for cell in ws[header_row]] if header_row is not None else []
    const_cols = match_constant_columns(headers, SUMMARY_CONSTANTS)

    def _read_opt(key: str) -> Optional[float]:
        c = const_cols.get(key)
        return None if c is None else to_float_or_none(ws.cell(row=avg_row, column=c).value)

    # Any other column named after a constant declared by a registered model.
    known = set(SUMMARY_CONSTANTS) | {"E", "nu", "Sy", "Su", "Sigm1", "Taum1", "k_FS", "k_FI"}
    extra_names = {n: (n.lower(),) for n in _declared_param_names() - known}
    extra = {}
    for key, c in match_constant_columns(headers, extra_names).items():
        v = to_float_or_none(ws.cell(row=avg_row, column=c).value)
        if v is not None:
            extra[key] = v

    if verbose:
        print(f"[{fp.name}] material='{material_name}' -> E={E_file} MPa, nu={nu_file}")

    # Dataset
    df = pd.read_excel(dataset_source, sheet_name="Dataset", engine="openpyxl")
    paths: Dict[str, dict] = {}
    if "Paths" in wb.sheetnames:  # closed polygonal paths, decision d151
        paths, path_problems = read_paths_sheet(wb["Paths"])
        if path_problems:
            raise WorkbookError(fp.name, "Paths", "", "; ".join(path_problems))

    cols: Dict[str, Optional[str]] = {}
    for key, tokens in DATASET_REQUIRED.items():
        try:
            cols[key] = find_col(list(df.columns), tokens)
        except KeyError:
            raise WorkbookError(
                fp.name, "Dataset", "header", f"no column whose header contains all of {tokens}"
            ) from None
    # Optional out-of-phase columns: phases in degrees with respect to axial.
    # If not present in a workbook, we fall back to 0° (in-phase).
    for key, tokens in DATASET_OPTIONAL.items():
        try:
            cols[key] = find_col(list(df.columns), tokens)
        except KeyError:
            cols[key] = None
    col_Nf, col_notch, col_run = cols["Nf"], cols["notched"], cols["runout"]
    col_mr, col_ar, col_max, col_aax = (
        cols[k] for k in ("mean_rad", "amp_rad", "mean_ax", "amp_ax")
    )
    col_ms, col_as = cols["mean_sh"], cols["amp_sh"]
    col_pr, col_pt, col_pa = cols["phase_rad"], cols["phase_tor"], cols["phase_ax"]
    revised = col_pa is not None
    freq_cols = {
        "radial": cols["freq_rad"],
        "axial": cols["freq_ax"],
        "torsional": cols["freq_tor"],
    }

    material: Dict[str, Any] = {
        "E_MPa": E_file,
        "nu": nu_file,
        "Yield_strength_MPa": _value("Yield_strength_MPa"),
        "Tensile_strength_MPa": _value("Tensile_strength_MPa"),
        "Tensile_fatigue_limit_MPa": _value("Tensile_fatigue_limit_MPa"),
        "Torsional_fatigue_limit_MPa": _value("Torsional_fatigue_limit_MPa"),
        "Tensile_fatigue_R0_MPa": _read_opt("Sig0"),
        "Torsional_fatigue_R0_MPa": _read_opt("Tau0"),
        "k_FS": _value("k_FS"),
        "k_FI": _value("k_FI"),
    }
    # Optional fatigue properties and model constants
    for key in SUMMARY_CONSTANTS:
        if key not in ("Sig0", "Tau0"):
            material[key] = _read_opt(key)
    material["extra"] = extra
    identity_issues, property_issues, selected_limits, limit_sources = _summary_fatigue_limits(
        material_name, ws, header_row, avg_row
    )
    material_class, class_issue = summary_material_class(ws, header_row, avg_row)
    if material_class is not None:
        material["material_class"] = material_class
    if class_issue is not None:
        identity_issues.append(class_issue)
    limit_keys = {
        "Sigm1": "Tensile_fatigue_limit_MPa",
        "Taum1": "Torsional_fatigue_limit_MPa",
    }
    revised_summary = any(norm_text(c.value) == "stress ratio r" for c in ws[header_row])
    for key, field in limit_keys.items():
        if key in selected_limits:
            material[field] = selected_limits[key]
            rows = ", ".join(str(item["excel_row"]) for item in limit_sources[key])
            rep.info.append(f"Summary: {key} is the mean of compatible R = -1 source rows {rows}")
        else:
            if revised_summary and material[field] is not None:
                property_issues.setdefault(
                    key, "no usable R = -1 source fatigue limit; the Summary average is not used"
                )
            if key in property_issues:
                material["flagged_" + field] = material[field]
                material[field] = None
    _check_material(fp.name, material, rep)
    rep.warnings += [f"Summary: {t}" for t in identity_issues]
    rep.warnings += [f"Summary: {k}: {t}" for k, t in property_issues.items()]
    data: Dict[str, Any] = {
        material_name: {
            "material": material,
            "cases": {},
            "runouts": {},
            "source": {
                "workbook": fp.as_posix(),
                "format": "revised" if revised else "legacy",
                "summary_average_row": avg_row,
            },
            "identity_issues": identity_issues,
            "property_issues": property_issues,
            "fatigue_limit_sources": limit_sources,
            "excluded_observations": [],
            "overlay": overlay_id,
        }
    }
    excluded = data[material_name]["excluded_observations"]

    dropped = dict.fromkeys(
        ["notched", "run-out", "unrecognised Notched", "unrecognised Run out", "Nf <= 0"], 0
    )
    coerced = 0
    stress_cols = [col_mr, col_ar, col_max, col_aax, col_ms, col_as]
    case_id = 0
    runout_id = 0
    for idx, row in df.iterrows():
        if not is_no_value(row[col_notch]):
            dropped["notched" if is_yes_value(row[col_notch]) else "unrecognised Notched"] += 1
            continue
        is_runout = is_yes_value(row[col_run])
        if not (is_runout or is_no_value(row[col_run])):
            dropped["unrecognised Run out"] += 1
            continue

        Nf = to_float_or_zero(row[col_Nf])
        if Nf <= 0:
            dropped["Nf <= 0"] += 1
            continue
        declared = None
        if cols["observation_type"] is not None:
            where = f"row {int(idx) + 2}"
            try:
                declared = parse_observation_type(row[cols["observation_type"]])
            except ValueError as exc:
                raise WorkbookError(fp.name, "Dataset", where, str(exc)) from None
            if declared is not None and (declared != "failure") != is_runout:
                raise WorkbookError(
                    fp.name,
                    "Dataset",
                    where,
                    f"Observation type {declared!r} contradicts Run out "
                    f"{'Yes' if is_runout else 'No'} (d113: failure <-> No; run-out or "
                    "fatigue limit <-> Yes)",
                )

        raw_specimen = row[cols["specimen"]] if cols["specimen"] is not None else None
        specimen = "" if is_nullish(raw_specimen) else str(raw_specimen).strip()
        status = "runout" if is_runout else "failure"

        def exclude(reason: str) -> None:
            excluded.append(
                {
                    "excel_row": int(idx) + 2,
                    "specimen_id": specimen,
                    "reason": reason,
                    "test_status": status,
                }
            )

        n_empty = sum(to_float_or_none(row[c]) is None for c in stress_cols)
        if revised and n_empty:
            # Revised format: an empty stress cell is unknown loading, not an inactive component.
            exclude("missing stress component")
            continue
        coerced += n_empty
        mr = to_float_or_zero(row[col_mr])
        ar = to_float_or_zero(row[col_ar])
        ma = to_float_or_zero(row[col_max])
        aa = to_float_or_zero(row[col_aax])
        ms = to_float_or_zero(row[col_ms])
        aS = to_float_or_zero(row[col_as])
        if min(ar, aa, aS) < 0:
            rep.warnings.append(f"Dataset row {int(idx) + 2}: negative stress amplitude")

        # -----------------------------
        # Out-of-phase support (single-harmonic sinusoidal loading)
        #
        # Excel provides phase shifts (deg) for radial and torsional loads
        # w.r.t. axial. We store a compact *harmonic* representation:
        #   S(t) = S_mean + S_sin*sin(ωt) + S_cos*cos(ωt)
        # and the same for strain (linear elastic here).
        #
        # This preserves the existing 2-loadstep tensors (sigma_max/min)
        # for backward compatibility, while enabling an evaluator-side
        # correction for shear amplitude on any candidate plane.
        # -----------------------------
        phi_r_deg = to_float_or_zero(row[col_pr]) if col_pr is not None else 0.0
        phi_t_deg = to_float_or_zero(row[col_pt]) if col_pt is not None else 0.0
        if col_pa is not None:  # phases are relative to the axial load
            phi_a_deg = to_float_or_zero(row[col_pa])
            phi_r_deg -= phi_a_deg
            phi_t_deg -= phi_a_deg

        freq_text = {
            k: ("" if is_nullish(row[c]) else str(row[c]))
            for k, c in freq_cols.items()
            if c is not None
        }
        path_id = None
        if cols["path"] is not None and not is_nullish(row[cols["path"]]):
            path_id = str(row[cols["path"]]).strip()
        if path_id is not None:
            # Decision d151: the row's load is one period of a closed polygonal path.
            where = f"row {int(idx) + 2}"
            if path_id not in paths:
                raise WorkbookError(
                    fp.name, "Dataset", where, f"Path {path_id!r} is not in the Paths sheet"
                )
            path_spec = paths[path_id]
            p_mean = to_float_or_zero(row[cols["mean_p"]]) if cols["mean_p"] is not None else 0.0
            p_amp = to_float_or_zero(row[cols["amp_p"]]) if cols["amp_p"] is not None else 0.0
            if p_mean or p_amp:
                exclude("internal pressure with a polygonal path (not supported)")
                continue
            path_mean, path_amp = channel_extrema(path_spec["vertices"])
            row_mean, row_amp = np.array([mr, ma, ms]), np.array([ar, aa, aS])
            scale = max(float(np.max(np.abs(path_spec["vertices"]))), 1.0)
            if not (
                np.allclose(path_mean, row_mean, rtol=0, atol=1e-6 * scale)
                and np.allclose(path_amp, row_amp, rtol=0, atol=1e-6 * scale)
            ):
                raise WorkbookError(
                    fp.name,
                    "Dataset",
                    where,
                    f"mean and amplitude columns {row_mean.tolist()}, {row_amp.tolist()} do not "
                    f"match the mid-range and half range of path {path_id!r} "
                    f"{path_mean.tolist()}, {path_amp.tolist()}",
                )
            shape = classify_path(path_spec["vertices"])
            if shape.kind == "excluded":
                exclude(f"polygonal path {path_id!r}: {shape.reason}")
                continue
            path_meta = {
                "path_id": path_id,
                "path_kind": shape.kind,
                "path_vertices": int(len(path_spec["vertices"])),
            }
            if shape.kind == "proportional":
                # Same segment and extrema as the sinusoid between the end points (d151).
                upper = build_stress_tensor(*shape.upper)
                lower = build_stress_tensor(*shape.lower)
                sigma_mean, sigma_amp = 0.5 * (upper + lower), 0.5 * (upper - lower)
                zero = np.zeros((3, 3))
                block = {
                    "meta": {
                        "Nf_cycles": float(Nf),
                        "row_index": int(idx),
                        "source_file": fp.name,
                        "phase_rad_deg": 0.0,
                        "phase_tor_deg": 0.0,
                        "test_status": status,
                        "specimen_id": specimen,
                        "excel_row": int(idx) + 2,
                        "frequency_text": freq_text,
                        "observation_type": declared,
                        **path_meta,
                    },
                    1: {
                        1: {
                            "stress": upper,
                            "strain": stress_to_strain_iso(upper, E_file, nu_file),
                        },
                        2: {
                            "stress": lower,
                            "strain": stress_to_strain_iso(lower, E_file, nu_file),
                        },
                    },
                    "harmonics": {
                        "S_mean": sigma_mean,
                        "S_sin": sigma_amp,
                        "S_cos": zero.copy(),
                        "E_mean": stress_to_strain_iso(sigma_mean, E_file, nu_file),
                        "E_sin": stress_to_strain_iso(sigma_amp, E_file, nu_file),
                        "E_cos": stress_to_strain_iso(zero, E_file, nu_file),
                    },
                }
            else:
                stresses = np.stack([build_stress_tensor(*v) for v in path_spec["vertices"]])
                block = {
                    "meta": {
                        "Nf_cycles": float(Nf),
                        "row_index": int(idx),
                        "source_file": fp.name,
                        "test_status": status,
                        "specimen_id": specimen,
                        "excel_row": int(idx) + 2,
                        "frequency_text": freq_text,
                        "observation_type": declared,
                        **path_meta,
                    },
                    1: HarmonicsUnavailable("load-step tensors"),
                    "harmonics": HarmonicsUnavailable(),
                    "path": {
                        "S": stresses,
                        "E": np.stack([stress_to_strain_iso(t, E_file, nu_file) for t in stresses]),
                        "time": None if path_spec["time"] is None else path_spec["time"].copy(),
                        "period": path_spec["period"],
                    },
                }
            if is_runout:
                data[material_name]["runouts"][runout_id] = block
                runout_id += 1
            else:
                data[material_name]["cases"][case_id] = block
                case_id += 1
            continue
        active = {"radial": ar, "axial": aa, "torsional": aS}
        known = [
            to_float_or_none(row[c])
            for k, c in freq_cols.items()
            if c is not None and active[k] != 0 and to_float_or_none(row[c]) is not None
        ]
        if known and not np.allclose(known, known[0]):
            exclude("different loading frequencies on active components (single-harmonic model)")
            continue
        p_mean = to_float_or_zero(row[cols["mean_p"]]) if cols["mean_p"] is not None else 0.0
        p_amp = to_float_or_zero(row[cols["amp_p"]]) if cols["amp_p"] is not None else 0.0
        if (p_mean or p_amp) and not (mr or ar):
            exclude("internal pressure not converted to hoop stress")
            continue

        phi_r = math.radians(float(phi_r_deg))
        phi_t = math.radians(float(phi_t_deg))

        sigma_mean = build_stress_tensor(mr, ma, ms)

        # Decompose each sinusoid with phase shift into sin/cos parts:
        #   A*sin(ωt+φ) = (A*cosφ)*sin(ωt) + (A*sinφ)*cos(ωt)
        sigma_sin = build_stress_tensor(ar * math.cos(phi_r), aa, aS * math.cos(phi_t))
        sigma_cos = build_stress_tensor(ar * math.sin(phi_r), 0.0, aS * math.sin(phi_t))

        eps_mean = stress_to_strain_iso(sigma_mean, E_file, nu_file)
        eps_sin = stress_to_strain_iso(sigma_sin, E_file, nu_file)
        eps_cos = stress_to_strain_iso(sigma_cos, E_file, nu_file)

        # max/min
        sigma_max = build_stress_tensor(mr + ar, ma + aa, ms + aS)
        sigma_min = build_stress_tensor(mr - ar, ma - aa, ms - aS)

        eps_max = stress_to_strain_iso(sigma_max, E_file, nu_file)
        eps_min = stress_to_strain_iso(sigma_min, E_file, nu_file)

        block = {
            "meta": {
                "Nf_cycles": float(Nf),
                "row_index": int(idx),
                "source_file": fp.name,
                "phase_rad_deg": float(phi_r_deg),
                "phase_tor_deg": float(phi_t_deg),
                "test_status": status,
                "specimen_id": specimen,
                "excel_row": int(idx) + 2,
                "frequency_text": freq_text,
                "observation_type": declared,
            },
            1: {
                1: {"stress": sigma_max, "strain": eps_max},
                2: {"stress": sigma_min, "strain": eps_min},
            },
            "harmonics": {
                "S_mean": sigma_mean,
                "S_sin": sigma_sin,
                "S_cos": sigma_cos,
                "E_mean": eps_mean,
                "E_sin": eps_sin,
                "E_cos": eps_cos,
            },
        }
        if is_runout:
            data[material_name]["runouts"][runout_id] = block
            runout_id += 1
            continue
        data[material_name]["cases"][case_id] = block
        case_id += 1

    rep.info.append(f"Dataset rows: {len(df)}, kept: {case_id} failures, {runout_id} run-outs")
    for reason, n in dropped.items():
        if n:
            (rep.warnings if reason.startswith("unrecognised") else rep.info).append(
                f"rows dropped ({reason}): {n}"
            )
    if coerced:
        rep.info.append(f"empty/Null stress cells read as 0: {coerced}")
    for reason in dict.fromkeys(e["reason"] for e in excluded):
        n = sum(e["reason"] == reason for e in excluded)
        rep.warnings.append(f"rows excluded ({reason}): {n}")
    if case_id == 0 and runout_id == 0:
        rep.errors.append("no usable test rows (plain, Nf > 0)")
    elif case_id == 0:
        rep.info.append(f"no plain failures: {runout_id} run-outs only")

    if verbose:
        print(f"[{material_name}] cases kept: {case_id}")

    # tests behind constants supplied in the Summary (d156): design rows for every method
    from multifat.imp.design_basis import resolve_design_basis

    data[material_name]["design_basis"] = resolve_design_basis(fp, data[material_name])
    return data


#### Extract tensors
def extract_tensor(
    data: Dict[str, Any],
    material: str,
    case_id: int,
    node: int = 1,
    include_harmonics: bool = False,
    source_key: str = "cases",
) -> (
    Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]
    | Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, Dict[str, Any]]
):
    """
    Extract tensors from the nested experimental-data dict.

    Convention (legacy / kept for backward compatibility):
      loadstep 1 = max (step 1)
      loadstep 2 = min (step 2)

    Out-of-phase support
    -------------------
    If ``include_harmonics=True``, this also returns a 5th element: a dict
    with a compact single-harmonic representation:

      S(t) = S_mean + S_sin*sin(ωt) + S_cos*cos(ωt)
      E(t) = E_mean + E_sin*sin(ωt) + E_cos*cos(ωt)

    When phase columns are not present in the Excel sheet, the importer stores
    a default in-phase cycle (S_cos=0, E_cos=0).
    """
    case = data[material][source_key][case_id]

    S0 = np.asarray(case[node][1]["stress"], dtype=float)
    E0 = np.asarray(case[node][1]["strain"], dtype=float)
    S1 = np.asarray(case[node][2]["stress"], dtype=float)
    E1 = np.asarray(case[node][2]["strain"], dtype=float)

    # Optional sanity check
    for name, A in [("S0", S0), ("E0", E0), ("S1", S1), ("E1", E1)]:
        if A.shape != (3, 3):
            raise ValueError(f"{name} must be (3,3), got {A.shape}")

    if not include_harmonics:
        return S0, E0, S1, E1

    harmonics = case.get("harmonics", None)
    if harmonics is None:
        z = np.zeros((3, 3), dtype=float)
        harmonics = {
            "S_mean": 0.5 * (S0 + S1),
            "S_sin": 0.5 * (S0 - S1),
            "S_cos": z.copy(),
            "E_mean": 0.5 * (E0 + E1),
            "E_sin": 0.5 * (E0 - E1),
            "E_cos": z.copy(),
        }

    return S0, E0, S1, E1, harmonics


#### Extract material data
def get_material_properties(data: Dict[str, Any], material: str) -> Dict[str, Any]:
    """
    Return the material properties dictionary for a given material name.

    This keeps extract_tensor working unchanged, because the structure of data is preserved:
      data[material]["material"] is still where material properties live.
    """
    if material not in data:
        raise KeyError(f"Material '{material}' not found. Available: {list(data.keys())}")
    return data[material]["material"]


#### Extract sub-dataset for uniaxial tension with R=-1
DESIGN_RTOL_R = 1e-3  # tolerance on R = -1 of a design test, shared by every selector (#77)
_COMPONENT = {"tension": (1, 1), "torsion": (0, 1)}  # axial sigma_yy, torsion tau_xy


def design_test_ratio(
    case: Dict[str, Any],
    loading: str,
    *,
    node: int = 1,
    rtol_other: float = 1e-3,
    atol: float = 1e-6,
) -> float:
    """Stress ratio R of a uniaxial tension or pure torsion case; NaN for any other case.

    The only stress is sigma_yy (``loading="tension"``) or tau_xy (``"torsion"``): every other
    component of both load steps stays below ``rtol_other`` times the peak value plus ``atol``.
    R = min / max of that component over the two load steps, whatever their order, and the peak
    must be positive. The one definition of the "fully reversed uniaxial tests" (#77): the master
    curve, the Basquin constants and the calibration of the plane constants all select with it.
    """
    if is_polygon_case(case):  # a non-proportional polygon is never a uniaxial test (d151)
        return float("nan")
    i, j = _COMPONENT[loading]
    steps = [np.asarray(case[node][k]["stress"], dtype=float) for k in (1, 2)]
    v_max = max(float(S[i, j]) for S in steps)
    v_min = min(float(S[i, j]) for S in steps)
    if abs(v_max) < atol or v_max <= 0.0:
        return float("nan")
    for S in steps:
        rest = S.copy()
        rest[i, j] = rest[j, i] = 0.0
        if float(np.max(np.abs(rest))) > rtol_other * v_max + atol:
            return float("nan")
    return v_min / v_max


def is_design_test(
    case: Dict[str, Any],
    loading: str,
    *,
    r_target: Optional[float] = -1.0,
    rtol_R: float = DESIGN_RTOL_R,
    atol_R: float = 1e-6,
    node: int = 1,
    rtol_other: float = 1e-3,
    atol: float = 1e-6,
) -> bool:
    """True for a uniaxial tension or pure torsion case at R = r_target (any R when None)."""
    R = design_test_ratio(case, loading, node=node, rtol_other=rtol_other, atol=atol)
    if not np.isfinite(R):
        return False
    return r_target is None or bool(np.isclose(R, r_target, rtol=rtol_R, atol=atol_R))


def extract_uniaxial_tension(
    data: Dict[str, Any],
    *,
    node: int = 1,
    rtol_R: float = DESIGN_RTOL_R,
    atol_R: float = 1e-6,
    rtol_uniax: float = 1e-3,
    atol_uniax: float = 1e-6,
) -> Dict[str, Any]:
    """
    Extract experimental points corresponding to *uniaxial tensile loading* with *R = -1*.

    This works solely from the already-stored max/min stress tensors in `data` and DOES NOT
    change the data structure.

    Assumptions:
      - AXIAL stress is stored in sigma_yy (stress[1,1])
      - loadstep 1 = max, loadstep 2 = min

    Selection criteria (per case):
      1) R_axial = sigma_yy(min) / sigma_yy(max) ≈ -1
      2) Uniaxial check: all stress components except sigma_yy are near zero
      3) sigma_yy(max) > 0 (tension in the maximum load state)

    Parameters
    ----------
    data : dict
        Output of import_experimental_data_grouped_by_material(...)
    node : int, default 1
        Node number (plain specimen -> 1).
    rtol_R, atol_R : float
        Relative/absolute tolerances for the R=-1 condition.
    rtol_uniax, atol_uniax : float
        Relative/absolute tolerances for the uniaxial condition.

    Returns
    -------
    out : dict
        {
          material_name: {
            "material": <material properties dict>,
            "points": [
              {
                "case_id": int,
                "Nf_cycles": float,
                "sigma_max_MPa": float,
                "sigma_min_MPa": float,
                "sigma_a_MPa": float,
                "eps_a": float,
              },
              ...
            ]
          },
          ...
        }
    """
    out: Dict[str, Any] = {}

    for material_name, mat_block in data.items():
        mat_props = mat_block.get("material", {})
        cases = mat_block.get("cases", {})
        runouts = mat_block.get("runouts", {})

        points: List[Dict[str, float]] = []
        runout_points: List[Dict[str, float]] = []

        for case_id, case in cases.items():
            if is_polygon_case(case):  # not a uniaxial test (d151)
                continue
            # Extract tensors directly from the existing structure
            Smax = np.asarray(case[node][1]["stress"], dtype=float)  # loadstep 1: max
            Emin = np.asarray(
                case[node][2]["strain"], dtype=float
            )  # not used directly, but kept for symmetry
            Smin = np.asarray(case[node][2]["stress"], dtype=float)  # loadstep 2: min
            Emax = np.asarray(case[node][1]["strain"], dtype=float)

            if not is_design_test(
                case, "tension", node=node, rtol_R=rtol_R, atol_R=atol_R,
                rtol_other=rtol_uniax, atol=atol_uniax,
            ):  # fmt: skip
                continue
            # Axial component (AXIAL -> sigma_yy), whatever the order of the load steps
            smax = max(float(Smax[1, 1]), float(Smin[1, 1]))
            smin = min(float(Smax[1, 1]), float(Smin[1, 1]))
            sigma_a = 0.5 * (smax - smin)
            eps_a = 0.5 * abs(float(Emax[1, 1]) - float(Emin[1, 1]))

            Nf = float(case["meta"]["Nf_cycles"])

            points.append(
                {
                    "case_id": int(case_id),
                    "Nf_cycles": Nf,
                    "sigma_max_MPa": smax,
                    "sigma_min_MPa": smin,
                    "sigma_a_MPa": float(sigma_a),
                    "eps_a": float(eps_a),
                    "is_runout": False,
                }
            )

        for runout_id, case in runouts.items():
            if is_polygon_case(case):  # not a uniaxial test (d151)
                continue
            Smax = np.asarray(case[node][1]["stress"], dtype=float)
            Emin = np.asarray(case[node][2]["strain"], dtype=float)
            Smin = np.asarray(case[node][2]["stress"], dtype=float)
            Emax = np.asarray(case[node][1]["strain"], dtype=float)

            if not is_design_test(
                case, "tension", node=node, rtol_R=rtol_R, atol_R=atol_R,
                rtol_other=rtol_uniax, atol=atol_uniax,
            ):  # fmt: skip
                continue
            smax = max(float(Smax[1, 1]), float(Smin[1, 1]))
            smin = min(float(Smax[1, 1]), float(Smin[1, 1]))
            sigma_a = 0.5 * (smax - smin)
            eps_a = 0.5 * abs(float(Emax[1, 1]) - float(Emin[1, 1]))

            Nf = float(case["meta"]["Nf_cycles"])

            runout_points.append(
                {
                    "case_id": int(runout_id),
                    "Nf_cycles": Nf,
                    "sigma_max_MPa": smax,
                    "sigma_min_MPa": smin,
                    "sigma_a_MPa": float(sigma_a),
                    "eps_a": float(eps_a),
                    "is_runout": True,
                }
            )

        if points or runout_points:
            out[material_name] = {
                "material": mat_props,  # keep all material properties for convenience
                "points": points,
                "runouts": runout_points,
            }

    return out


def extract_pure_torsion(
    data: Dict[str, Any],
    *,
    node: int = 1,
    rtol_R: float = DESIGN_RTOL_R,
    atol_R: float = 1e-6,
    rtol_pure: float = 1e-3,
    atol_pure: float = 1e-6,
) -> Dict[str, Any]:
    """Experimental points of fully reversed pure torsion (R = -1), the torsional design set.

    Counterpart of ``extract_uniaxial_tension`` for criteria whose source calibrates the life
    curve on torsion tests (``design_loading = "torsion"``): the shear component tau_xy is the only
    stress, with tau(min) / tau(max) = -1. The output has the same layout, with ``tau_a_MPa``.
    """
    out: Dict[str, Any] = {}
    for material_name, mat_block in data.items():
        points: List[Dict[str, float]] = []
        runout_points: List[Dict[str, float]] = []
        for case_id, case in mat_block.get("cases", {}).items():
            if not is_design_test(
                case, "torsion", node=node, rtol_R=rtol_R, atol_R=atol_R,
                rtol_other=rtol_pure, atol=atol_pure,
            ):  # fmt: skip
                continue
            Smax = np.asarray(case[node][1]["stress"], dtype=float)
            Smin = np.asarray(case[node][2]["stress"], dtype=float)
            tmax, tmin = float(Smax[0, 1]), float(Smin[0, 1])
            points.append(
                {
                    "case_id": int(case_id),
                    "Nf_cycles": float(case["meta"]["Nf_cycles"]),
                    "tau_a_MPa": 0.5 * abs(tmax - tmin),
                    "is_runout": False,
                }
            )
        for runout_id, case in mat_block.get("runouts", {}).items():
            if not is_design_test(
                case, "torsion", node=node, rtol_R=rtol_R, atol_R=atol_R,
                rtol_other=rtol_pure, atol=atol_pure,
            ):  # fmt: skip
                continue
            Smax = np.asarray(case[node][1]["stress"], dtype=float)
            Smin = np.asarray(case[node][2]["stress"], dtype=float)
            tmax, tmin = float(Smax[0, 1]), float(Smin[0, 1])
            runout_points.append(
                {
                    "case_id": int(runout_id),
                    "Nf_cycles": float(case["meta"]["Nf_cycles"]),
                    "tau_a_MPa": 0.5 * abs(tmax - tmin),
                    "is_runout": True,
                }
            )
        if points or runout_points:
            out[material_name] = {
                "material": mat_block.get("material", {}),
                "points": points,
                "runouts": runout_points,
            }
    return out


def exclude_subdataset(
    data: Dict[str, Any],
    excluded: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Return a new dataset with the cases listed in `excluded` removed from `data`.

    The sub-datasets come from extraction functions such as
    `extract_uniaxial_tension_Rminus1`, which returns
    ``excluded[material_name]["points"] = [{"case_id": int, ...}, ...]``.

    The returned dataset keeps the structure of `data`, so `extract_tensor` and
    the other utilities are unchanged, and a material with no case left is kept
    as an empty block.

    Parameters
    ----------
    data : dict
        Output of import_experimental_data_grouped_by_material(...)
    excluded : dict
        Output of an extraction function, e.g. extract_uniaxial_tension_Rminus1(...)

    Returns
    -------
    filtered_data : dict
        Same structure as `data`, but with excluded case_ids removed per material.
    """
    # Build a lookup: material -> set(case_ids)
    to_remove: Dict[str, Set[int]] = {}
    for material_name, blk in excluded.items():
        pts = blk.get("points", [])
        ids = set()
        for p in pts:
            if "case_id" in p:
                ids.add(int(p["case_id"]))
        if ids:
            to_remove[material_name] = ids

    # Copy while filtering cases
    filtered: Dict[str, Any] = {}
    for material_name, mat_block in data.items():
        mat_props = mat_block.get("material", {})
        cases = mat_block.get("cases", {})

        remove_ids = to_remove.get(material_name, set())

        new_cases = {}
        for cid, case in cases.items():
            if int(cid) in remove_ids:
                continue
            new_cases[int(cid)] = case

        filtered[material_name] = {
            "material": mat_props,
            "cases": new_cases,
        }

    return filtered

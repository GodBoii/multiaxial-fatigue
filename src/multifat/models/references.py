"""Bibliography and audit decisions. See docs/method-audit.md for scope."""

IMPLEMENTATION_REVISION = "2026-12-21"
REFERENCES = {
    "FS": (
        "Fatemi & Socie (1988), A critical plane approach to multiaxial fatigue damage including out-of-phase loading",
        "10.1111/j.1460-2695.1988.tb01169.x",
    ),
    "FIN": (
        "Findley (1959), A theory for the effect of mean stress on fatigue of metals under combined torsion and axial load or bending",
        "10.1115/1.4008327",
    ),
    "SWT": (
        "Smith, Watson & Topper (1970), A stress-strain function for the fatigue of metals, Journal of Materials 5(4), 767–778",
        "",
    ),
    "MATAKE": (
        "Matake (1977), An explanation on fatigue limit under combined stress",
        "10.1299/jsme1958.20.257",
    ),
    "MCD": (
        "McDiarmid (1991), A general criterion for high cycle multiaxial fatigue failure",
        "10.1111/j.1460-2695.1991.tb00673.x",
    ),
    "MGSE_YU": (
        "Yu, Zhu, Liu & Liu (2017), Multiaxial fatigue damage parameter and life prediction without any additional material constants, Eq. (11)",
        "10.3390/ma10080923",
    ),
    "MGSE_ZHU": (
        "Zhu et al. (2018), Evaluation and comparison of critical plane criteria for multiaxial fatigue analysis of ductile and brittle materials",
        "10.1016/j.ijfatigue.2018.03.028",
    ),
    "MSWT": (
        "Modified SWT form reported by Zhu et al. (2018), Evaluation and comparison of critical plane criteria for multiaxial fatigue analysis of ductile and brittle materials",
        "10.1016/j.ijfatigue.2018.03.028",
    ),
    "MKBM": (
        "Li et al. (2011), Multiaxial fatigue life prediction for various metallic materials based on the critical plane approach",
        "10.1016/j.ijfatigue.2010.07.003",
    ),
    "LIU2021": (
        "Liu, Ran, Wei & Zhang (2021), A critical plane-based multiaxial fatigue life prediction method considering the material sensitivity and the shear stress",
        "10.1016/j.ijpvp.2021.104532",
    ),
    "LI": (
        "Li et al. (2021), Multiaxial fatigue life prediction for metals by means of an improved strain energy density-based critical plane criterion",
        "10.1016/j.euromechsol.2021.104353",
    ),
    "GSE": (
        "Ince & Glinka (2014), A generalized fatigue damage parameter for multiaxial fatigue life prediction under proportional and non-proportional loadings",
        "10.1016/j.ijfatigue.2013.10.007",
    ),
    "GSA": (
        "Ince & Glinka (2014), A generalized fatigue damage parameter for multiaxial fatigue life prediction under proportional and non-proportional loadings",
        "10.1016/j.ijfatigue.2013.10.007",
    ),
    "BP": (
        "Boehme & Papuga (2024), Advancements in stress-based multiaxial fatigue prediction: A data-driven approach and a new criterion",
        "10.1111/ffe.14281",
    ),
    "CAIM": (
        "Boehme, Papuga & Lange (2026), Decoupling amplitude and mean stress effects in multiaxial fatigue: A critical–integral approach",
        "10.1111/ffe.70244",
    ),
    "CARSPA": (
        "Carpinteri & Spagnoli (2001), Multiaxial high-cycle fatigue criterion for hard metals",
        "10.1016/S0142-1123(00)00075-X",
    ),
    "DANGVAN": (
        "Dang Van (1973), Sur la résistance à la fatigue des métaux, Sciences et Technique de l'Armement 47, 647–722",
        "",
    ),
    "OTT": (
        "Tveit et al. (2024), A continuum approach to multiaxial high-cycle fatigue modeling for ductile metallic materials",
        "10.1016/j.rineng.2024.102171",
    ),
    "TVEIT2025": (
        "Tveit, Ottosen, Erduran & Reyes (2025), Continuum mechanics fatigue model for arbitrary ratios of shear and normal stress fatigue strengths, Eqs. (1)-(12), (24)",
        "10.1016/j.mechmat.2025.105452",
    ),
    "SWTD": (
        "Kujawski (2014), A deviatoric version of the SWT parameter",
        "10.1016/j.ijfatigue.2013.12.002",
    ),
    "ZHU_EDP": (
        "Zhu et al. (2019), A novel energy-based equivalent damage parameter for multiaxial fatigue life prediction",
        "10.1016/j.ijfatigue.2018.11.025",
    ),
    "CROSSLAND": (
        "Crossland (1956), Effect of large hydrostatic pressures on the torsional fatigue strength of an alloy steel; as restated by Papadopoulos et al. (1997), A comparative study of multiaxial high-cycle fatigue criteria for metals, Eqs. (44), (65)-(66)",
        "10.1016/S0142-1123(96)00064-3",
    ),
    "KUJAWSKI2021": (
        "Kujawski (2021), An interpretation and modification of the SWT function, Eqs. (9)-(13)",
        "10.1111/ffe.13488",
    ),
    "BOLCHOUN": (
        "Bolchoun, Baumgartner & Kaufmann (2017), A new method for fatigue life evaluation under out-of-phase variable amplitude loadings and its application to thin-walled magnesium welds, Eqs. (9), (11)-(15), constant-amplitude branch",
        "10.1016/j.ijfatigue.2017.01.012",
    ),
    "SIH": (
        "Zenner, Simbuerger & Liu (2000), On the fatigue limit of ductile metals under complex multiaxial loading, Eqs. (6)-(7), Table 1 (shear stress intensity hypothesis of Zenner, Heidenreich & Richter)",
        "10.1016/S0142-1123(99)00107-3",
    ),
    "WANG2018": (
        "Wang, Shang, Sun & Chen (2018), Multiaxial high-cycle fatigue life prediction model considering mean shear stress effect under constant and variable amplitude loading, Eqs. (2)-(9), (15)-(20)",
        "10.1016/j.tafmec.2017.10.007",
    ),
    "WANG2022": (
        "Wang, Sun, Liu, Liu & Shang (2022), Multiaxial high-cycle fatigue failure and life prediction based on critical plane method, Eqs. (10), (15), (18)-(24)",
        "10.1177/10567895221091308",
    ),
    "ZHANGYAO": (
        "Zhang & Yao (2011), An improved multiaxial high-cycle fatigue criterion based on critical plane approach, Eqs. (3), (6), (7), (A1)",
        "10.1111/j.1460-2695.2010.01523.x",
    ),
    "LIU2025": (
        "Liu, Xie & Hao (2025), A multiaxial high-cycle fatigue life evaluation model based on the critical plane method, Eqs. (21)-(27)",
        "10.1007/s11665-025-11163-z",
    ),
    "MWHS": (
        "Wu, Li, Fang & Song (2017), Evaluation of multiaxial fatigue life prediction criteria for Ni-based superalloy GH4169, Eq. (19)",
        "10.1177/0954406217708214",
    ),
    "NINIC": (
        "Ninic (2006), A stress-based multiaxial high-cycle fatigue damage criterion, Eqs. (1)-(4)",
        "10.1016/j.ijfatigue.2005.04.014",
    ),
    "GOLOS": (
        "Golos, Debski & Debski (2014), A stress-based fatigue criterion to assess high-cycle fatigue under in-phase multiaxial loading conditions, Eqs. (29)-(32)",
        "10.1016/j.tafmec.2014.07.005",
    ),
    "PDS_SWT": (
        "Albinmousa & Al Hussain (2021), Polar damage sum concept for constant amplitude proportional and nonproportional multiaxial fatigue analysis, Eqs. (8), (12)-(13), (17)-(18)",
        "10.1016/j.finmec.2021.100025",
    ),
    "PDS_FS": (
        "Albinmousa & Al Hussain (2021), Polar damage sum concept for constant amplitude proportional and nonproportional multiaxial fatigue analysis, Eqs. (9), (12), (14), (17), (19)",
        "10.1016/j.finmec.2021.100025",
    ),
    "MATSUBARA": (
        "Matsubara, Hayashida & Kano (2018), Predicting the multiaxial fatigue limit and the multiaxial high-cycle fatigue life based on the unified equivalent shear stress from axial strength characteristics with various waveforms, Eqs. (9), (13)-(15)",
        "10.1016/j.ijfatigue.2017.12.001",
    ),
    "KAKUNO": (
        "Kakuno & Kawada (1979), A new criterion of fatigue strength of a round bar subjected to combined static and repeated bending and torsion, Eqs. (4), (6)-(10)",
        "10.1111/j.1460-2695.1979.tb01358.x",
    ),
    "KHALIJ": (
        "Khalij, Pagnacco & Troian (2017), Fatigue criterion improvement of Gough and Nishihara & Kawamoto to predict the fatigue damage of a wide range of metallic materials, Eqs. (12), (22), (23), (26)",
        "10.1016/j.ijfatigue.2017.02.016",
    ),
    "GAM": (
        "Goncalves, Araujo & Mamiya (2005), Multiaxial fatigue: a stress based criterion for hard metals, Eqs. (11)-(13), (A.17)",
        "10.1016/j.ijfatigue.2004.05.006",
    ),
    "SINES": (
        "Sines (1959), Behavior of metals under complex static and alternating stresses; as restated by Papadopoulos et al. (1997), A comparative study of multiaxial high-cycle fatigue criteria for metals, Eqs. (44), (62)-(64)",
        "10.1016/S0142-1123(96)00064-3",
    ),
    "PAPADOPOULOS": (
        "Papadopoulos (2001), Long life fatigue under multiaxial loading, Eqs. (10), (25), (41)",
        "10.1016/S0142-1123(01)00059-7",
    ),
    "PI": (
        "Papuga & Růžička (2008), Two new multiaxial criteria for high cycle fatigue computation, Eq. (16), Appendix A",
        "10.1016/j.ijfatigue.2007.02.015",
    ),
    "MDC": (
        "Margetin, Ďurka & Chmelko (2016), Multiaxial fatigue criterion based on parameters from torsion and axial S-N curve, Eqs. (4)-(8)",
        "10.3221/IGF-ESIS.37.20",
    ),
    "MWCM": (
        "Susmel & Lazzarin (2002), A bi-parametric Wöhler curve for high cycle multiaxial fatigue assessment, Eqs. (5), (8)-(13)",
        "10.1046/j.1460-2695.2002.00462.x",
    ),
    "VHN": (
        "Vu, Halm & Nadot (2010), Multiaxial fatigue criterion for complex loading based on stress invariants, Eqs. (6)-(21)",
        "10.1016/j.ijfatigue.2009.11.006",
    ),
    "PBP": (
        "Cristofori, Susmel & Tovo (2008), A stress invariant based criterion to estimate fatigue damage under multiaxial loading, Eqs. (4)-(13)",
        "10.1016/j.ijfatigue.2007.11.006",
    ),
    "LIUMAHADEVAN": (
        "Liu & Mahadevan (2005), Multiaxial high-cycle fatigue criterion and life prediction for metals, Eqs. (6), (19)-(24)",
        "10.1016/j.ijfatigue.2005.01.003",
    ),
    "SSF": (
        "Anes, Reis, Li, Fonte & de Freitas (2014), New approach for analysis of complex multiaxial loading paths, Eqs. (29)-(31)",
        "10.1016/j.ijfatigue.2013.05.004",
    ),
    "MMP": (
        "Papuga & Fojtik (2017), Multiaxial fatigue strength of common structural steel and the response of some estimation methods, Eqs. (19)-(25)",
        "10.1016/j.ijfatigue.2017.07.001",
    ),
    "MMMH": (
        "Mertens & Liebich (2017), A time dependent equivalent stress function for proportional and non-proportional transient loaded and notched metallic components, Eqs. (1), (4), (20)-(25), smooth surface; endurance-limit Haigh line with M of Dubbel (2004) E1",
        "10.1016/j.ijfatigue.2017.06.003",
    ),
    "COIN": (
        "Schmidt & Kraft (2023), A new equivalent stress approach based on complex invariants: The COIN LiWI method, Eqs. (21)-(32)",
        "10.1016/j.ijfatigue.2022.107474",
    ),
    "MOREL": (
        "Morel (1998), A fatigue life prediction method based on a mesoscopic approach in constant amplitude multiaxial loading, Eqs. (9)-(11), (33)-(38)",
        "10.1046/j.1460-2695.1998.00452.x",
    ),
    "EK": (
        "Ellyin & Kujawski (1993), A multiaxial fatigue criterion including mean-stress effect, ASTM STP 1191, Eqs. (5b), (11)-(18), high-cycle elastic form",
        "10.1520/STP24795S",
    ),
    "MMCCM": (
        "Wang & Susmel (2016), The Modified Manson-Coffin Curve Method to estimate fatigue lifetime under complex constant and variable amplitude multiaxial fatigue loading, Eqs. (1)-(8)",
        "10.1016/j.ijfatigue.2015.10.005",
    ),
    "VSE": (
        "Liu (1993), A method based on virtual strain-energy parameters for multiaxial fatigue life prediction, ASTM STP 1191, Eqs. (7)-(11)",
        "10.1520/STP24796S",
    ),
    "RFB": (
        "Robert, Fogue & Bahuaud (1994), Fatigue life prediction under periodical or random multiaxial stress states, ASTM STP 1231, Eqs. (8), (15)-(25), Appendix",
        "10.1520/STP13959S",
    ),
}
DISABLED_METHODS = {
    "ZHU_EDP": "Eq. (23) needs the measured non-proportional factor F_NP (Eq. 22, stabilised stress amplitudes) and the uniaxial elastoplastic work dW_0 (cyclic-curve constants H_c, h_c); the workbook has elastic tensors only. The Eq. (19)-(23) kernel is implemented with explicit inputs.",
}


# Methods kept out of every ranking input (cell statistics, material medians, bootstrap,
# equivalence classes, the homepage ranking and the NP-error pooling) while a review is open.
# The models still run and write their results; only the comparison leaves them out.
RANKING_HOLD = {
    "TVEIT2025": "stage-1 constants (Calibrations/*/TVEIT2025_stage1.json) are under review with "
    "the stage-2 calibration (PR #114): out of every ranking input until it is accepted",
}


def ranking_hold(method: str) -> str | None:
    """The reason a method (or its ``_ext`` variant) is held out of the rankings, or None."""
    return RANKING_HOLD.get(str(method).removesuffix("_ext"))


class WithdrawnMethodWarning(UserWarning):
    """A requested or registered method has been withdrawn from the repository."""


# Methods removed from the repository on scientific grounds. Each entry names the source equation
# so that a re-implementation under another name is caught as well (``withdrawn_source``).
WITHDRAWN_METHODS = {
    "PCR": {
        "citation": "Papuga & Růžička (2008), Two new multiaxial criteria for high cycle fatigue computation, Eq. (17), Appendix B",
        "doi": "10.1016/j.ijfatigue.2007.02.015",
        "equation": "Eq. (17)",
        "reason": "withdrawn on the advice of the criterion's author (J. Papuga, personal communication, December 2026), who regards the PCr formulation as intrinsically incorrect. The integral criterion PI of the same paper (Eq. 16) is not affected.",
    },
}


def withdrawn_message(name):
    entry = WITHDRAWN_METHODS[name.removesuffix("_ext")]
    return (
        f"{name} ({entry['citation']}, doi:{entry['doi']}) is {entry['reason']} "
        "It is not run. See docs/method-audit.md."
    )


def withdrawn_source(name):
    """The withdrawn method whose source equation ``name``'s reference cites, or None."""
    citation, doi = REFERENCES.get(name.removesuffix("_ext"), ("", ""))
    for key, entry in WITHDRAWN_METHODS.items():
        if doi.lower() == entry["doi"].lower() and entry["equation"] in citation:
            return key
    return None


def warn_withdrawn(name):
    """Warn that ``name`` is a withdrawn method; True if it is (the caller then skips it)."""
    import warnings

    if name.removesuffix("_ext") not in WITHDRAWN_METHODS:
        return False
    warnings.warn(withdrawn_message(name), WithdrawnMethodWarning, stacklevel=3)
    return True


def check_not_withdrawn(names):
    """Warn for every registered name that is, or cites the source of, a withdrawn method."""
    import warnings

    hits = []
    for name in names:
        key = name.removesuffix("_ext") if name.removesuffix("_ext") in WITHDRAWN_METHODS else None
        key = key or withdrawn_source(name)
        if key is not None:
            hits.append(name)
            warnings.warn(
                f"Registered method {name} re-implements a withdrawn method: "
                + withdrawn_message(key),
                WithdrawnMethodWarning,
                stacklevel=2,
            )
    return hits


def method_reference(name):
    citation, doi = REFERENCES.get(name.removesuffix("_ext"), ("Unregistered method", ""))
    return {
        "citation": citation,
        "url": "https://doi.org/" + doi if doi else "",
        "variant": "maximum damage" if name.endswith("_ext") else "standard",
    }


def ensure_enabled(name):
    base = name.removesuffix("_ext")
    if base in DISABLED_METHODS:
        raise NotImplementedError(
            f"{name} disabled by numerical audit: {DISABLED_METHODS[base]} See docs/method-audit.md"
        )

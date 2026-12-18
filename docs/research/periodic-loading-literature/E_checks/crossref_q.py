import json, urllib.request, urllib.parse, time

Q = [
    (
        "Morel2000",
        "Morel 2000 A critical plane approach for life prediction of high cycle fatigue under multiaxial variable amplitude loading International Journal of Fatigue 22 101",
    ),
    (
        "WangSusmel2015",
        "Wang Susmel 2015 Critical plane approach to multiaxial variable amplitude fatigue loading Frattura ed Integrita Strutturale 9 345",
    ),
    (
        "WangSusmel2016FIS",
        "Wang Susmel 2016 Estimation of fatigue lifetime for selected metallic materials under multiaxial variable amplitude loading Frattura ed Integrita Strutturale 10 241",
    ),
    (
        "WangSusmel2016IJF",
        "Wang Susmel 2016 The modified Manson-Coffin curve method to estimate fatigue lifetime under complex constant and variable amplitude multiaxial fatigue loading International Journal of Fatigue 83 135",
    ),
    (
        "CSV2003",
        "Carpinteri Spagnoli Vantadori 2003 A multiaxial fatigue criterion for random loading Fatigue Fracture of Engineering Materials Structures 26 515",
    ),
    (
        "CSV2014",
        "Carpinteri Spagnoli Vantadori 2014 Reformulation in the frequency domain of a critical plane-based multiaxial fatigue criterion International Journal of Fatigue 67 55",
    ),
    (
        "CSV2011",
        "Carpinteri Spagnoli Vantadori 2011 Multiaxial fatigue assessment using a simplified critical plane-based criterion International Journal of Fatigue 33 969",
    ),
    (
        "CSVB2013",
        "Carpinteri Spagnoli Vantadori Bagni 2013 Structural integrity assessment of metallic components under multiaxial fatigue: the C-S criterion and its evolution Fatigue Fracture Engineering Materials Structures 36 870",
    ),
    (
        "PRP2001",
        "Pitoiset Rychlik Preumont 2001 Spectral methods to estimate local multiaxial fatigue failure for structures undergoing random vibrations Fatigue Fracture Engineering Materials Structures 24 715",
    ),
    (
        "PP2000",
        "Pitoiset Preumont 2000 Spectral methods for multiaxial random fatigue analysis of metallic structures International Journal of Fatigue 22 541",
    ),
    (
        "CBT2011",
        "Cristofori Benasciutti Tovo 2011 A stress invariant based spectral method to estimate fatigue life under multiaxial random loading International Journal of Fatigue 33 887",
    ),
    (
        "CST2008",
        "Cristofori Susmel Tovo 2008 A stress invariant based criterion to estimate fatigue damage under multiaxial loading International Journal of Fatigue 30 1646",
    ),
    (
        "Weber1999",
        "Weber Carmet Kenmeugne Robert 1999 A stress-based approach for fatigue assessment under multiaxial variable amplitude loading",
    ),
    (
        "BS1992",
        "Bannantine Socie 1992 A multiaxial fatigue life estimation technique Advances in Fatigue Lifetime Predictive Techniques ASTM STP 1122 249",
    ),
    (
        "WB1996a",
        "Wang Brown 1996 Life prediction techniques for variable amplitude multiaxial fatigue part 1 theories Journal of Engineering Materials and Technology 118 367",
    ),
    (
        "WB1996b",
        "Wang Brown 1996 Life prediction techniques for variable amplitude multiaxial fatigue part 2 comparison with experimental results Journal of Engineering Materials and Technology 118 371",
    ),
    (
        "MdC2012a",
        "Meggiolaro de Castro 2012 An improved multiaxial rainflow algorithm for non-proportional stress or strain histories part I enclosing surface methods International Journal of Fatigue 42 217",
    ),
    (
        "MdC2012b",
        "Meggiolaro de Castro 2012 An improved multiaxial rainflow algorithm for non-proportional stress or strain histories part II the modified Wang-Brown method International Journal of Fatigue 42 194",
    ),
    (
        "Lambert2010",
        "Lambert Pagnacco Khalij 2010 A probabilistic model for the fatigue reliability of structures under random loadings with phase shift effects International Journal of Fatigue 32 463",
    ),
    (
        "Ottosen2008",
        "Ottosen Stenstrom Ristinmaa 2008 Continuum approach to high-cycle fatigue modeling International Journal of Fatigue 30 996",
    ),
    (
        "LMN2005",
        "Lagoda Macha Nieslony 2005 Fatigue life calculation by means of the cycle counting and spectral methods under multiaxial random loading Fatigue Fracture Engineering Materials Structures 28 409",
    ),
    (
        "MN2012",
        "Macha Nieslony 2012 Critical plane fatigue life models of materials and structures under multiaxial stationary random loading International Journal of Fatigue 39 95",
    ),
    (
        "Papa1998",
        "Papadopoulos 1998 Critical plane approaches in high-cycle fatigue: on the definition of the amplitude and mean value of the shear stress acting on the critical plane Fatigue Fracture Engineering Materials Structures 21 269",
    ),
    (
        "Stephanov1993",
        "Stephanov 1993 A curvilinear integral method for multiaxial fatigue life computing under non-proportional arbitrary or random stressing International Journal of Fatigue 15 467",
    ),
    (
        "NBS2011",
        "Nguyen Bacher-Hochst Sonsino 2011 A frequency domain approach for estimating multiaxial random fatigue life Materialwissenschaft und Werkstofftechnik 42 904",
    ),
    (
        "Susmel2010",
        "Susmel 2010 A simple and efficient numerical algorithm to determine the orientation of the critical plane in multiaxial fatigue problems International Journal of Fatigue 32 1875",
    ),
    (
        "STB2009",
        "Susmel Tovo Benasciutti 2009 A novel engineering method based on the critical plane concept to estimate lifetime of weldments subjected to variable amplitude multiaxial fatigue loading Fatigue Fracture Engineering Materials Structures 32 441",
    ),
    (
        "Braccesi2015",
        "Braccesi Cianetti Lori Pioli 2015 Random multiaxial fatigue: a comparative analysis among selected frequency and time domain fatigue evaluation methods International Journal of Fatigue 74 107",
    ),
    (
        "BCV2012",
        "Brighenti Carpinteri Vantadori 2012 Fatigue life assessment under a complex multiaxial load history: an approach based on damage mechanics Fatigue Fracture Engineering Materials Structures 35 141",
    ),
    (
        "Susmel2014",
        "Susmel 2014 Four stress analysis strategies to use the modified Wohler curve method to perform the fatigue assessment of weldments subjected to constant and variable amplitude multiaxial fatigue loading International Journal of Fatigue 67 38",
    ),
    (
        "Macha1989",
        "Macha 1989 Simulation investigations of the position of fatigue fracture plane in materials with biaxial loads Materialwissenschaft und Werkstofftechnik 20 153",
    ),
    (
        "GLM1991",
        "Grzelak Lagoda Macha 1991 Spectral analysis of the criteria for multiaxial random fatigue Materialwissenschaft und Werkstofftechnik 22 85",
    ),
    (
        "Macha1996",
        "Macha 1996 Spectral method of fatigue life calculation under random multiaxial loading Materials Science 32 339",
    ),
    (
        "MW2016",
        "Wu Meggiolaro de Castro 2016 Validation of the multiaxial racetrack amplitude filter International Journal of Fatigue 87 167",
    ),
    (
        "MCW2015",
        "Meggiolaro de Castro Wu 2015 Invariant-based and critical-plane rainflow approaches for fatigue life prediction under multiaxial variable amplitude loading Procedia Engineering 101 69",
    ),
    (
        "BSW1996",
        "Brown Suker Wang 1996 An analysis of mean stress in multiaxial random fatigue Fatigue Fracture Engineering Materials Structures 19 323",
    ),
    (
        "CBMS1999",
        "Carpinteri Brighenti Macha Spagnoli 1999 Expected principal stress directions under multiaxial random loading Part I theoretical aspects of the weight function method International Journal of Fatigue 21 83",
    ),
    (
        "MorelRanganathan2004",
        "Morel Ranganathan 2004 High cycle fatigue testing and analysis using car standard sequence Journal of ASTM International 1",
    ),
    (
        "Bernasconi2008",
        "Bernasconi Foletti Papadopoulos 2008 A study on combined torsion and axial load fatigue limit tests with stresses of different frequencies International Journal of Fatigue 30 1430",
    ),
    (
        "Kowalewski",
        "Lagoda Macha 1994 Estimated and experimental fatigue lives of 30CrNiMo8 steel under in- and out-of-phase combined bending and torsion with variable amplitudes Fatigue Fracture Engineering Materials Structures 17 1307",
    ),
]
out = {}
for key, q in Q:
    url = "https://api.crossref.org/works?" + urllib.parse.urlencode(
        {
            "query.bibliographic": q,
            "rows": 2,
            "select": "DOI,title,container-title,volume,page,issued,author",
        }
    )
    req = urllib.request.Request(url, headers={"User-Agent": "lit-check/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            items = json.load(r)["message"]["items"]
    except Exception as e:
        items = [{"error": str(e)}]
    out[key] = items
    it = items[0] if items else {}
    print(
        key,
        "|",
        it.get("DOI"),
        "|",
        (it.get("title") or [""])[0][:90],
        "|",
        (it.get("container-title") or [""])[0][:40],
        it.get("volume"),
        it.get("page"),
        (it.get("issued") or {}).get("date-parts"),
    )
    time.sleep(0.4)
json.dump(out, open("crossref/results.json", "w"), indent=1)

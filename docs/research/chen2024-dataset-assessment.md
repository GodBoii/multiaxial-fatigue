# Chen et al. (2024) multiaxial fatigue dataset: assessment (issue #65)

Record: *A deep learning dataset for metal multiaxial fatigue life prediction*, Materials Cloud
Archive 2024.105, doi:10.24435/materialscloud:wt-98 (https://archive.materialscloud.org/records/m57g5-ypq36),
CC BY 4.0. Paper: Chen et al., Scientific Data 11 (2024) 1027, doi:10.1038/s41597-024-03862-4.
Zip `A Deep Learning Dataset for Metal Multiaxial Fatigue Life Prediction-revised.zip` downloaded on
15 December 2026, MD5 `7ddb60ded6aa21eeef71cb2194146d7e` as in the record. Nothing from it is
committed to the repository.

## Content

- 1167 tests on 40 materials from 36 sources; 253 stress-controlled (`All data_Stress`, 8
  materials) and 914 strain-controlled (`All data_Strain`, mostly low-cycle fatigue on tubes).
- One CSV per test: the load path as a time series of axial and shear stress (or strain), with
  no header and no units. A summary CSV per group gives E (GPa), Rm, a second strength column,
  nu and log10 Nf.
- `Specific information of the materials.xlsx`: composition, processing, specimen, machine,
  frequency, path codes, control mode, number of samples and the reference of each material.

## Why it cannot be imported as it stands

1. **Lives are averaged.** The paper (p. 3) states that repeated tests under the same loading are
   replaced by their mean life: the scatter, the individual tests and the run-outs are lost. The
   repository's statistics need individual observations with a run-out flag.
2. **No run-out flag** and no fatigue limits; the stress subset spans 10^2.5 to 10^7 cycles.
3. **Material constants are not reliable.** In the stress summary the 2024-T3 rows carry E =
   "73. 6", "73. 7", ... "73. 39" (an autofill of 73), and the 5 % chrome work roll steel has the
   second strength 2000 MPa above Rm = 1400 MPa. Poisson's ratio is in part derived from G.
4. **Load paths are not always the tests.** For Kim et al. (2004) the fully reversed uniaxial and
   torsion files peak at pi/2 times the amplitude of Table 2 (e.g. 600 MPa -> 942.5 MPa, 650 MPa
   torsion -> 1021.0 MPa), while the mean-stress and combined files match the paper; the tests used a
   triangular waveform (Section 3), which the time series keep.
5. **No R = -1 limits** (Sigm1, Taum1), which most stress criteria need.
6. **Secondary compilation.** CLAUDE.md requires the original source of each data set.

So the record is used as an **index of sources**, not as data. A material enters the repository only
from its original paper, as a workbook of its own with the usual provenance and overlays.

## Stress-controlled candidates (high-cycle scope)

| Material (files) | Source given by the record | Mean stresses | Notes for import |
|---|---|---|---|
| 6082-T6 (44) | Susmel & Petrone, ESIS 31 (2003) 83-104 | 28 files | bending/torsion tubes, in and out of phase; paper needed |
| 7075-T651 (76) | Karolczuk, Kluger & Palin-Luc, IJF 147 (2021) 106174, doi:10.1016/j.ijfatigue.2021.106174 | none | overlap check with `18_Al7075_T651_Wang` (other batch) |
| 5 % Cr work roll steel (42) | Kim, Nam, Kwak & Hwang, IJF 26 (2004) 683-689, doi:10.1016/j.ijfatigue.2003.11.005 | 15 files | solid round specimens, tension-torsion |
| 2024-T3 (31 stress) | Gates & Fatemi, IJF 100 (2017) 322-336, doi:10.1016/j.ijfatigue.2017.03.042 | 6 files | tubes; stress- and strain-controlled tests in one paper |
| 2198-T8 Al-Li (21) | Su & Zhu, Materials Testing 64 (2022) 1572-1585 | none | tubes, proportional and 90 deg |
| SM45C (17) | Lee, ASTM STP 853 (1985) | none | bending-torsion, out of phase |
| LY12CZ (14) | Wang & Yao, IJF 28 (2006) 401-408, doi:10.1016/j.ijfatigue.2005.07.007 | none | the data are quoted there from earlier Chinese work |
| 30CrMnSiA (8) | Cheng, PhD thesis, NUAA (2010), in Chinese | 2 files | thesis access uncertain |

## Strain-controlled subset

The 914 strain-controlled tests (e.g. Pejkowski & Skibicki 2019; Fatemi & Socie 1988; Jiang,
Hertel & Vormwald 2007; Skibicki & Pejkowski 2017) are low-cycle fatigue with elastic-plastic
response. The repository builds strains elastically from E and nu, so these tests need a measured
or computed stabilised stress-strain response before any strain criterion can be assessed: out of
scope until that extension exists.

## Plan

1. Obtain the original papers of the stress-controlled candidates, starting with Susmel & Petrone
   2003, Kim et al. 2004 and Gates & Fatemi 2017.
2. Transcribe individual tests (life, run-out, amplitudes, means, phases) and the R = -1 limits
   from each paper into `Experimental_Data/sources/<Author><year>/` and build one workbook per
   batch, as for Delahay 2006 (d109).
3. Use the Chen time series only as a cross-check of the transcription (load path shape and
   amplitudes), with averaged lives compared to the mean of the transcribed tests.

## Status

- Kim et al. 2004: transcribed from the paper (`Experimental_Data/sources/Kim2004/`), import
  deferred until arbitrary periodic paths are supported (triangular waveform; d142).
- Gates & Fatemi 2017, Susmel & Petrone 2003 and Karolczuk et al. 2021: imported from the papers
  (d143-d145). For Karolczuk et al. the Chen files average repeated tests and 4 of them differ
  from Table 1 in amplitude.

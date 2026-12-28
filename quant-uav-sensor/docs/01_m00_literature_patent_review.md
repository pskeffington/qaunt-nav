# M00 Literature, Patent, and Technology Review

Project: compact quantum magnetometry module for civilian UAV survey (quant_nav). Version 0.1.0. Status: partial (see Section 8).

## 1. Scope and method

Searches were run with the web search and fetch tools on 27 December 2026. No bibliographic database (Scopus, Web of Science) was accessible, so the review is not systematic. Patent coverage is limited to bibliographic snippets; no claim review and no freedom-to-operate analysis was performed. Commercial specifications are taken from vendor pages as retrieved on the same date. Each source carries an evidence grade:

- V: verified in a retrieved bibliographic or vendor record.
- P: preprint, press release, or company claim; not peer reviewed.
- C: cited in another retrieved reference list; the record itself was not retrieved.
- R: recalled from memory; not verified in this session.

## 2. NV-diamond magnetometry

- Barry et al. (2020) state that present NV ensemble devices remain orders of magnitude from theoretical sensitivity limits (V). Their review is the primary source for sensitivity optimization.
- Acosta et al. (2010) measured the axial zero-field splitting D shifting by dD/dT = -74.2(7) kHz/K and a transverse strain term E of 4 to 11 MHz (V). For sample S8 they report dE/dT = -0.4(2) kHz/K (V). Zero-field resonance splitting is set by E, not by a field (V).
- Laboratory benchmarks: 0.9 pT/sqrt(Hz) photon-shot-noise-limited ac sensing with an effective volume of 8.5e-4 mm3 (Wolf et al., 2015; V); 2.6 to 6 pT/sqrt(Hz) DC with a flux guide (Zhang et al., 2021; V); 250 pT/sqrt(Hz) zero-field ensemble noise floor (Zheng et al., 2019; V); 30 pT/sqrt(Hz) fiber-coupled unshielded (Munn et al., 2023; C).
- Portable benchmark: 344 pT/sqrt(Hz) for an integrated ensemble magnetometer with laser, microwave source, and offset magnet (Stuerner et al., 2020; P).
- Temperature mitigation by dual-microwave-resonance readout is reported in a December 2025 preprint (arXiv:2512.24273; P; not reviewed).
- Patents (identifiers only; see Section 7).

## 3. Alkali vapour-cell magnetometry

- Dang et al. (2010) report 160 aT/sqrt(Hz) at 40 Hz with a potassium spin-exchange-relaxation-free gradiometer in a 0.45 cm3 measurement volume (V). This is a shielded laboratory result.
- Shah et al. (2007) report sensitivity below 70 fT/sqrt(Hz) with a 6 mm3 microfabricated alkali cell and a single low-power laser (V). They identify laser excess amplitude noise as the main limit (V).
- Foundational references cited but not retrieved: Happer and Tang (1973) on the spin-exchange shift (C); Allred et al. (2002) on high-sensitivity operation insensitive to spin-exchange (C); Kominis et al. (2003) on a multichannel subfemtotesla magnetometer (C); Budker and Romalis (2007) review (R, DOI recalled).

## 4. Commercial and classical baselines

| Device class | Sensitivity | Mass | Power | Operating mode | Grade |
|---|---|---|---|---|---|
| QuSpin QZFM Gen-3 (Rb, zero-field vector) | < 15 fT/sqrt(Hz) dual-axis (3-100 Hz); typical 7-10 | Head 12.4 x 16.6 x 24.4 mm; electronics 3.1 x 11.0 x 16.5 cm | About 5 W total | Requires nulling or shielding; dynamic range plus or minus 5 nT; reliable below about 2 nT background | V (vendor; preprint for 2 nT limit) |
| GEM GSMP-35U (K, scalar UAV) | 0.2 pT/sqrt(Hz) at 1 Hz; absolute accuracy plus or minus 0.1 nT (airborne datasheet) | 1.0 kg (sensor 0.55 kg plus electronics 0.45 kg) | 12 W typical (publication); 15 W typical (AirBIRD datasheet) | Earth field, 15 to 120 uT | V |
| Cs scalar MFAM | 7 pT/sqrt(Hz) | 230 g | 1 to 2 W | Earth field scalar | V (Remote Sensing 2021 table) |
| Rb scalar QTFM | 1 pT/sqrt(Hz) | 150 g | 2 W | Earth field scalar | V (Remote Sensing 2021 table) |
| Vector fluxgate | Not retrieved | Not retrieved | Not retrieved | Gap | Not verified |

The Remote Sensing table (doi:10.3390/RS13040649) also lists a 0.3 pT/sqrt(Hz) value at 1 Hz and 3 pT at 20 Hz for the potassium sensor. Authors of that paper were not retrieved.

## 5. UAV and airborne magnetic interference

- Tuck et al. (2020, preprint gi-2020-38; 2021, Geoscientific Instrumentation, Methods and Data Systems, 10, 101) report peak interference of 21.4 to 574.2 nT in three orthogonal directions across small UAS, with current-carrying cables and servos as the main sources (V). A change in intensity was observed for motor currents as low as 1 A (V).
- Earlier work cited in Tuck et al. (2021) reports a 350 nT interference peak at 0.4 m from a 5 kg hexarotor, and mitigation by placing the magnetometer about 3 m below the platform (V as cited).
- Survey noise limits cited in the same literature: below 10 nT, below 1 nT, and below 2 nT (V as cited).
- van der Meer (2025, TU Delft thesis) identifies battery current and throttle commands as the dominant predictors of UAV platform noise and proposes reference-free compensation (V).

## 6. Quantum-navigation prior art and evidence grade

- Muradogu et al. (2025; arXiv:2504.08167; P) report airborne and ground trials with proprietary quantum magnetometers and an optically pumped magnetometer as a low-noise reference. Claims include up to 46 times better positioning error than a velocity-aided INS (company-reported). The paper states that platform noise can be 100 to 1000 times larger than the target anomaly magnitude, and that anomalies vary by 10 to 100 nT over a few kilometres.
- SandboxAQ and Acubed (July 2025; P) report more than 150 flight hours and one-hour accuracy below 74 m. This is a press release.
- Evidence grade for quantum advantage in these works: system-level, not sensor-level, and not peer reviewed. Denoising and map-matching algorithms contribute to the reported performance. Sensor-level attribution requires the ablation design in the roadmap (H3).

## 7. Patent landscape (partial)

- Lockheed Martin Corporation: US 10,408,890 B2 (pulsed RF methods for CW measurement optimization; V title and assignee); US 10,408,889 B2 (three-dimensional field recovery with a single fixed NV sensor; V title and assignee); US 10,168,393 B2 (micro-vacancy center vector magnetometer; assignee not shown in the retrieved record).
- US 11,841,404 B2 (vector measurements using a pulsed, optically pumped atomic magnetometer; provisional 63/230,901 filed 9 August 2021; V title, P status).
- US 11,226,381 (compact diamond NV center imager) and US 12,153,106 (portable magnetic resonance imager): identifiers inferred from retrieved URLs; not verified against USPTO bibliographic data.
- No claim-scope analysis or freedom-to-operate opinion was obtained. This is a gate item for M02.

## 8. Gaps and negative findings

- No peer-reviewed airborne NV-diamond magnetometer flight test was retrieved. Treat NV flight operation as unproven.
- No portable NV module with verified mass and power at or below 100 g was retrieved. The best verified portable NV sensitivity (344 pT/sqrt(Hz)) is about 340 times worse than the verified Rb scalar class (1 pT/sqrt(Hz)) at 150 g and 2 W.
- Vapour-cell noise at 50 uT in non-SERF scalar mode was not retrieved in a controlled-environment publication with uncertainties.
- Foundational NV papers (Taylor et al., 2008; Maze et al., 2008; Balasubramanian et al., 2008) and the vector fluxgate baseline are pending.

## 9. References

Acosta, V. M., Bauch, E., Ledbetter, M. P., Waxman, A., Bouchard, L.-S., & Budker, D. (2010). Temperature dependence of the nitrogen-vacancy magnetic resonance in diamond. *Physical Review Letters, 104*(7), 070801. https://doi.org/10.1103/PhysRevLett.104.070801 [V; DOI constructed from verified journal fields, resolution not performed]

Allred, J. C., Lyman, R. N., Kornack, T. W., & Romalis, M. V. (2002). High-sensitivity atomic magnetometer unaffected by spin-exchange relaxation. *Physical Review Letters, 89*(13), 130801. [C]

Barry, J. F., Schloss, J. M., Bauch, E., Turner, M. J., Hart, C. A., Pham, L. M., & Walsworth, R. L. (2020). Sensitivity optimization for NV-diamond magnetometry. *Reviews of Modern Physics, 92*(1), 015004. https://doi.org/10.1103/RevModPhys.92.015004 [V]

Budker, D., & Romalis, M. (2007). Optical magnetometry. *Nature Physics, 3*(4), 227-234. https://doi.org/10.1038/nphys566 [C; DOI recalled]

Dang, H. B., Maloof, A. C., & Romalis, M. V. (2010). Ultrahigh sensitivity magnetic field and magnetization measurements with an atomic magnetometer. *Applied Physics Letters, 97*(15), 151110. https://doi.org/10.1063/1.3491215 [V]

Degen, C. L., Reinhard, F., & Cappellaro, P. (2017). Quantum sensing. *Reviews of Modern Physics, 89*(3), 035002. https://doi.org/10.1103/RevModPhys.89.035002 [V]

Happer, W., & Tang, H. (1973). Spin-exchange shift and narrowing of magnetic resonance lines in optically pumped alkali vapors. *Physical Review Letters, 31*(5), 273-276. [C]

Kominis, I. K., Kornack, T. W., Allred, J. C., & Romalis, M. V. (2003). A subfemtotesla multichannel atomic magnetometer. *Nature, 422*, 596-599. [C]

Muradogu, M., Johnsson, M. T., Hush, N. M., Anderson, R. P., Szigeti, S. S., & Biercuk, M. J. (2025). Quantum-assured magnetic navigation achieves positioning accuracy better than a strategic-grade INS in airborne and ground-based field trials. arXiv:2504.08167. https://arxiv.org/abs/2504.08167 [P]

Munn, R., et al. (2023). Fiber-coupled diamond magnetometry with an unshielded sensitivity of 30 pT/sqrt(Hz). *Physical Review Applied, 19*, 044042. [C; DOI not retrieved]

Remote Sensing (2021). A high-speed, light-weight scalar magnetometer bird for km scale UAV magnetic surveying: On sensor choice, bird design, and quality of output data. *Remote Sensing, 13*(4), 649. https://doi.org/10.3390/RS13040649 [V; authors not retrieved]

SandboxAQ and Acubed (2025, July 15). AQNav magnetic navigation testing results [press release]. [P]

Shah, V., Knappe, S., Schwindt, P. D. D., & Kitching, J. (2007). Subpicotesla atomic magnetometry with a microfabricated vapour cell. *Nature Photonics, 1*(11), 649-652. https://doi.org/10.1038/nphoton.2007.201 [V]

Stuerner, F. M., Brenneis, A., Buck, T., Kassel, J., Roelver, R., et al. (2020). Integrated and portable magnetometer based on nitrogen-vacancy ensembles in diamond. arXiv:2012.01053. [P; journal version not verified]

Tuck, L., et al. (2020). Preprint gi-2020-38, Geoscientific Instrumentation, Methods and Data Systems Discussions [title to be confirmed]. https://doi.org/10.5194/gi-2020-38 [P]

Tuck, L., et al. (2021). Geoscientific Instrumentation, Methods and Data Systems, 10, 101 [full title and pages to be confirmed]. https://doi.org/10.5194/gi-10-101-2021 [V in part]

van der Meer, F. (2025). *Reference-free aeromagnetic platform noise compensation for magnetic aided navigation* [Master's thesis, Delft University of Technology]. TU Delft Repository. [V]

Wolf, T., Neumann, P., Nakamura, K., Sumiya, H., Ohshima, T., Isoya, J., & Wrachtrup, J. (2015). Subpicotesla diamond magnetometry. *Physical Review X, 5*(4), 041001. https://doi.org/10.1103/PhysRevX.5.041001 [V]

Zhang, C., Shagieva, F., Widmann, M., Kuebler, M., Vorobyov, V., Kapitanova, P., Nenasheva, E., Corkill, R., Rhrle, O., Nakamura, K., Sumiya, H., Onoda, S., Isoya, J., & Wrachtrup, J. (2021). Diamond magnetometry and gradiometry towards subpicotesla dc field measurement. *Physical Review Applied, 15*(6), 064075. https://doi.org/10.1103/PhysRevApplied.15.064075 [V]

Zheng, H. J., Xu, J. Y., Iwata, G. Z., Lenz, T., Michl, J., Yavkin, B., Nakamura, K., Sumiya, H., Ohshima, T., Isoya, J., Wrachtrup, J., Wickenbrock, A., & Budker, D. (2019). Zero-field magnetometry based on nitrogen-vacancy ensembles in diamond. *Physical Review Applied, 11*, 064068. https://doi.org/10.1103/PhysRevApplied.11.064068 [V]

Patent records: Lockheed Martin Corporation, US 10,408,890 B2; US 10,408,889 B2; US 10,168,393 B2. Other patent identifiers as listed in Section 7 [V/P as stated].

Vendor specifications: QuSpin Inc. (retrieved 2026-12-27). QZFM Gen-3 zero-field vector magnetometer. https://quspin.com/products-qzfm [V]. GEM Systems Inc. (retrieved 2026-12-27). GSMP-35U/25U UAV magnetometer. https://www.gemsys.ca/uav-magnetometers/ [V].

Kuebler / Stuerner / Roelver transliterations follow the retrieved records where available; author lists marked "et al." were not fully retrieved.

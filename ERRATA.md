# Errata to v0.1.0 (M00 to M02)

Each entry states the v0.1.0 claim, the correction, and the status in v0.2.0.

E01. NV absolute scale. v0.1.0 used the free-electron g-factor (2.00232). Literature g is 2.0028 plus or minus 0.0003 (Barry et al. 2020, Table 16). At 50 uT the free-electron choice biases the field by +12.0 nT and the literature uncertainty is plus or minus 7.5 nT. Status: corrected in M03 (architecture/sensor_comparison.md).

E02. 14N hyperfine omission. v0.1.0 treated the NV ODMR line as a single Lorentzian. The 14N triplet (axial hyperfine about 2.16 MHz) divides the contrast among three lines. If the lines are resolved and the estimator uses all of them, the field-referred noise rises by three and the required photon rate by nine. The nominal NV noise at 1.5 W becomes 13.7 pT/rtHz (v0.1.0: 4.6 pT/rtHz); the pessimistic case becomes 46.9 pT/rtHz and fails the 32 pT/rtHz target. Status: applied in M03; M02 hypothesis H1 status is now conditional.

E03. Vapour-cell projection noise. v0.1.0 used the Cs gyromagnetic ratio for an Rb-87 cell. Values are halved for Rb-87: 9.27 fT (not 18.5 fT) for the 6 mm3 example, 0.227 fT (not 0.454 fT) for 1 cm3, and 0.034 fT (not 0.068 fT) for the Dang et al. volume. Status: corrected; reproduction checks R12 record CORRECTED.

E04. Cs gyromagnetic offset. v0.1.0 described the Landé estimate as 0.1 percent from the tabulated value (recalled). The measured Cs F=4 value is 3.4986 Hz/nT (arXiv:physics/0412011); the Landé value is 0.13 percent higher, giving about 65 nT at 50 uT. Status: corrected.

E05. Residual attribution in M01 section 5. v0.1.0 stated that the four-family estimator residual was dominated by strain and unresolved lines, not by the transverse term. With E = 0 in that test, the 0.85 pT RMS residual is produced by the transverse fourth-order term itself. Status: corrected; the numerical value is reproduced (R06).

E06. Allan deviation statement in M01 section 12. v0.1.0 stated that the overlapping and non-overlapping estimators agree with the reference to 1.2 percent. Only the overlapping estimator was checked against the reference (R25). The non-overlapping agreement was not reported. Status: scope corrected; non-overlapping agreement remains unreported.

E07. Tuck et al. (2021). v0.1.0 listed the full title and page range as pending. The title is "Magnetic interference mapping of four types of unmanned aircraft systems intended for aeromagnetic surveying", Geosci. Instrum. Method. Data Syst. 10, 101-112. Status: resolved.

E08. Patent identifiers. v0.1.0 listed US 11841404 B2. The record is B1 (Sandia). US 11226381 and US 12153106 were inferred from URLs; US 12153106 is Microtesla Systems and US 11226381's title is verified but its assignee and kind code are not. Status: corrected in research/patent_register.csv.

E09. Remote Sensing 2021 authors. v0.1.0 did not list the authors of doi:10.3390/rs13040649. They are Dossing, Simoes da Silva, Martelet, Rasmussen, Gloaguen, Petersen and Linde. Status: added.

E10. GSMP-35u sensitivity. v0.1.0 used the vendor value 0.2 pT at 1 Hz. The publication table gives 0.3 pT at 1 Hz. Both are recorded. Status: discrepancy recorded.

E11. Remote Sensing 2021 table versus register. Mass and power values for the QTFM and MFAM are unit-level values from the publication table. Status: stated explicitly in component_register.csv.

# Roadmap: quant-uav-sensor

Version 0.2.0. Milestone status is evidence-based. No hardware validation has occurred.

| Milestone | Objective | Status at v0.2.0 | Blocking items |
|---|---|---|---|
| M00 | Literature, patent and technology review | Substantially complete. Critical references verified; background DOIs pending; freedom-to-operate not performed | FTO review (RS05); background DOIs (crosswalk C42, C46, C47) |
| M01 | Physical and mathematical feasibility | Accepted for analytic scope with corrections E01 to E06 (docs/ERRATA.md) | none |
| M02 | Candidate comparison and component availability | Preliminary. Gate G-M02 open | vendor quotes; head-only mass; export classification (RS01); laser classification (RS04); FTO (RS05) |
| M03 | Engineering architecture and feasibility verification | Not closed. 8 of 9 gate criteria met (see research/M03_engineering_report.md, section 13) | independent reproduction of navigation results (criterion 2) |
| M04 | Laboratory instrumentation feasibility and protocol | Not started. Objectives defined below | G-M03 closure; laboratory access; regulatory items RS01 and RS04 |
| M05 | Controlled quantum-versus-classical evaluation, including civilian UAV survey | Not started | M04; aviation approvals (RS02, RS03); repeatability design (54 trials per arm for ratio 2) |
| M06 | Independent scientific and engineering review | Not started | M05 |

## M03 closure path

1. Write an independent implementation of the navigation simulation (grid Bayes filter, map generation, scenarios) that does not import models/. Reproduce the architecture navigation table, the base-corrected scenario and the saturation sweep within a tolerance agreed before running. Record outcomes in validation/reproduction_report.csv.
2. Re-run the full repository from a clean checkout; confirm 47 tests pass.
3. Re-read the report and confirm every number traces to a results file or a reproduction check.

## M04 objectives (laboratory, no flight)

1. Head-only mass and power of the Rb-87 scalar unit; heading error map against attitude; dead-zone definition confirmed with the manufacturer. Acceptance: mass and heading residual reported with uncertainties.
2. Side-by-side comparison of the Rb-87 scalar, the fluxgate in total-field mode and a potassium scalar reference in a magnetically quiet room, under identical calibration procedures. Acceptance: noise density at 1, 10 and 100 Hz; drift over 2 h; paired residuals with at least 54 trials per arm for a ratio of 2.
3. NV ensemble: linewidth, contrast, 14N line resolution, photon chain efficiencies, and strain and temperature coefficients on at least three diamonds. Acceptance: photon chain efficiencies measured to plus or minus 20 percent; noise density at 1.5 W and 0.8 W reported.
4. Thermal chamber run, 0 to 50 C in 5 K steps, for all candidate heads. Acceptance: residual field error after calibration at or below 0.1 nT over the range, or a documented compensation model.
5. Allan deviation for each head over at least 2 h stationary. Acceptance: white-noise region and drift floor identified, with a 95 percent interval for the noise density estimate (see experiment design, H1).
6. Platform interference map on the actual airframe at standoffs of 0.5, 1, 2 and 3 m. Acceptance: residual after current-regression compensation reported against the 0.1 nT stretch target.
7. Calibration protocol validation: three-axis scale and orthogonality for the fluxgate; heading calibration for the Rb-87 head. Acceptance: residual at or below 0.05 nT on withheld orientations.

## Acceptance gates for later milestones

- M05: at least 54 paired trials per arm; one-sided alpha 0.05; power 0.8 for a variance ratio of 2; GNSS/RTK reference retained; no autonomous flight or GNSS-denial functions.
- M06: independent reimplementation of the models; agreement within the tolerances in validation/reproduction_report.csv; written sign-off.

## Supplemental independent magnetometry review (2026-12-28)

Gemini reviewed archive manifest revision `5fe480b13d12de92b11249576e9df4a340bd949d` without access to raw source contents. Three review passes produced candidate stationary-laboratory uncertainty and Allan-deviation utilities. The latest submitted suite was reported as 9/9 passing in the review conversation, but no execution log is retained here. Repository-level compatibility and independent reproduction remain unverified.

- Candidate methods: covariance-aware standard uncertainty, correlation PSD validation, scalar magnitude uncertainty, one-sided ASD-to-ENBW conversion, and direct-field overlapping Allan deviation.
- Outstanding corrections: reject asymmetric covariance before symmetrization, use dimensionally appropriate numerical tolerances, and verify linear-drift Allan deviation against its analytical value.
- NumPy is already declared in `quant-uav-sensor/requirements.txt` (`numpy>=2.0`).
- Candidate code is not integrated or released. Obtain a plain-text source snapshot and complete source-level review before integration.
- M03 remains open under its existing criteria. M04 hardware validation has not started. No quantum advantage or measured hardware performance is established.

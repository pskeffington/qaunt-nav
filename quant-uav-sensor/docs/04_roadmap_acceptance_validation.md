# Engineering Roadmap, Acceptance Criteria, and Validation Protocol

Version 0.1.0. Milestones follow the programme brief (M00 to M06). Each milestone has an entry gate, numeric exit criteria, deliverables, and a status. A milestone is accepted only when its exit criteria are met and recorded in the repository.

## 1. Milestone table

| ID | Objective | Exit (acceptance) criteria | Deliverables | Status (v0.1.0) |
|---|---|---|---|---|
| M00 | Literature, patent, and technology review | At least 15 core references graded V or C; technology matrix complete; gap list recorded; patent landscape identified | docs/01; registers/references | Partial. Open: vector fluxgate specification; foundational NV references; Tuck et al. (2021) full title; freedom-to-operate review (moved to M02 gate) |
| M01 | Physical and mathematical feasibility | Every equation tagged; analytic and numerical results agree within stated tolerances; test suite passes | docs/02; src; tests; results | Accepted for the analytic scope. 28 of 28 tests pass; independent checks recorded in results |
| M02 | Candidate comparison and component availability | Primary and research tracks selected with falsification criteria; allocation within targets; vendor quotes for mass, power, cost; gate items G-M02 closed | docs/03; registers | Preliminary. Selection stated; gate G-M02 open |
| M03 | Reproducible numerical sensor models | Deterministic seeds; environment recorded; tests pass; models extended for temperature-dependent contrast and light shifts | src; scripts; results | Initial models delivered. Light-shift and temperature-dependent contrast models pending |
| M04 | Laboratory instrumentation feasibility and protocol | Measured: linewidth and contrast; D(T) and E(T) within 5 percent of Section 4 values (NV); Allan deviation; eta at 50 uT. Primary track: eta at most 10 pT/sqrt(Hz), mass at most 100 g, power at most 5 W. Research track: eta at most 32 pT/sqrt(Hz); strain-calibrated residual at most 1 nT over 0 to 50 C | Lab report; Rust acquisition crates (first release); calibration data | Not started |
| M05 | Controlled quantum versus classical evaluation, including civilian UAV survey | At least 54 paired trials per arm; one-sided alpha 0.05 with power 0.8 for a variance ratio of 2; H3 ablation completed; uncertainty from independently calibrated reference; GNSS/RTK retained | Trial dataset; statistical report; flight log set | Not started. Preconditions: G-M02 closed; aviation approvals |
| M06 | Independent scientific and engineering review | Reviewer reimplements analytic and numerical models; NV relations agree to 1e-6 relative; Monte Carlo checks within 1 percent; reviewer sign-off; negative results documented | Review report; sign-off record | Not started |

## 2. Statistical design

For the quantum-versus-classical comparison, the primary metric is the paired variance ratio of field residuals. Under a variance ratio of 2 (an eta ratio of about 1.41), 80 percent power at one-sided alpha 0.05 requires 54 trials per arm; for a ratio of 4, 15 trials per arm suffice (N, repeatability_power.csv). The brief's minimum of 10 trials gives power 0.25 at a ratio of 2 and is therefore not a sufficient acceptance design. Use 54 trials per arm as the minimum for the primary comparison, with a pre-registered practical margin. Report bootstrap 95 percent intervals for the ratio. Control multiplicity across sensors and metrics with Holm adjustment.

## 3. Validation protocol (draft for M04 and M05)

1. Ground calibration. Log at least 2 hours stationary for Allan analysis. Ramp temperature from 0 to 50 C in 5 K steps with 30 min dwell. For NV, record D(T) and E(T) and compare with Section 4 of M01. For alkali heads, record cell temperature, heater power, and the Larmor frequency. Report the uncertainty budget per GUM with the classical scalar reference as the comparator.
2. Vibration response. Shake the head at 10 to 300 Hz with 1 mm displacement amplitude. Record the apparent field and compare with the gradient-induced prediction in M01 Section 7.
3. Platform interference map. Record the field at boom standoffs of 0.5, 1, 2, and 3 m with motors at idle, hover, and full throttle, with and without battery current. Regress the residual on electronic speed controller and battery currents (Tolles-Lawson-type or current regression). Report the post-compensation residual against the 0.1 nT stretch gate.
4. Attitude. Record IMU attitude at 200 Hz or higher. Use total-field measurement unless attitude knowledge is better than 2.0e-5 rad for the vector gate.
5. Timing. Synchronize the magnetometer, IMU, and GNSS/RTK to a PPS-disciplined time base with alignment error at most 1 ms (about 3 mm of ground track at 3 m/s). Candidate source: an existing GNSS-disciplined timing chain.
6. Flight protocol. Use the reference mission in the brief (2 kg quadcopter, 20 min, 1 ha, 15 to 30 m AGL, 2 to 4 m/s). Repeat the survey pattern at least 10 times over at least 3 days, with a reference magnetometer on the same platform. Retain conventional GNSS navigation. No autonomous flight-control or GNSS-denial function is in scope for this phase.
7. Data integrity. Record SHA-256 hashes of raw logs, configuration files, random seeds, and software versions for each run. Store raw data unmodified and process it in versioned scripts.

## 4. Governance and versioning

- Versioning follows semantic versioning: 0.x for research phases; 1.0 at M05 acceptance.
- Every milestone exit is a tagged commit. CHANGELOG.md records each change.
- Methodological documentation sits in docs/, not in executable code, per the programme standards.
- Validation is independent of implementation: NV relations were checked against exact diagonalization; shot-noise bounds against Fisher information and Monte Carlo; platform fields against numerical Biot-Savart integration; Allan deviation against a non-overlapping estimator. M06 must repeat these checks with a separate implementation.
- Rust acquisition, signal-processing, calibration, and statistics crates are scheduled for M04. No Rust source is included in v0.1.0.

## 5. Regulatory and safety gates

These items are listed for planning and have not been verified in this release.

- Export control: classify the sensor and optical source under the applicable control list before procurement or any collaboration (G-M02, item 2).
- Laser safety: green 532 nm sources typically require IEC 60825-1 classification, enclosure, and interlocks (G-M02, item 3).
- Aviation: confirm 14 CFR Part 107 operating requirements and Remote ID obligations under 14 CFR Part 89 against current text before any flight (G-M02, item 5).
- Patent freedom-to-operate: counsel review of the families identified in M00 Section 7 (G-M02, item 4).

## 6. Risk and assumption registers

Full registers are in registers/risk_register.csv and registers/assumptions_register.csv. The top three risks, by impact and likelihood, are platform interference after compensation, strain-induced drift requiring 9 to 25 mK temperature stability, and mass above 100 g for either candidate head.

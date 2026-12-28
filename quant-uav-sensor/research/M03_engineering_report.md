---
title: "M03 Engineering Report: Architecture, Navigation Feasibility and Measurement Uncertainty"
subtitle: "quant-uav-sensor, version 0.2.0 (quant_nav project)"
date: "27 December 2026"
---

# 1. Gate decision

**G-M03 is not closed.**

- Eight of the nine acceptance criteria are met (Section 13). Criterion 2, independent reproduction of consequential numerical results, is met for the M01 and M02 results and for the M03 budget and dead-zone results. It is not met for the navigation results, which are checked only by regression against a stored value.
- Research targets are not demonstrated. The survey-uncertainty target of 0.1 nT RMS is not met by any architecture under the stated assumptions. The verified Rb-87 scalar unit (150 g) fails the 100 g mass target. The NV module meets the 2 W and 32 pT/sqrt(Hz) targets only under nominal photon-chain assumptions.
- No hardware was built or measured. Nothing in this report is hardware validation, and no quantum advantage is claimed.

Closure requires an independent implementation of the navigation simulation that reproduces the stored results within a tolerance fixed before the run (Section 14).

# 2. Scope and evidence tags

Every quantitative statement carries one tag:

- V: verified in a retrieved primary or manufacturer record.
- P: preprint, press release or company claim.
- C: cited only in another retrieved record.
- R: recalled from memory and not verified.
- D: derived by the repository model (code in models/ and simulations/).
- E: estimate or assumption, stated in simulations/configs/.
- N: numerical result from a repository run (results/ or validation/).
- T: analytic statement with a unit test.

# 3. Research verification

The reference crosswalk (research/reference_crosswalk.csv) maps 47 consequential claims to sources. Twenty-five are verified in a retrieved record. Six are verified with a qualification (preprint, vendor discrepancy, third-party datasheet copy, or cited only). One is corrected (the Cs gyromagnetic offset). Seven are partially verified. Eight remain unverified: background DOIs, secular-variation magnitudes, and regulatory citations that are registered as open items.

Corrections to v0.1.0 are listed in docs/ERRATA.md (E01 to E11). The most consequential are:

- E01/E04: the NV absolute scale used the free-electron g-factor, which biases a 50 uT field by +12 nT (literature g = 2.0028 +/- 0.0003, V). The Cs Landé estimate is 0.13 percent above the measured Cs F=4 value (3.4986 Hz/nT, V), which is about 65 nT at 50 uT.
- E02: the 14N hyperfine triplet (axial hyperfine about 2.16 MHz, V from three preprints) divides the ODMR contrast among three lines. With resolved lines, the field-referred noise rises by a factor of three (D).
- E03: the Rb-87 projection-noise table used the Cs gyromagnetic ratio. Values are halved (N, checks R12).
- E08: US 11841404 is kind B1 (Sandia), not B2. US 12153106 is assigned to Microtesla Systems (V).

Verified vendor and publication specifications used in this report:

| Item | Specification | Source |
|---|---|---|
| Rb-87 scalar unit (QTFM class) | 1 pT/sqrt(Hz); plus or minus 1.5 nT heading; equatorial dead zone plus or minus 7 deg; 150 g; 2 W; 1000 to 100000 nT | V, doi:10.3390/rs13040649 Table 2 |
| Cs scalar unit (MFAM class) | 7 pT/sqrt(Hz); plus or minus 7.5 nT heading; polar dead zone plus or minus 35 deg; 230 g; 1 to 2 W | V, same |
| Potassium scalar unit (GSMP-35u) | 0.3 pT at 1 Hz (publication) or 0.2 pT (vendor); plus or minus 0.05 nT heading; 1000 g; 12 to 15 W; absolute accuracy plus or minus 0.1 nT | V, with discrepancy |
| Zero-field vector head (QZFM Gen-3) | under 15 fT/sqrt(Hz); plus or minus 5 nT range; about 5 W; reliable below about 2 nT background | V, vendor and arXiv:2408.02941 |
| Three-axis fluxgate (MAG-3) | 12 pT/sqrt(Hz) at 1 Hz; 100 g; 0.45 W at 15 V; zero shift plus or minus 0.6 nT/degC; orthogonality plus or minus 1 deg | V, vendor |

Patents: thirteen records are listed in research/patent_register.csv. Titles and assignees are verified for eight of them. Assignees are not retrieved for five records. Freedom to operate has not been assessed (RS05).

# 4. Independent reproduction

validation/independent_reproduction.py computes 34 checks using its own code path. It imports only numpy, scipy and the standard library, and reads the stored results for comparison. Its results are:

- 34 PASS, 0 FAIL, 3 CORRECTED (validation/reproduction_report.csv).
- The CORRECTED entries are the Rb-87 projection-noise values (R12), where the stored v0.1.0 values used the Cs gyromagnetic ratio.
- The M03 checks include the analytic equatorial dead-zone fraction for a horizontal mount (R26: 0.1567 analytic versus 0.1576 simulated at a 5 deg envelope) and the root-sum-square totals of the uncertainty budget (R27, four architectures).
- Navigation results are not independently reproduced. tests/test_regression.py checks one stored single-trial value. This is not an independent implementation.

# 5. Sensor architectures

Architectures were compared under the same environment: inclination 60 deg, field 50 uT, attitude envelope plus or minus 10 deg, 10 Hz measurement bandwidth, platform residual 0.5 nT (E), diurnal residual after base correction 0.5 nT (E), and vibration term 10 pT (E). The full comparison is in architecture/sensor_comparison.md.

| Attribute | Rb-87 scalar | NV ensemble (estimate) | Fluxgate, total field | Fluxgate, vector |
|---|---|---|---|---|
| Noise density | 1.0 pT/sqrt(Hz) (V) | 13.7 pT/sqrt(Hz) nominal; 46.9 pessimistic (D, E) | 12 pT/sqrt(Hz) (V) | 12 pT/sqrt(Hz) per axis (V) |
| Mass | 150 g (V, unit) | 95 g (E) | 100 g (V) | 100 g (V) |
| Power | 2.0 W (V) | 2.0 W scenario (E) | 0.45 W to 1.02 W (V) | same |
| Survey budget, 1 sigma RSS | 0.76 nT (N) | 0.74 nT (N) | 0.88 nT (N) | 5.08 nT (N) |
| Largest term | platform and diurnal, 43 percent each (N) | platform and diurnal, 46 percent each (N) | platform and diurnal, 32 percent each (N) | attitude, 97 percent (N) |

Heading and dead zones. For the Rb-87 scalar with a vertical mount, no samples fall in the equatorial dead zone at 5, 10 or 20 deg attitude envelopes (N). With a horizontal forward mount, 15.8 to 17.5 percent of samples fall in the dead zone (N). The analytic value at zero attitude is 15.7 percent (R26). The residual of the cos(2 theta) heading model after mean calibration is 0.13, 0.26 and 0.49 nT at envelopes of 5, 10 and 20 deg (N). The cos(2 theta) shape is an assumption (E); only the amplitude is verified.

Absolute scale. Uncalibrated scale errors at 50 uT are 64.5 nT for a Landé-based Rb-87 scale (using the Cs analogue offset, D), 12.0 nT for the NV free-electron choice, and plus or minus 7.5 nT for NV literature g uncertainty (N). An in-situ scale calibration is therefore required for all atomic heads.

Architecture decision. The project brief retains the Rb-87 scalar as the primary engineering candidate. On verified data its unit mass fails the 100 g target, and its heading residual is the largest architecture-specific term. The three-axis fluxgate in total-field mode meets mass, power and noise on verified data. It is the benchmark the quantum candidates must beat in the systematic-limited regime. Noise density does not separate the architectures: all are below 32 pT/sqrt(Hz).

# 6. Navigation feasibility

## 6.1 Framework

Let x be the platform position. The INS provides a dead-reckoned estimate x_INS. Define the INS error e = x - x_INS. The error evolves as a random walk with per-step standard deviation sigma_INS sqrt(dt); this model is an assumption (E, 1 m/sqrt(s), a low-cost inertial class).

The magnetic measurement for the scalar mode is z = B_E + m(x) + b + r + d + n, where m(x) = b_hat . dB(x) is the field-aligned anomaly, b is a per-trial calibration or heading offset, r is a platform residual (AR(1), 20 s), d is a diurnal residual, and n is white noise. For the vector mode, z = B + dB(x) + (B x dtheta) + b + r + d b_hat + n, where dtheta is a per-trial attitude error.

The estimator is an exact Bayes filter on a grid over e (2 m spacing, plus or minus 60 m). Each step blurs the posterior by the INS process noise and multiplies by the measurement likelihood. The estimate is the posterior mean of x. A bootstrap particle filter with 1500 particles was run first. In an ideal-map check (noise 0.01 to 1 nT) it agreed with the grid filter within the sampling spread (N, inline check). The grid filter is used because its posterior is deterministic and free of particle degeneracy; the particle filter is retained in models/ as a cross-check. Survey map errors are spatially correlated (40 m) rather than white.

## 6.2 Observability

Let G_k be the gradient of the measurement model with respect to position at step k. For a window of W steps with measurement covariance Sigma_k, the Fisher information is J = sum_k G_k^T Sigma_k^-1 G_k. The position uncertainty within the window is the inverse of J.

T1 (vector reduces to scalar). Let Sigma = s^2 I + (sigma_att |B|)^2 (I - b b^T), where b is the unit field direction. As sigma_att |B| grows relative to s, the inverse covariance tends to (1/s^2) b b^T. The vector information then equals the scalar information. A unit test verifies this limit (test_window_information_vector_reduces_to_scalar_when_attitude_dominates, T).

T2 (conditioning). All windows have rank two, so no straight-track rank deficiency occurs on these maps. The weak direction is ill-conditioned instead (condition numbers 36 local, 28 regional, N). The perpendicular vector channels improve the weak direction when sigma_att |B| is comparable to the systematic floor. They do not improve it when the attitude term dominates.

Window results (boustrophedon, 30 s windows, systematic variance included, N):

| Map | Architecture | Major SD (m) | Minor SD (m) | Condition number |
|---|---|---|---|---|
| Local | Scalar | 20.5 | 3.7 | 36 |
| Local | Vector, 1e-5 rad | 3.6 | 1.6 | 5.3 |
| Local | Vector, 1e-4 rad | 7.5 | 3.1 | 5.5 |
| Local | Vector, 1e-3 rad | 20.3 | 3.8 | 32 |
| Regional | Scalar | 20.2 | 3.8 | 28 |
| Regional | Vector, 1e-5 rad | 3.1 | 1.9 | 2.8 |

The information-theoretic gain of the vector channels does not survive the attitude bias in navigation (Section 6.3). A per-trial attitude error is a systematic offset of about 0.5 nT at 1e-5 rad, which the filter cannot average out.

## 6.3 Synthetic experiments

The architecture, GNSS and base-corrected experiments use 40 trials per configuration; the saturation and map-error sweeps use 30. All use the same boustrophedon track (two legs of 300 m, spacing 60 m, 3 m/s, 220 s), and the same maps. The realised gradients are 0.08 nT/m (local, sigma 10 nT, correlation length 150 m) and 0.05 nT/m (regional, correlation length 400 m, finite-domain realisation; theoretical sigma/L = 0.025 nT/m). The INS-only RMS error after burn-in is 15.2 m (N).

Table A: uncorrected environment (platform 0.5 nT, diurnal 0.5 nT, survey map error 1 nT, per-trial calibration offsets).

| Architecture | Local map RMS (m) | Regional map RMS (m) |
|---|---|---|
| Rb-87 scalar | 24.1 plus or minus 7.1 | 20.6 plus or minus 6.0 |
| NV scalar | 24.2 plus or minus 6.8 | 20.4 plus or minus 5.7 |
| Fluxgate, total field | 24.0 plus or minus 7.7 | 20.8 plus or minus 6.3 |
| Fluxgate, vector, 1e-5 rad | 19.2 plus or minus 5.8 | 17.1 plus or minus 4.7 |
| Fluxgate, vector, 1e-4 rad | 29.7 plus or minus 10.9 | 35.9 plus or minus 14.7 |
| Fluxgate, vector, 1e-3 rad | 24.5 plus or minus 8.4 | 26.0 plus or minus 10.6 |

Table B: base-corrected and calibrated environment (diurnal 0.05 nT, platform 0.2 nT, calibration offsets reduced tenfold, survey map error 0.1 nT; local map).

| Architecture | RMS (m) |
|---|---|
| Rb-87 scalar | 9.6 plus or minus 2.2 |
| NV scalar | 9.6 plus or minus 2.2 |
| Fluxgate, total field | 9.6 plus or minus 2.2 |
| Fluxgate, vector, 1e-5 rad | 14.0 plus or minus 7.1 |
| INS only | 14.4 |

Table C: GNSS integration (Rb-87 scalar, local map, GNSS at 1.5 m every 10 s for the first 60 s only): magnetic only 22.7 plus or minus 9.6 m; magnetic plus GNSS 13.0 plus or minus 4.1 m.

Table D: map survey error sweep, uncorrected environment (Rb-87 scalar). Local map: 16.8 m at 0.1 nT, 17.7 m at 0.3 nT, 22.4 m at 1.0 nT (INS-only 14.8 m). Regional map: 20.3, 22.9 and 30.5 m respectively.

Table E: sensor-noise saturation, uncorrected environment, zero calibration offset. Noise densities from 1 pT to 1 nT give 20.8 to 21.4 m. At 10 nT the magnetic data are effectively ignored and the error equals the INS-only value (13.8 m).

## 6.4 Conditions with no localisation benefit

Localisation error from a constant offset is delta_x = delta_B / |g| along the gradient (T, derivation in docs/M01 notebook). For |g| = 0.08 nT/m, 1 nT of uncorrected offset gives about 12 m. The uncorrected environment carries about 1.5 nT of combined systematic (1 sigma), which predicts about 19 m. The observed magnetic-aided errors of 20 to 25 m agree with this estimate (N).

The following conditions were tested and produced no benefit from improved sensitivity:

1. Systematic variance above the sensor noise. Noise densities from 1 pT to 1 nT change the RMS by about 3 percent or less (Table E).
2. Uncorrected common-mode offsets. Magnetic aiding is worse than INS-only dead reckoning in Table A (about 24 m versus 15 m).
3. Map error near 0.1 nT. Localisation is still worse than INS-only in Table D when the common-mode offsets are uncorrected.
4. Attitude errors in vector mode. Above about 1e-4 rad the attitude bias exceeds 5 nT and the error rises to 30 to 36 m (Table A).
5. Lower gradients. The regional map (0.05 nT/m) gives larger errors for the same offset than the local map (0.08 nT/m).
6. Integration. GNSS for 60 s reduces the magnetic-only error from 22.7 to 13.0 m (Table C), a larger effect than any sensor-noise change in this study.

Where the systematic floor is small (Table B, about 0.25 nT), the scalar sensors reduce error from 14.4 to 9.6 m. The three scalar sensors are indistinguishable, which is the principal engineering finding for navigation: sensitivity beyond about 1 pT/sqrt(Hz) does not change localisation in these conditions.

For a target localisation error L, the combined uncorrected offset must satisfy delta_B <= |g| L. For L = 10 m and |g| = 0.08 nT/m, this gives 0.8 nT. For L = 3 m, it gives 0.24 nT.

## 6.5 Map resolution and temporal stability

Map representation. An inline check (not in the repository; to be scripted at M04) varied the smoothing length of the estimator map from 0 to 16 m in the base-corrected case. The representation error changed from 0.13 to 0.17 nT and the 15-trial RMS error stayed near 8 m. For a correlation length of 150 m, smoothing is not the limiting factor. The survey error (0.1 to 1 nT) is.

Temporal stability. Quiet-day geomagnetic variations are of the order of tens of nT (V, Bureau of Meteorology; Sq variations tens of nT, arXiv:2410.02311, V). Observatory absolute accuracy is better than 5 nT (V, USGS). Storm rate thresholds are about 200 nT/min once per century at 40 deg geomagnetic latitude (V, USGS). Secular variation magnitudes and model forecast errors (NOAA WMM2025) were not retrieved (UNVERIFIED). A map must therefore be referred to a dated main-field model, and its epoch recorded.

Base correction. A base magnetometer at the take-off site removes most of the common diurnal term; the residual depends on base-to-survey distance and must be measured. The 0.05 nT diurnal residual in Table B is an assumption (E) that must be measured at the survey site.

## 6.6 Limitations of the navigation results

- These are simulation outputs. No operational navigation capability is claimed.
- The filter does not estimate constant per-trial offsets. Uncorrected results are therefore pessimistic. A state-augmented estimator is required before the uncorrected results can be treated as design values.
- The INS error model is a random walk. Real INS errors are correlated and include bias instability.
- The realised regional gradient is affected by the finite map domain.
- For context only: Canciani and Raquet (2017, doi:10.1109/TAES.2017.2649238, V) report 13 m DRMS over one hour with a scalar optically pumped magnetometer and a particle filter, using a map three years old. That flight differs in aircraft, altitude and map, and is not directly comparable.

# 7. Platform, thermal and environmental models

Platform interference. Small UAS interference peaks of 21.4 to 574.2 nT have been reported in three orthogonal directions (P, Tuck et al. 2020 preprint). A 20 A current through a 75 mm loop has a dipole moment of 0.11 A m^2. Its on-axis field at 0.4 m is 352 nT, and the Biot-Savart integral gives 345 nT (-1.7 percent; N, check R15). Standoff for a 0.1 nT on-axis residual is 6.1 m (N). Cables between the battery and the flight controller are the strongest in-flight source, most influential during pitch manoeuvres (V, Kapetair VTOL study). A separation of 4 to 5 m is recommended for survey-grade multi-rotor UAVs (V, as cited in the Remote Sensing 2021 article). Current-regression compensation is therefore required, and standoff alone is insufficient at the 0.1 nT level.

Gradient and vibration. The Earth main-field gradient is 0.0235 nT/m (N). A 1 mm vibration in a 10 nT/m local gradient produces 10 pT (N). At 100 nT/m it produces 0.1 nT.

Attitude. A vector component error of |B| times the attitude error in radians is 8.7 nT for 0.01 deg, 87 nT for 0.1 deg, and 0.87 uT for 1 deg (N). For 1 nT vector accuracy at 50 uT, attitude must be known to 2.0e-5 rad (N, T). The total-field magnitude is insensitive to attitude to first order, so the survey should use the total field unless attitude is known to this level.

Thermal. The NV zero-field splitting drifts at -74.2 kHz/K (V, Acosta et al. 2010). The splitting readout cancels this drift, but the strain term E drifts at -0.4 kHz/K for one sample (V). With E = 4 MHz this gives 40.8 nT/K (D), so a 0.1 nT residual requires about 2.5 mK, or an in-situ calibration of E. The fluxgate zero shift is 0.6 nT/degC (V). The Rb-87 thermal coefficient is not documented, and a placeholder of 0.1 nT/K is used (E).

Calibration. Each architecture requires its own calibration. The Rb-87 head requires heading calibration and in-situ scale calibration. The NV head requires strain and g calibration. The fluxgate requires three-axis scale, offset and orthogonality calibration. Orthogonality of plus or minus 1 deg (V) corresponds to a magnitude error of order |B| sin(1 deg), about 0.9 uT before calibration (D).

# 8. Measurement uncertainty budget

Method. Each architecture's budget combines independent terms by root-sum-square (GUM linear, JCGM 100:2008, V). Monte Carlo propagation with 200,000 samples (JCGM 101:2008, V) confirms the RSS within 1 percent for normal terms (unit test). The nonlinear NV terms and the dead-zone geometry should use Monte Carlo at M04, and the 2026 amendment on nonlinear models should be applied (V, BIPM listing).

| Term (1 sigma, nT) | Rb-87 scalar | NV scalar | Fluxgate total field | Fluxgate vector |
|---|---|---|---|---|
| Noise over 10 Hz | 0.003 | 0.043 | 0.038 | 0.038 per axis |
| Heading residual | 0.258 | not modelled | not applicable | not applicable |
| Attitude | not applicable | not applicable | not applicable | 5.0 |
| Absolute scale | 0.05 | 0.05 | 0.30 | 0.30 |
| Thermal | 0.05 | 0.204 | 0.30 | 0.30 |
| Calibration | 0.10 | 0.05 | 0.30 | 0.30 |
| Platform residual | 0.50 | 0.50 | 0.50 | 0.50 |
| Diurnal residual | 0.50 | 0.50 | 0.50 | 0.50 |
| Vibration | 0.01 | 0.01 | 0.01 | 0.01 |
| Total (RSS) | 0.763 | 0.741 | 0.878 | 5.077 |
| Monte Carlo 95th percentile of abs. value | 1.49 | 1.45 | 1.72 | 9.92 |

The architecture-only RSS is 0.286 nT (Rb-87), 0.220 nT (NV), 0.521 nT (fluxgate total field) and 5.03 nT (fluxgate vector). Because each architecture-only RSS exceeds 0.1 nT, reducing common-mode terms alone cannot reach the survey target. The platform and diurnal terms are assumptions. They dominate all scalar budgets, and their measurement is a priority for M04.

# 9. Compact sensor engineering

| Target | Rb-87 scalar | NV ensemble | Fluxgate total field |
|---|---|---|---|
| Payload mass 100 g | fail (150 g verified) | pass (estimate) | pass at limit (verified) |
| Power 2 W | pass at limit (verified) | pass (scenario) | pass (verified) |
| Bandwidth 10 Hz | pass (sampling to 400 Hz) | not established | pass |
| Noise 32 pT/sqrt(Hz) | pass (1 pT) | pass nominal; fails pessimistic | pass (12 pT) |
| Survey 0.1 nT RMS | fail (0.76 nT) | fail (0.74 nT) | fail (0.88 nT) |

Incompatible requirements and trade-offs.

- NV optical power versus noise. Noise scales as the inverse square root of laser power (D). With the 14N factor, the moderate line gives 13.7 pT/sqrt(Hz) at 1.5 W, 18.8 at 0.8 W and 23.8 at 0.5 W (nominal chain). The pessimistic chain gives 46.9, 64.3 and 81.3 pT/sqrt(Hz). The 2 W module therefore meets the noise target only under nominal efficiencies.
- NV line quality versus power. The electrical laser power needed for 32 pT/sqrt(Hz) scales as (Gamma/C)^2 and the 14N factor squared. The narrow line needs 2.6 mW (nominal) or 30 mW (pessimistic). The moderate line needs 0.28 W or 3.2 W. The broad line needs 3.1 W or 36 W (D, N).
- Scalar mounting versus dead zones. A vertical mount avoids the equatorial dead zone of the Rb-87 unit. A horizontal forward mount loses 16 percent of samples (N).
- Heading residual versus attitude envelope. The Rb-87 heading residual grows from 0.13 to 0.49 nT as the envelope grows from 5 to 20 deg (N). Flight-path attitude must be bounded or calibrated over the full envelope.
- Fluxgate thermal stability versus control power. A 0.6 nT/degC zero shift gives 0.3 nT for a 0.5 K residual (V, E). Reducing this residual to 0.1 K would reduce the term to 0.06 nT, but the thermal control power has not been estimated.
- Vector mode versus attitude. Vector mode is attitude-limited for any pT-class head. It is excluded from the navigation baseline unless attitude is known to about 2e-7 rad, which is not realistic (D, T1).
- Mass. The Rb-87 unit exceeds the 100 g target by 50 percent. Head-only mass is not documented, so this may be recoverable by packaging. It cannot be recovered on the basis of verified data.

# 10. Experimental design

Each hypothesis from M02 is restated with explicit null and alternative forms. All tests use alpha = 0.05 one-sided unless stated, and power 0.8. Sample sizes are from simulations/run_experiment_design.py (N).

H1 (NV as the most practical pathway). H0: the NV head cannot meet mass 100 g, power 2 W and noise 32 pT/sqrt(Hz) simultaneously. H1: it can. Primary endpoint: pass or fail of the three-criterion composite on a measured head. Secondary endpoints: measured noise density, total power and mass. Noise is tested with a Welch-averaged chi-square test. Required averages: 2 for a true density at 0.3 of the threshold, 5 at 0.5, 14 at 0.7, and 145 at 0.9. Falsification: no NV configuration passes the composite after the M04 optimisation budget, or measured chain efficiencies place the nominal chain outside its range.

H2 (alkali superior sensitivity per footprint). H0: S_alkali is at least S_NV. H1: S_alkali is less than S_NV, where S = eta x mass x power. Primary endpoint: log ratio of S with a 95 percent interval. Required averages per arm: 7 for an eta ratio of 2 and 27 for 1.41. Falsification: the interval includes 1.

H3 (measurable advantage). H0: the variance ratio of paired residuals (classical over candidate) is at most 2. H1: it exceeds 2. Primary endpoint: variance ratio under identical environment and calibration. Secondary endpoint: navigation RMS ratio. Required trials: 54 per arm (15 for a ratio of 4). An ablation applies the same processing to classical data, to separate sensor effects from processing. Falsification: the interval includes 2, or the ablation reproduces the gain. The 10-trial minimum in the programme brief gives power of 0.25 for a ratio of 2 (N), and is not sufficient.

H4 (environment dominates). H0: environment-induced residual variance is at most 10 times the sensor-noise variance after compensation. H1: it exceeds 10 times. Primary endpoint: environment-to-sensor variance ratio in a two-factor design (sensor by environment condition). Required trials: 12 per arm for a ratio of 5 and 7 for 10. Falsification: the ratio falls below 10 under the measured compensation.

Controls. Fluxgate in total-field mode and vector mode; a potassium scalar reference (classical gold reference, to be procured); a base magnetometer at a quiet site; a Helmholtz reference field for scale and heading calibration.

Calibration protocols (to be executed in M04).

- Absolute scale: Helmholtz reference with coil constant traceable to a national standard. The traceability chain is a requirement and was not performed.
- Heading: rotation through a plus or minus 20 deg envelope in a fixed field, fit of cos(2 theta), acceptance residual at or below 0.05 nT on withheld orientations.
- Dead zones: yaw and pitch grid, with the zero-signal fraction reported.
- Thermal: 0 to 50 C in 5 K steps with 30 min dwell, acceptance residual at or below 0.1 nT after calibration.
- Noise: at least 2 h stationary Allan records per head.
- Repeatability: at least 10 repeats per configuration with an intraclass correlation reported, and 54 paired trials for H3.

Independent reproduction requirements. A second implementation in a separate code path or language must reproduce the stored results within a tolerance agreed before the run. Configurations, seeds and data hashes must be identical. Golden values must be regenerated only with a documented change.

Sequencing. Laboratory tests (M04) precede any airborne test (M05). No flight is permitted until the aviation and export items in Section 12 are closed.

# 11. Software engineering

- Repository structure follows the M03 deliverable tree: research/, architecture/, models/, simulations/, tests/, validation/, results/, figures/, ROADMAP.md and CHANGELOG.md.
- Configurations are JSON files. The architecture configuration records a basis for each parameter; the navigation configuration records its assumptions in this report. Measurement and calibration records must carry a SHA-256 fingerprint of their configuration, and the validator checks its format (models/quantum_sensing/records.py).
- Measurement and calibration records follow measurement-v1 and calibration-v1 schemas (architecture/schemas/). The Python validator checks required keys, units, status codes, time format and uncertainty sign.
- Determinism: all random experiments use fixed seeds from the configuration files.
- Tests: 47 pass (28 inherited, 19 new). The new tests cover dead zones, heading, Monte Carlo against RSS, the grid filter, the observability reduction, record validation and regression against golden values.
- Rust layer: architecture and contract only (architecture/instrumentation_contract.md). No Rust code is claimed. The Python validator is the reference for record semantics.

Known software limitations. The navigation filter does not estimate constant offsets. The inline smoothing check (Section 6.5) is not in the repository. Navigation configuration values (noise, bias, dropout) are typed copies of the architecture values rather than generated from them, and must be kept in step.

# 12. Regulatory and safety register

The complete register is in research/regulatory_safety_register.csv. All items are open except the uncertainty method.

- RS01, export: magnetometers and gradiometers are controlled under ECCN 6A006 and 6A996 (V, current scope from a secondary mirror and the Federal Register). Historical text lists 2 pT/sqrt(Hz) for optically pumped and proton or Overhauser sensors, and 3 pT/m/sqrt(Hz) for gradiometers (V, 2008 text, not current). If the current threshold is comparable, commercial units at 0.2 to 1 pT/sqrt(Hz) may already be controlled. This is an unresolved compliance risk for procurement and collaboration.
- RS02 and RS03, aviation: 14 CFR Part 107 and Part 89 citations were not verified in this session. The 2 kg platform is expected to fall within the small UAS class.
- RS04, laser safety: a 532 nm excitation source requires IEC 60825-1 classification, an enclosure and interlocks. Not verified.
- RS05, patent freedom to operate: Lockheed Martin portable and LED-excitation families and the Microtesla and Sandia records may constrain the design. Counsel review is required.
- RS07, uncertainty method: JCGM 100:2008 and 101:2008 and the 2026 amendment on nonlinear models are adopted.

# 13. Gate G-M03 evaluation

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | All inherited tests pass | Met | 28 of 28 original tests pass; 47 in total |
| 2 | Consequential numerical results independently reproduced | **Not met** | M01 and M02: 34 PASS, 0 FAIL, 3 CORRECTED. M03 budget and dead-zone checks pass. Navigation: regression only |
| 3 | Critical references verified | Met with exceptions | Numerical inputs verified (Section 3). Exceptions: Acosta DOI string constructed from verified fields; background DOIs unverified; secular variation unverified |
| 4 | Three architectures evaluated under equivalent conditions | Met | Common environment for budgets and for navigation (Sections 5, 6.3) |
| 5 | Navigation observability mathematically characterised | Met | Fisher information windows, theorem T1 with test, condition numbers (Section 6.2) |
| 6 | Measurement uncertainty quantified | Met | RSS and Monte Carlo with dominance ranking (Section 8) |
| 7 | Component budgets distinguish verified specifications from estimates | Met | component_register.csv status column; configuration basis fields |
| 8 | Laboratory validation requirements documented | Met | ROADMAP.md, Section 10 |
| 9 | Unresolved regulatory and safety requirements registered | Met | research/regulatory_safety_register.csv (RS01 to RS07) |

Outcome: 8 of 9 criteria met. G-M03 is not closed because criterion 2 is not met for navigation results.

# 14. Verified findings, failed criteria, blockers and M04 objectives

Verified findings (with evidence tags in Sections 3 to 9):

1. The Rb-87 unit (150 g, V) fails the mass target. The three-axis fluxgate (100 g, 0.45 W at 15 V, 12 pT/sqrt(Hz), V) meets mass, power and noise on verified data.
2. The Rb-87 heading residual is 0.26 nT at a 10 deg attitude envelope (N). A vertical mount avoids its dead zone; a horizontal forward mount loses 16 percent of samples (N).
3. Uncalibrated scale errors are 65 nT if the Cs offset is applied to Rb-87 as an analogue (Rb-87 not verified), 12 nT for NV free-electron g and 7.5 nT for NV literature g (N).
4. The NV noise with the 14N factor is 13.7 pT/sqrt(Hz) at 1.5 W and 18.8 pT/sqrt(Hz) at 0.8 W (nominal chain, N). The pessimistic chain fails the 32 pT/sqrt(Hz) target.
5. The 1-sigma survey budgets are 0.76 nT (Rb-87), 0.74 nT (NV), 0.88 nT (fluxgate total field) and 5.08 nT (fluxgate vector, attitude-dominated) (N).
6. Magnetic aiding with uncorrected offsets is worse than INS-only dead reckoning (about 24 m against 15 m). With base correction and calibration, scalar aiding reduces error from 14.4 m to 9.6 m (N). Sensor noise from 1 pT to 1 nT made no measurable difference in either case.
7. Vector information reduces to scalar information when attitude error times the field dominates the noise (T1). Within the systematic floor, the perpendicular channels improve the weak direction, but the attitude bias offsets this in navigation (N).
8. The 0.1 nT survey target cannot be reached by reducing common-mode terms alone, because each architecture-only RSS exceeds 0.1 nT (N).
9. Eleven v0.1.0 claims were corrected or completed (docs/ERRATA.md).

Failed or unmet criteria and targets:

- G-M03 criterion 2 (independent reproduction of navigation results): not met.
- Survey measurement target of 0.1 nT RMS: not met by any architecture (0.74 to 5.1 nT).
- Payload mass target of 100 g: not met by the verified Rb-87 unit.
- NV power and noise targets: met only under nominal photon-chain assumptions.
- Dead-zone coverage: no coverage target exists in the brief. A limit of 5 percent of samples is proposed for M04; the horizontal mount fails it.

Unresolved blockers:

1. Independent implementation of the navigation simulation (M03 closure).
2. Head-only mass and power of the Rb-87 unit; dead-zone definitions from the manufacturer.
3. Export classification under current ECCN 6A006 and 6A996 text (RS01). Procurement is blocked until this is resolved.
4. Laser classification (RS04); freedom to operate (RS05); aviation citations (RS02, RS03).
5. Vendor quotes for all candidates (cost is not available for any architecture).
6. Secular-variation magnitudes and the dated field-model epoch for maps.
7. Measured NV photon-chain efficiencies, linewidth and contrast.

Recommended M04 laboratory objectives (no flight):

1. Head-only mass and power of the Rb-87 scalar unit; heading error map against attitude; dead-zone definitions confirmed by the manufacturer.
2. Side-by-side noise, drift and residual comparison of the Rb-87 scalar, the fluxgate in total-field mode, and a potassium reference, under identical calibration. Use at least 54 paired trials per arm for H3.
3. NV ensemble on at least three diamonds: linewidth, contrast, 14N line resolution, chain efficiencies, strain and temperature coefficients; noise reported at 1.5 W and 0.8 W.
4. Thermal chamber run from 0 to 50 C for each candidate head, with calibration residual at or below 0.1 nT.
5. Allan deviation over at least 2 h per head, with a 95 percent interval on the noise density.
6. Platform interference map on the actual airframe at standoffs of 0.5, 1, 2 and 3 m, with post-regression residuals reported against the 0.1 nT stretch target.
7. Calibration protocol validation for heading (Rb-87) and three-axis scale and orthogonality (fluxgate), with withheld orientations.

# Appendix: artifacts

- research/: this report (markdown and PDF), reference_crosswalk.csv (47 claims), patent_register.csv (13 records), regulatory_safety_register.csv (RS01 to RS07).
- architecture/: sensor_comparison.md, component_register.csv, uncertainty_budget.csv, instrumentation_contract.md, schemas/.
- models/quantum_sensing/: physics, estimation, platform, budget, record and navigation modules.
- simulations/: configurations and drivers for architecture, navigation and experiment-design results; make_m03_figures.py.
- validation/: independent_reproduction.py, reproduction_report.csv, reproduction_summary.json, golden_values.json.
- results/ and figures/: generated outputs. Figures 1 to 3 are from v0.1.0; figures 4 to 6 are from M03.
- ROADMAP.md, CHANGELOG.md, docs/ERRATA.md, README.md, VERSION (0.2.0).


# Figures

![Figure 4. Horizontal RMS error for each architecture on the local and regional maps, uncorrected environment (40 trials; error bars are one standard deviation). The dotted line is the INS-only error.](figures/fig4_navigation_architectures.png)

![Figure 5. Stacked variance budget for the four architecture configurations. The dotted line marks (0.1 nT) squared; the platform and diurnal terms are assumptions.](figures/fig5_uncertainty_budget.png)

![Figure 6. Share of samples inside the equatorial dead zone of the Rb-87 unit for vertical and horizontal forward mounts, as a function of the attitude envelope.](figures/fig6_dead_zone_mount.png)

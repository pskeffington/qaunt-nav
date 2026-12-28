# M02 Feasibility, Hypotheses, and Preliminary Technology Selection

Version 0.1.0. No quantum advantage is claimed in this release. Every number below is either a verified external record, a derivation in 02_m01_derivations.md, or an explicitly labelled assumption. Evidence tags follow the M01 notebook.

## 1. Principal findings

| Finding | Evidence | Implication |
|---|---|---|
| Single-family NV readout has a 12.2 nT bias at 50 uT for a purely transverse field | [N] | Single-axis NV readout is unsuitable at nanotesla accuracy |
| Four-family magnitude estimator (E = 0) has 0.85 pT RMS error over 2000 orientations at 50 uT | [N] | Transverse terms largely cancel in the estimator; strain is the residual problem |
| Strain drift gives 41 to 112 nT/K at 50 uT for the cited sample | [N, E] | In-situ zero-field strain calibration and 9 to 25 mK temperature stability are required |
| Required detected photon rate scales as (Gamma/C)^2 | [P] | Spin coherence and readout contrast, not laser power alone, set the photon budget |
| Nominal optical chain: 1 pT/sqrt(Hz) costs 0.3 W at Gamma/C = 1e6 Hz but 31 W at 1e7 Hz | [N, A] | Feasibility is highly sensitive to line quality |
| Earth-field alkali scalar class: 1 pT/sqrt(Hz) at 150 g and 2 W (verified) | [V] | Closest verified size, weight, and power to the target |
| Platform interference of about 350 nT at 0.4 m; 0.1 nT residual needs 6.1 m standoff or compensation | [N, E] | Platform noise, not sensor noise, limits mission performance |
| 0.1 nT rms at 10 Hz requires 32 pT/sqrt(Hz) | [P, N] | Sub-pT sensitivity is not required for the stretch target |
| 100 g payload on 2 kg raises hover power by 7.6 percent (ideal) | [N] | Endurance falls to about 18.6 min; shorten the flight plan or accept the penalty |
| Ten trials per arm give power 0.25 to detect a 2-fold variance advantage | [N] | Acceptance design needs at least 54 trials per arm |

## 2. Requirement set (provisional)

Targets from the programme brief are used as provisional: payload below 100 g, volume below 100 cm3, power below 5 W, component cost below 500 USD, operating range 0 to 50 C. The survey-noise requirement is derived in M01 Section 9: 0.1 nT rms at 10 Hz corresponds to 32 pT/sqrt(Hz). The 0.1 nT figure is a stretch goal that is more demanding than the 1 to 2 nT survey limits cited in the UAV literature [E].

## 3. Size, weight, power, and cost

Verified baselines (baseline_register.csv):

- Rb scalar class: 1 pT/sqrt(Hz), 150 g, 2 W. The mass is 1.5 times the 100 g target.
- Cs scalar class: 7 pT/sqrt(Hz), 230 g, 1 to 2 W.
- Potassium scalar class (GEM GSMP-35U): 0.2 pT/sqrt(Hz) at 1 Hz, 1.0 kg, 12 to 15 W.
- QZFM zero-field vector class: below 15 fT/sqrt(Hz), 5 W total, electronics 563 cm3. This class needs a nulled background and is not directly operable in Earth field.

Design allocations (allocation_register.csv; these are budgets to be met, not component specifications):

- NV primary: 3.7 W, 95 g, 87 cm3, 480 USD. All four limits are met with margin.
- Alkali scalar: 2.8 W, 100 g, 90 cm3, 500 USD. Mass and cost sit exactly at their limits with no margin.

Neither allocation is verified. Both must be replaced by vendor data at M02 exit.

## 4. Hypotheses and falsification criteria

Metric definitions: sensitivity-SWaP product S = eta x m x P, in pT g W per sqrt(Hz), evaluated at a 10 Hz band; the requirement gate is eta at most 32 pT/sqrt(Hz).

H1, NV is the most practical miniaturization pathway. Supported only if a measured NV module meets eta at most 32 pT/sqrt(Hz) within 100 g, 5 W, and 100 cm3. Rejected if no NV configuration meets that gate after the M04 optimization budget, or if an alkali head meets the envelope with a lower S. Status: undetermined, leaning negative on current evidence. No verified portable NV module within the envelope was found, and the photon budget depends strongly on linewidth and contrast.

H2, vapour-cell magnetometry gives superior sensitivity relative to footprint. Supported if the alkali head has S at least 2 times lower than the NV module at matched bandwidth and platform. Rejected if S for the alkali head is not lower. Status: partially supported by verified data (the Rb class gives about 300 pT g W, but no matched NV S is available). Untested in like-for-like conditions.

H3, hybrid quantum-classical sensing provides measurable advantage. Advantage is claimed only if (a) the paired variance ratio between candidate and classical reference is at least 2 (an eta ratio of at least 1.41) under identical platform conditions, (b) the one-sided test at alpha 0.05 has power of at least 0.8, which needs at least 54 trials per arm for a ratio of 2, and (c) an ablation applies the same denoising to classical reference data and shows that the quantum sensor adds information. Falsified if the confidence interval for the variance ratio includes 1 or if processing alone explains the gain. Status: untested; design defined in M05.

H4, environmental noise, thermal instability, and power constraints eliminate the practical advantage. Supported if the residual platform noise after compensation exceeds the sensor noise floor by at least 10 times over the measurement band. Rejected if the residual falls below the sensor floor when only the sensor is changed. Status: the platform term is currently the dominant constraint (about 350 nT uncompensated against a 32 pT/sqrt(Hz) sensor requirement), so H4 is not falsified and is the leading explanation for why sensor-level differences may not appear at mission level. Thermal strain and photon power are also binding. Thermal and power constraints are not yet tested against hardware.

## 5. Preliminary technology selection

Primary track (flight-representative development): an alkali scalar vapour-cell head in Earth field, using Rb-87 (f_L = 350 kHz at 50 uT). Justification: the verified Rb class meets the 32 pT/sqrt(Hz) gate with about 30 times margin; its operating mode is demonstrated in Earth field by commercial scalar units; the scalar frequency is set by atomic constants, so its absolute reference does not depend on a strain calibration. Principal gaps: mass (150 g verified against 100 g target), cell heating, and light-shift control.

Research track (tests H1): an NV-ensemble total-field module using the four-family magnitude estimator and a dual-transition readout. Justification: no heater and no nulling; the nominal moderate operating point gives 4.6 pT/sqrt(Hz) at 1.5 W, about 7 times below the gate. Principal gaps: in-situ strain calibration, photon-chain efficiencies, and unverified mass.

Excluded from flight: zero-field SERF vector magnetometers of the QZFM class. They require nulling of the ambient field and are reliable only below about 2 nT background (V, preprint), against an Earth field of 50 uT. They remain useful as laboratory references.

Classical references used in M05: a potassium scalar unit (GEM class) and a vector fluxgate (not yet sourced).

## 6. Gate G-M02 (required before M04 procurement)

1. Vendor-quoted mass, power, volume, and cost for the primary head, each within the target or with a documented waiver.
2. Export classification by an export-compliance reviewer against the relevant control list entries for magnetometers and quantum sensors. Not performed in this release.
3. Laser safety classification of the optical source (IEC 60825-1) and an enclosure and interlock design. Not performed.
4. Freedom-to-operate review of the patent families listed in M00 Section 7. Not performed.
5. Aviation compliance review for the survey operation (14 CFR Part 107 and Remote ID, 14 CFR Part 89). Requirements noted from prior knowledge; to be verified against current regulatory text.
6. A cost quote set summing to 500 USD or less, replacing the allocation register.

## 7. Limitations

- No hardware was built or measured. All sensor performance numbers are verified literature or model outputs.
- Optical-chain efficiencies, linewidth, contrast, and the strain temperature coefficient for the NV primary track are assumptions or single-sample values.
- The alkali Earth-field noise at 50 uT is not measured here. The SERF estimate in M01 shows that the spin-exchange-relaxation-free regime does not apply; noise in the non-SERF scalar regime remains unquantified.
- The platform interference model uses a dipole and a 20 A example current. It is consistent with the cited 350 nT measurement but is not a measurement of this platform.
- The literature review is not systematic and the patent review is incomplete.
- The Rust instrumentation layer is deferred to M04. No Rust code is claimed in v0.1.0.

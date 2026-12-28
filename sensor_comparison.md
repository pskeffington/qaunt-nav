# Sensor architecture comparison (v0.2.0)

Conditions held equal across architectures: inclination 60 deg, field 50 uT, attitude envelope plus or minus 10 deg, 10 Hz measurement bandwidth, platform interference residual 0.5 nT (assumed), diurnal residual after base correction 0.5 nT (assumed), vibration term 10 pT (10 nT/m x 1 mm, assumed). Numbers are taken from architecture/uncertainty_budget.csv, results/dead_zone_fractions.csv, results/heading_residual_rb87.csv and architecture/component_register.csv. Evidence tags follow the register: VERIFIED, DERIVED, ESTIMATE, NOT_AVAILABLE.

| Attribute | Rb-87 scalar (QTFM class; primary engineering candidate) | NV ensemble, four-family total field (research candidate) | Three-axis fluxgate, total-field mode (control) | Three-axis fluxgate, vector mode (control) |
|---|---|---|---|---|
| Measured quantity | Larmor frequency, total field | ODMR resonance splitting, total field | Three components, magnitude computed | Three components |
| Noise density | 1.0 pT/rtHz at 1 Hz (VERIFIED) | 13.7 pT/rtHz nominal at 1.5 W including x3 for 14N lines (DERIVED); 46.9 pessimistic | 12 pT/rtHz at 1 Hz (VERIFIED) | 12 pT/rtHz per axis (VERIFIED) |
| Noise RMS in 10 Hz band | 3.2 pT | 43 pT | 38 pT | 38 pT per axis |
| Bandwidth or update | sampling up to 400 Hz, fluctuating (VERIFIED) | not established (ESTIMATE) | 3 dB above 500 Hz (VERIFIED) | 3 dB above 500 Hz (VERIFIED) |
| Dynamic range | 1000 to 100000 nT (VERIFIED) | ODMR sweep window (ASSUMED) | plus or minus 65 uT standard (VERIFIED) | plus or minus 65 uT standard (VERIFIED) |
| Heading or attitude | heading plus or minus 1.5 nT (VERIFIED); residual 0.26 nT at 10 deg envelope (DERIVED) | none modelled (ESTIMATE) | none to first order | attitude error times 50 uT: 5.0 nT at 1e-4 rad (DERIVED) |
| Dead zones | equatorial plus or minus 7 deg (VERIFIED, definition ESTIMATE): 0 percent with vertical mount, 16 percent with horizontal forward mount | none | none | none |
| Thermal coefficient | not documented (placeholder 0.1 nT/K) | 40.8 nT/K from one diamond (DERIVED) | 0.6 nT per degC zero shift (VERIFIED) | 0.6 nT per degC (VERIFIED) |
| Absolute scale | gamma-dependent; Landé-based risk about 65 nT at 50 uT (Cs analogue, DERIVED) | free-electron g gives +12 nT; literature g uncertainty gives plus or minus 7.5 nT (DERIVED) | reference calibration required (ESTIMATE) | same |
| Calibration burden | heading and scale calibration; dead-zone mapping | in-situ g and strain calibration | three-axis scale, offset and orthogonality | same, plus attitude knowledge |
| Mass | 150 g unit (VERIFIED; head-only not documented) | 95 g (ESTIMATE) | 100 g (VERIFIED) | 100 g (VERIFIED) |
| Power | 2.0 W (VERIFIED) | 2.0 W scenario (ESTIMATE) | 0.45 W at 15 V; 1.02 W at 34 V (VERIFIED) | same |
| Cost | not available | not available | not available | not available |
| Survey budget, 1 sigma RSS | 0.76 nT | 0.74 nT | 0.88 nT | 5.08 nT |
| Largest contributions | platform and diurnal (43 percent each); heading (11.5 percent) | platform and diurnal (46 percent each); thermal (7.6 percent) | platform and diurnal (32 percent each); scale, thermal, calibration (12 percent each) | attitude (97 percent) |
| Maturity | commercial product used in a UAV survey (VERIFIED) | research; no portable head verified | commercial space-qualified unit (VERIFIED) | same |
| Targets: noise, mass, power, survey | noise pass; mass fail; power pass at limit; survey fail | noise pass nominal, fail pessimistic; mass and power pass on estimates; survey fail | noise, mass, power pass; survey fail (0.88 nT) | survey fail by a factor of 50 |

Interpretation. The primary engineering candidate (Rb-87 scalar) is retained by the project brief, but its verified unit mass fails the 100 g target and its heading residual is the largest architecture-specific term. The verified fluxgate in total-field mode meets the mass, power and noise targets on manufacturer data and is therefore the benchmark the quantum candidates must beat in the systematic-limited regime. Noise density does not discriminate between the architectures under these conditions: all three are below the 32 pT/rtHz target, and their survey budgets are set by common-mode and calibration terms.

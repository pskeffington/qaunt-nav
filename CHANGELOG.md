# Changelog

## 0.2.0

Added
- Architecture models for the Rb-87 scalar, NV ensemble and three-axis fluxgate (total-field and vector modes): dead-zone geometry, heading residuals and Monte Carlo uncertainty budgets (models/quantum_sensing/sensors.py, uncertainty.py).
- Magnetic-map navigation framework: random-field maps, interpolation, trajectories, grid Bayes filter over the INS error state, observability windows (models/quantum_sensing/navigation.py).
- Measurement and calibration record validators (models/quantum_sensing/records.py) and JSON Schemas (architecture/schemas).
- Experiment-design power calculations for H1 to H4 (simulations/run_experiment_design.py; models/quantum_sensing/statistics_design.py).
- Independent reproduction of M01 and M02 results and two M03 checks (validation/independent_reproduction.py).
- Golden regression values and a regression test (validation/golden_values.json; tests/test_regression.py).
- Registers: component, patent, regulatory and reference crosswalk.
- Documents: sensor comparison, instrumentation contract, roadmap, errata, M03 report.

Changed
- Package moved from src/quantum_sensing to models/quantum_sensing. Run tests with PYTHONPATH=models.
- Scripts moved to simulations/. Inherited M01 results were not regenerated and remain as in v0.1.0.
- Navigation estimator: exact grid Bayes filter (2 m spacing) is the reference estimator. The bootstrap particle filter is retained as a cross-check; both agreed in an ideal-map check.
- Survey map errors are spatially correlated (40 m) rather than white per cell.

Corrected (see docs/ERRATA.md)
- Vapour-cell projection-noise values for Rb-87 (species gamma).
- Cs gyromagnetic offset is 0.13 percent (measured 3.4986 Hz/nT).
- NV absolute scale and 14N hyperfine factor.
- Patent US 11841404 kind code B1.

Tests
- 47 tests pass (28 inherited, 19 new, including regression).

Known limitations
- No hardware validation. Navigation results are simulation outputs only.
- Navigation results are reproduced by regression only, not by an independent implementation.
- Constant per-trial offsets are not estimated by the filter; results with uncorrected offsets are pessimistic.
